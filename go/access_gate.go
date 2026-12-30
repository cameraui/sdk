package sdk

import (
	"context"
	"errors"
	"fmt"
	"slices"
	"sync"
	"time"

	rpc "github.com/cameraui/rpc/go"
)

const (
	accessLookupTimeout = 5 * time.Second
	maxAccessEntries    = 200
)

// interface methods the UI calls on a plugin itself
var interfaceMethods = map[string]AccessRight{
	"testObjectDetection":        AccessRightAnalysisRead,
	"testFaceDetection":          AccessRightAnalysisRead,
	"testLicensePlateDetection":  AccessRightAnalysisRead,
	"testClipEmbedding":          AccessRightAnalysisRead,
	"embedImages":                AccessRightAnalysisRead,
	"embedFaceImages":            AccessRightAnalysisRead,
	"embedPersonImages":          AccessRightAnalysisRead,
	"segmentImages":              AccessRightAnalysisRead,
	"getOAuthMetadata":           AccessRightPluginsRead,
	"getOAuthState":              AccessRightPluginsWrite,
	"startDeviceFlow":            AccessRightPluginsWrite,
	"cancelDeviceFlow":           AccessRightPluginsWrite,
	"startAuthCodeFlow":          AccessRightPluginsWrite,
	"completeAuthCodeFlow":       AccessRightPluginsWrite,
	"cancelAuthCodeFlow":         AccessRightPluginsWrite,
	"configureClientCredentials": AccessRightPluginsWrite,
	"disconnect":                 AccessRightPluginsWrite,
}

type accessLookup func(ctx context.Context, userID, access string) (map[string]any, error)

type accessEntry struct {
	ready  chan struct{}
	access CallerAccess
	err    error
}

type accessGate struct {
	lookup  accessLookup
	logger  *Logger
	methods map[string]MethodAccess

	mu      sync.Mutex
	entries map[string]*accessEntry
	order   []string
}

func newAccessGate(lookup accessLookup, logger *Logger) *accessGate {
	return &accessGate{lookup: lookup, logger: logger, methods: map[string]MethodAccess{}, entries: map[string]*accessEntry{}}
}

func (g *accessGate) declare(plugin Plugin) {
	for method, right := range interfaceMethods {
		g.methods[method] = MethodAccess{Right: right, Filters: slices.Contains(CameraRights, right)}
	}
	provider, ok := plugin.(MethodAccessProvider)
	if !ok {
		return
	}
	for method, need := range provider.MethodAccess() {
		if err := need.check(); err != nil {
			g.logger.Error(fmt.Sprintf("Method %q stays with administrators: %v", method, err))
			delete(g.methods, method)
			continue
		}
		g.methods[method] = need
	}
}

func (g *accessGate) authorize(ctx context.Context, caller rpc.Caller, method string, args []any) error {
	if unrestricted(caller) {
		return nil
	}
	need, open := g.methods[method]
	// the server checked its own call, the method only needs to know the user
	if open || !caller.Viewer {
		access, err := g.load(ctx, caller)
		if err != nil {
			g.logger.Warn(fmt.Sprintf("Could not read what a user may do, %q refused: %v", method, err))
		} else if !caller.Viewer || need.allows(access, args) {
			return nil
		}
	}
	return rpc.NewRPCException(rpc.ErrCodeForbidden, fmt.Sprintf("Permission denied for %q", method))
}

func (g *accessGate) accessOf(ctx context.Context) CallerAccess {
	caller, known := rpc.CallerFrom(ctx)
	if !known || unrestricted(caller) {
		return CallerAccess{full: true}
	}
	access, err := g.load(ctx, caller)
	if err != nil {
		g.logger.Warn("Could not read what a user may do:", err)
	}
	return access
}

func (g *accessGate) load(ctx context.Context, caller rpc.Caller) (CallerAccess, error) {
	if caller.Access == "" {
		return CallerAccess{}, errors.New("the call names no access")
	}

	g.mu.Lock()
	entry, known := g.entries[caller.Access]
	if !known {
		entry = &accessEntry{ready: make(chan struct{})}
		g.entries[caller.Access] = entry
		g.order = append(g.order, caller.Access)
		if len(g.order) > maxAccessEntries {
			delete(g.entries, g.order[0])
			g.order = g.order[1:]
		}
	}
	g.mu.Unlock()

	if known {
		<-entry.ready
		return entry.access, entry.err
	}

	defer close(entry.ready)
	// others wait for this answer too
	lookupCtx, cancel := context.WithTimeout(context.WithoutCancel(ctx), accessLookupTimeout)
	defer cancel()
	rights, err := g.lookup(lookupCtx, caller.UserID, caller.Access)
	if err == nil && rights == nil {
		err = errors.New("the server does not know the access")
	}
	if err != nil {
		entry.err = err
		g.forget(caller.Access, entry)
		return CallerAccess{}, err
	}
	entry.access = newCallerAccess(rights)
	return entry.access, nil
}

func (g *accessGate) forget(id string, entry *accessEntry) {
	g.mu.Lock()
	defer g.mu.Unlock()
	if g.entries[id] != entry {
		return
	}
	delete(g.entries, id)
	g.order = slices.DeleteFunc(g.order, func(other string) bool { return other == id })
}

func newCallerAccess(rights map[string]any) CallerAccess {
	access := CallerAccess{rights: make(map[AccessRight]accessReach, len(rights))}
	for right, reach := range rights {
		if reach == "all" {
			access.rights[AccessRight(right)] = accessReach{all: true}
			continue
		}
		list, _ := reach.([]any)
		cameras := make(map[string]struct{}, len(list))
		for _, id := range list {
			if id, ok := id.(string); ok {
				cameras[id] = struct{}{}
			}
		}
		access.rights[AccessRight(right)] = accessReach{cameras: cameras}
	}
	return access
}

// a server that names no user decides by its own list of open methods
func unrestricted(caller rpc.Caller) bool {
	return caller.UserID == "" || (!caller.Viewer && caller.Access == "")
}

func (m MethodAccess) check() error {
	switch {
	case slices.Contains(ServerRights, m.Right):
		return nil
	case !slices.Contains(CameraRights, m.Right):
		return fmt.Errorf("unknown right %q", m.Right)
	case m.CameraArg == nil && !m.Filters:
		return fmt.Errorf("%q needs CameraArg or Filters", m.Right)
	case m.CameraArg != nil && *m.CameraArg < 0:
		return errors.New("CameraArg is negative")
	}
	return nil
}

func (m MethodAccess) allows(access CallerAccess, args []any) bool {
	if slices.Contains(ServerRights, m.Right) {
		return access.Can(m.Right, "")
	}
	if m.CameraArg == nil {
		cameras, all := access.Cameras(m.Right)
		return all || len(cameras) > 0
	}
	if *m.CameraArg >= len(args) {
		return false
	}
	cameraID, ok := args[*m.CameraArg].(string)
	return ok && cameraID != "" && access.Can(m.Right, cameraID)
}
