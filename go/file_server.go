package sdk

import (
	"errors"
	"os"
	"sync"

	rpc "github.com/cameraui/rpc/go"
)

const maxChunkBytes = 1024 * 1024

var (
	errNotOffered   = errors.New("this file was not offered for download")
	errInvalidChunk = errors.New("invalid chunk range")
)

type fileServeStat struct {
	Exists bool  `msgpack:"exists" json:"exists"`
	Size   int64 `msgpack:"size" json:"size"`
}

type fileServer struct {
	cleanup rpc.CleanupFunc
	mu      sync.Mutex
	offered map[string]struct{}
}

func newFileServer(client *rpc.Client, pluginID string) (*fileServer, error) {
	fs := &fileServer{offered: map[string]struct{}{}}
	ns := getPluginNamespaces(pluginID)

	cleanup, err := registerHandler(client, ns.PluginFileServeRPC, fs)
	if err != nil {
		return nil, err
	}
	fs.cleanup = cleanup
	return fs, nil
}

func (fs *fileServer) StatFile(filePath string) (fileServeStat, error) {
	if !fs.isOffered(filePath) {
		return fileServeStat{Exists: false, Size: 0}, nil
	}
	info, err := os.Stat(filePath)
	if err != nil || info.IsDir() {
		return fileServeStat{Exists: false, Size: 0}, nil
	}
	return fileServeStat{Exists: true, Size: info.Size()}, nil
}

func (fs *fileServer) ReadFileChunk(filePath string, offset int64, length int64) ([]byte, error) {
	if !fs.isOffered(filePath) {
		return nil, errNotOffered
	}
	if offset < 0 || length < 0 || length > maxChunkBytes {
		return nil, errInvalidChunk
	}
	f, err := os.Open(filePath)
	if err != nil {
		return nil, err
	}
	defer func() { _ = f.Close() }()

	buf := make([]byte, length)
	n, err := f.ReadAt(buf, offset)
	if err != nil && n == 0 {
		// EOF at offset with no bytes: an empty chunk signals done
		return []byte{}, nil
	}
	return buf[:n], nil
}

func (fs *fileServer) DeleteFile(filePath string) error {
	fs.mu.Lock()
	_, ok := fs.offered[filePath]
	delete(fs.offered, filePath)
	fs.mu.Unlock()
	if !ok {
		return errNotOffered
	}
	_ = os.Remove(filePath)
	return nil
}

func (fs *fileServer) offer(paths ...string) {
	fs.mu.Lock()
	defer fs.mu.Unlock()
	for _, path := range paths {
		if path != "" {
			fs.offered[path] = struct{}{}
		}
	}
}

func (fs *fileServer) isOffered(filePath string) bool {
	fs.mu.Lock()
	defer fs.mu.Unlock()
	_, ok := fs.offered[filePath]
	return ok
}

func (fs *fileServer) close() {
	if fs.cleanup != nil {
		_ = fs.cleanup()
		fs.cleanup = nil
	}
}
