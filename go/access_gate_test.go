package sdk

import (
	"context"
	"errors"
	"fmt"
	"slices"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	rpc "github.com/cameraui/rpc/go"
)

type accessTestPlugin struct {
	Plugin
	methods map[string]MethodAccess
}

func (p accessTestPlugin) MethodAccess() map[string]MethodAccess { return p.methods }

var testRights = map[string]any{"recordings:read": []any{"cam1"}, "live:read": "all", "analysis:read": []any{"cam1"}}

func testGate(lookup accessLookup) *accessGate {
	gate := newAccessGate(lookup, newLogger(&loggerOptions{Prefix: "test"}))
	gate.declare(accessTestPlugin{methods: map[string]MethodAccess{
		"getClip":       {Right: AccessRightRecordingsRead, CameraArg: Int(1)},
		"listClips":     {Right: AccessRightRecordingsRead, Filters: true},
		"listFaces":     {Right: AccessRightFacesRead},
		"unknownRight":  {Right: "everything:write"},
		"noCamera":      {Right: AccessRightLiveRead},
		"negative":      {Right: AccessRightLiveRead, CameraArg: Int(-1)},
		"segmentImages": {Right: AccessRightLiveRead},
	}})
	return gate
}

func answer(rights map[string]any) accessLookup {
	return func(context.Context, string, string) (map[string]any, error) { return rights, nil }
}

func testUser(access string) rpc.Caller {
	return rpc.Caller{Viewer: true, UserID: "u1", Access: access}
}

func passes(t *testing.T, gate *accessGate, caller rpc.Caller, method string, args ...any) bool {
	t.Helper()
	err := gate.authorize(context.Background(), caller, method, args)
	if err == nil {
		return true
	}
	var refused *rpc.RPCException
	if !errors.As(err, &refused) || refused.Code != rpc.ErrCodeForbidden {
		t.Fatalf("%s: got %v, want FORBIDDEN", method, err)
	}
	return false
}

func TestAccessGateChecksDeclaredMethods(t *testing.T) {
	t.Parallel()
	server := map[string]any{"faces:read": "all"}
	cases := []struct {
		name   string
		rights map[string]any
		method string
		args   []any
		want   bool
	}{
		{"own camera", testRights, "getClip", []any{"x", "cam1"}, true},
		{"other camera", testRights, "getClip", []any{"x", "cam2"}, false},
		{"no arguments", testRights, "getClip", nil, false},
		{"camera missing", testRights, "getClip", []any{"cam1"}, false},
		{"camera list", testRights, "getClip", []any{"x", []any{"cam1"}}, false},
		{"empty camera", testRights, "getClip", []any{"x", ""}, false},
		{"filters with one camera", testRights, "listClips", nil, true},
		{"filters with every camera", map[string]any{"recordings:read": "all"}, "listClips", nil, true},
		{"filters without a camera", map[string]any{"recordings:read": []any{}}, "listClips", nil, false},
		{"filters without the right", server, "listClips", nil, false},
		{"server right", server, "listFaces", nil, true},
		{"server right missing", testRights, "listFaces", nil, false},
		{"undeclared", testRights, "deleteAll", nil, false},
		{"unknown right", testRights, "unknownRight", nil, false},
		{"camera right without camera", testRights, "noCamera", nil, false},
		{"negative position", testRights, "negative", []any{"cam1"}, false},
		{"detector method", testRights, "embedImages", nil, true},
		{"detector method without the right", server, "embedImages", nil, false},
		{"detector method declared wrong", testRights, "segmentImages", nil, false},
	}
	for _, tc := range cases {
		if got := passes(t, testGate(answer(tc.rights)), testUser("a1"), tc.method, tc.args...); got != tc.want {
			t.Errorf("%s: passes = %v, want %v", tc.name, got, tc.want)
		}
	}
}

func TestAccessGateLeavesUnrestrictedCallersAlone(t *testing.T) {
	t.Parallel()
	gate := testGate(func(context.Context, string, string) (map[string]any, error) {
		t.Error("asked the server")
		return nil, nil
	})
	for _, caller := range []rpc.Caller{{UserID: "admin"}, {}, {Viewer: true}} {
		if !passes(t, gate, caller, "deleteAll") {
			t.Errorf("%+v was refused", caller)
		}
	}
	if !gate.accessOf(context.Background()).Can(AccessRightTerminalWrite, "") {
		t.Error("a call without a user has no full access")
	}
}

