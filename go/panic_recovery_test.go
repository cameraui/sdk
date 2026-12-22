package sdk

import (
	"context"
	"testing"
)

func TestAPanicInACallKeepsThePluginRunning(t *testing.T) {
	plugin := liveClient(t, "plugin")
	caller := liveClient(t, "caller")
	cleanup, err := registerHandler(plugin, "panic.test", map[string]any{
		"boom": func(list []int) int { return list[3] },
		"echo": func(v string) string { return v },
	})
	if err != nil {
		t.Fatal(err)
	}
	defer cleanup() //nolint:errcheck
	proxy := caller.CreateProxy("panic.test")
	if _, err := proxy.Invoke(context.Background(), "boom", []int{1}); err == nil {
		t.Error("the caller got no error")
	}
	if got, err := proxy.Invoke(context.Background(), "echo", "on"); err != nil || got != "on" {
		t.Errorf("the next call got %v, %v", got, err)
	}
}
