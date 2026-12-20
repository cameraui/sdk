package sdk

import (
	"errors"
	"os"
	"path/filepath"
	"testing"
)

func writeTemp(t *testing.T) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), "clip.mp4")
	if err := os.WriteFile(path, []byte("0123456789"), 0o600); err != nil {
		t.Fatal(err)
	}
	return path
}

func TestFileServerServesAndDeletesAnOfferedFile(t *testing.T) {
	path := writeTemp(t)
	fs := &fileServer{offered: map[string]struct{}{}}
	fs.offer(path, "")

	stat, _ := fs.StatFile(path)
	if !stat.Exists || stat.Size != 10 {
		t.Fatalf("stat = %+v", stat)
	}
	chunk, err := fs.ReadFileChunk(path, 2, 3)
	if err != nil || string(chunk) != "234" {
		t.Fatalf("chunk = %q, %v", chunk, err)
	}
	if err := fs.DeleteFile(path); err != nil {
		t.Fatal(err)
	}
	if _, err := os.Stat(path); !errors.Is(err, os.ErrNotExist) {
		t.Fatal("the file is still there")
	}
}

func TestFileServerLeavesFilesNobodyOffered(t *testing.T) {
	path := writeTemp(t)
	fs := &fileServer{offered: map[string]struct{}{}}

	if stat, _ := fs.StatFile(path); stat.Exists {
		t.Fatal("stat shows a file nobody offered")
	}
	if _, err := fs.ReadFileChunk(path, 0, 3); !errors.Is(err, errNotOffered) {
		t.Fatalf("read err = %v", err)
	}
	if err := fs.DeleteFile(path); !errors.Is(err, errNotOffered) {
		t.Fatalf("delete err = %v", err)
	}
	if _, err := os.Stat(path); err != nil {
		t.Fatal("the file was deleted")
	}
}

func TestFileServerRefusesChunkRangesOutsideTheLimits(t *testing.T) {
	path := writeTemp(t)
	fs := &fileServer{offered: map[string]struct{}{}}
	fs.offer(path)

	for _, r := range [][2]int64{{0, -1}, {-1, 3}, {0, maxChunkBytes + 1}} {
		if _, err := fs.ReadFileChunk(path, r[0], r[1]); !errors.Is(err, errInvalidChunk) {
			t.Fatalf("range %v err = %v", r, err)
		}
	}
}