func TestAccessGateKnowsTheUserOfAServerCall(t *testing.T) {
	t.Parallel()
	asked := rpc.Caller{UserID: "u1", Access: "a1"}
	gate := testGate(answer(testRights))
	if !passes(t, gate, asked, "callAssistantTool") {
		t.Error("the call of the server was refused")
	}
	access, err := gate.load(context.Background(), asked)
	if err != nil || access.Can(AccessRightRecordingsRead, "cam2") || !access.Can(AccessRightRecordingsRead, "cam1") {
		t.Errorf("access %+v, %v", access, err)
	}
	if unrestricted(asked) {
		t.Error("the call has full access")
	}
	if passes(t, testGate(answer(nil)), asked, "callAssistantTool") {
		t.Error("a call without an answer passed")
	}
}

func TestAccessGateAsksOncePerAccess(t *testing.T) {
	t.Parallel()
	var asked atomic.Int32
	gate := testGate(func(context.Context, string, string) (map[string]any, error) {
		asked.Add(1)
		time.Sleep(10 * time.Millisecond)
		return testRights, nil
	})
	var group sync.WaitGroup
	for range 20 {
		group.Go(func() {
			if err := gate.authorize(context.Background(), testUser("a1"), "listClips", nil); err != nil {
				t.Error(err)
			}
		})
	}
	group.Wait()
	if got := asked.Load(); got != 1 {
		t.Errorf("asked %d times, want 1", got)
	}
	passes(t, gate, testUser("a2"), "listClips")
	if got := asked.Load(); got != 2 {
		t.Errorf("asked %d times, want 2", got)
	}
}

func TestAccessGateRefusesWithoutAnAnswer(t *testing.T) {
	t.Parallel()
	var down atomic.Bool
	down.Store(true)
	gate := testGate(func(context.Context, string, string) (map[string]any, error) {
		if down.Load() {
			return nil, errors.New("down")
		}
		return testRights, nil
	})
	if passes(t, gate, testUser("a1"), "listClips") {
		t.Error("passed without an answer")
	}
	down.Store(false)
	if !passes(t, gate, testUser("a1"), "listClips") {
		t.Error("a failed answer was kept")
	}
	if passes(t, testGate(answer(nil)), testUser("a1"), "listClips") {
		t.Error("passed with an access the server does not know")
	}
	if passes(t, gate, testUser(""), "listClips") {
		t.Error("passed without an access")
	}
}

func TestAccessGateACancelledCallKeepsTheAnswerForOthers(t *testing.T) {
	t.Parallel()
	gate := testGate(func(ctx context.Context, _, _ string) (map[string]any, error) {
		return testRights, ctx.Err()
	})
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	if err := gate.authorize(ctx, testUser("a1"), "listClips", nil); err != nil {
		t.Error(err)
	}
}

func TestAccessGateKeepsALimitedNumberOfAnswers(t *testing.T) {
	t.Parallel()
	var asked atomic.Int32
	gate := testGate(func(context.Context, string, string) (map[string]any, error) {
		asked.Add(1)
		return testRights, nil
	})
	for i := range maxAccessEntries + 1 {
		passes(t, gate, testUser(fmt.Sprintf("a%d", i)), "listClips")
	}
	passes(t, gate, testUser(fmt.Sprintf("a%d", maxAccessEntries)), "listClips")
	if got := int(asked.Load()); got != maxAccessEntries+1 || len(gate.entries) != maxAccessEntries || len(gate.order) != maxAccessEntries {
		t.Errorf("asked %d times, %d entries, %d in order", got, len(gate.entries), len(gate.order))
	}
	passes(t, gate, testUser("a0"), "listClips")
	if got := int(asked.Load()); got != maxAccessEntries+2 {
		t.Errorf("asked %d times, want %d", got, maxAccessEntries+2)
	}
}

func TestCallerAccessCameras(t *testing.T) {
	t.Parallel()
	access := newCallerAccess(map[string]any{"recordings:read": []any{"cam1", "cam2"}, "live:read": "all"})
	ids, all := access.Cameras(AccessRightRecordingsRead)
	slices.Sort(ids)
	if all || !slices.Equal(ids, []string{"cam1", "cam2"}) {
		t.Errorf("recordings: %v, %v", ids, all)
	}
	if _, all := access.Cameras(AccessRightLiveRead); !all {
		t.Error("live does not cover every camera")
	}
	if ids, all := access.Cameras(AccessRightEventsRead); all || len(ids) != 0 {
		t.Errorf("events: %v, %v", ids, all)
	}
	if (CallerAccess{}).Can(AccessRightLiveRead, "cam1") {
		t.Error("the zero value allows something")
	}
}
