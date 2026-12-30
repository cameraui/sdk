package sdk

import (
	"context"
	"fmt"
	"os"
	"time"

	rpc "github.com/cameraui/rpc/go"
)

// SensorHistoryEntry is one recorded change of one sensor property.
type SensorHistoryEntry struct {
	// SensorID is the id of the sensor it belongs to.
	SensorID string `msgpack:"sensorId" json:"sensorId"`
	// Property is the property name, e.g. "detected" or "current".
	Property string `msgpack:"property" json:"property"`
	// Value is the value it changed to.
	Value any `msgpack:"value" json:"value"`
	// Timestamp is when it changed, in milliseconds.
	Timestamp int64 `msgpack:"timestamp" json:"timestamp"`
}

// AssistantAskImage is one picture of an AssistantAskRequest.
type AssistantAskImage struct {
	// Data is the encoded picture.
	Data []byte `msgpack:"data" json:"data"`
	// MimeType is the media type of the picture, e.g. "image/jpeg".
	MimeType string `msgpack:"mimeType" json:"mimeType"`
}

// AssistantAskRequest is one completion request to the assistant model the
// admin assigned to this plugin.
type AssistantAskRequest struct {
	// Prompt is the user message.
	Prompt string `msgpack:"prompt" json:"prompt"`
	// System is an optional system instruction.
	System string `msgpack:"system,omitempty" json:"system,omitempty"`
	// Images are the pictures for the request, sent only when the answering model sees pictures.
	Images []AssistantAskImage `msgpack:"images,omitempty" json:"images,omitempty"`
	// OutputSchema is the JSON schema of the expected answer; the result then carries JSON.
	OutputSchema map[string]any `msgpack:"outputSchema,omitempty" json:"outputSchema,omitempty"`
	// TimeoutMs is the timeout in milliseconds, default 45 s, at most 300 s.
	TimeoutMs int `msgpack:"timeoutMs,omitempty" json:"timeoutMs,omitempty"`
	// ModelID is the id of a configured model to answer with instead of the assigned one. The plugin still needs access, an unknown id falls back to the assigned model.
	ModelID string `msgpack:"modelId,omitempty" json:"modelId,omitempty"`
}

// AssistantAskUsage counts the tokens one ask consumed.
type AssistantAskUsage struct {
	// PromptTokens is the number of tokens of the request.
	PromptTokens int `msgpack:"promptTokens" json:"promptTokens"`
	// CompletionTokens is the number of tokens of the answer.
	CompletionTokens int `msgpack:"completionTokens" json:"completionTokens"`
}

// AssistantAskResult is the answer of CoreManager.AssistantAsk.
type AssistantAskResult struct {
	// OK reports whether the model answered, otherwise Reason and Message say why the call did not run.
	OK bool `msgpack:"ok" json:"ok"`
	// Text is the answer text.
	Text string `msgpack:"text,omitempty" json:"text,omitempty"`
	// JSON is the parsed answer, set when OutputSchema was given.
	JSON any `msgpack:"json,omitempty" json:"json,omitempty"`
	// Usage counts the tokens the call consumed.
	Usage AssistantAskUsage `msgpack:"usage,omitempty" json:"usage"`
	// Reason says why the call did not run: not_allowed, unconfigured, timeout or error.
	Reason string `msgpack:"reason,omitempty" json:"reason,omitempty"`
	// Message describes the failure.
	Message string `msgpack:"message,omitempty" json:"message,omitempty"`
}

// AssistantAccess says whether this plugin may use the assistant model and
// what the assigned entry can do.
type AssistantAccess struct {
	// Allowed is true when the admin allowed this plugin under Settings, Assistant.
	Allowed bool `msgpack:"allowed" json:"allowed"`
	// Model is the model id of the assigned entry, empty when not allowed.
	Model string `msgpack:"model,omitempty" json:"model,omitempty"`
	// Vision is the result of the picture probe for the assigned entry, nil when unknown.
	Vision *bool `msgpack:"vision" json:"vision"`
	// Language is the language the assistant answers in ("de"), the instance language unless the assistant settings pick another one. Can be empty on servers before 2.5.0.
	Language string `msgpack:"language,omitempty" json:"language,omitempty"`
}

type assistantAskWire struct {
	AssistantAskRequest
	PluginID string `msgpack:"pluginId" json:"pluginId"`
}

// CoreManagerEvent is the payload emitted by CoreManager.OnEvent. The event
// types are listed there.
type CoreManagerEvent struct {
	// Type is the event type identifier (e.g. "cloudAccountChanged").
	Type string
	// Data is the event-specific payload. Shape depends on the event type.
	Data any
}

// PluginCallOptions changes how calls through a proxy from ConnectToPlugin
// wait for an answer.
type PluginCallOptions struct {
	// Timeout replaces the default timeout of each attempt; zero keeps it.
	Timeout time.Duration
	// NoRetry fails a call at once when no process serves the method, instead of retrying for about 3.5 s.
	NoRetry bool
}

// CoreManager provides system-level operations.
//
// Exposes cross-cutting services like the FFmpeg binary path, server
// addresses, the cloud server id, inter-plugin lookup, and a stream of
// core system events. Accessed via api.CoreManager from within a plugin.
type CoreManager struct {
	client      *rpc.Client
	proxy       *rpc.Proxy
	logger      *Logger
	closeSub    func()
	event       *Subject[CoreManagerEvent]
	connections map[string]*pluginProxy
}

func newCoreManager(client *rpc.Client, logger *Logger) *CoreManager {
	ns := getCoreManagerNamespaces()
	return &CoreManager{
		client:      client,
		proxy:       client.CreateProxy(ns.CoreManagerRPC),
		logger:      logger,
		event:       NewSubject[CoreManagerEvent](),
		connections: make(map[string]*pluginProxy),
	}
}

// OnEvent returns an Observable for core manager events (e.g. cloud account
// changes, "assistantModelChanged" with pluginId and configured,
// "languageChanged" with language, "unitSystemChanged" with unitSystem).
func (cm *CoreManager) OnEvent() *Observable[CoreManagerEvent] {
	return cm.event.AsObservable()
}

// AssistantAsk asks the assistant model for one completion. The admin decides
// under Settings, Assistant which plugins may use the model and which entry
// they get; the key never reaches the plugin.
//
// Example:
//
//	answer, err := api.CoreManager.AssistantAsk(ctx, &sdk.AssistantAskRequest{
//	    System:   "Answer with one word.",
//	    Prompt:   "Is there a person in this picture?",
//	    Images:   []sdk.AssistantAskImage{{Data: jpeg, MimeType: "image/jpeg"}},
//	})
//	if err == nil && answer.OK {
//	    fmt.Println(answer.Text)
//	}
func (cm *CoreManager) AssistantAsk(ctx context.Context, request *AssistantAskRequest) (*AssistantAskResult, error) {
	var result AssistantAskResult
	wire := &assistantAskWire{AssistantAskRequest: *request, PluginID: os.Getenv("PLUGIN_ID")}
	if err := cm.InvokeInto(ctx, &result, "assistantAsk", wire); err != nil {
		return nil, err
	}
	return &result, nil
}

// AssistantAccess reports whether this plugin may use the assistant model and
// what the assigned entry can do. Subscribe to OnEvent for
// "assistantModelChanged" to learn about changes while running.
func (cm *CoreManager) AssistantAccess(ctx context.Context) (*AssistantAccess, error) {
	var access AssistantAccess
	if err := cm.InvokeInto(ctx, &access, "assistantAccess", os.Getenv("PLUGIN_ID")); err != nil {
		return nil, err
	}
	return &access, nil
}

// GetFFmpegPath returns the path to the FFmpeg binary.
func (cm *CoreManager) GetFFmpegPath() (string, error) {
	// remote-hosted: the worker injects its own ffmpeg, the master's path is on another machine
	if path := os.Getenv("CAMERAUI_FFMPEG_PATH"); path != "" {
		return path, nil
	}

	ctx := context.Background()
	result, err := cm.proxy.Invoke(ctx, "getFFmpegPath")
	if err != nil {
		return "", fmt.Errorf("getFFmpegPath: %w", err)
	}
	path, ok := result.(string)
	if !ok {
		return "", fmt.Errorf("getFFmpegPath: unexpected result type %T", result)
	}
	return path, nil
}

// GetServerAddresses returns the server addresses (IP addresses the server
// is listening on). A plugin running on a worker gets the addresses selected
// for that worker, empty when none are selected.
func (cm *CoreManager) GetServerAddresses() ([]string, error) {
	ctx := context.Background()
	result, err := cm.proxy.Invoke(ctx, "getServerAddresses", os.Getenv("PLUGIN_ID"))
	if err != nil {
		return nil, fmt.Errorf("getServerAddresses: %w", err)
	}

	switch v := result.(type) {
	case []any:
		addresses := make([]string, 0, len(v))
		for _, item := range v {
			if s, ok := item.(string); ok {
				addresses = append(addresses, s)
			}
		}
		return addresses, nil
	case []string:
		return v, nil
	default:
		return nil, fmt.Errorf("getServerAddresses: unexpected result type %T", result)
	}
}

// GetCloudServerID returns the cloud server identity this server is registered as.
//
// Returns the cloud server_id from the active cloud pairing, or an empty
// string when the server is not connected to the cloud.
func (cm *CoreManager) GetCloudServerID() (string, error) {
	ctx := context.Background()
	result, err := cm.proxy.Invoke(ctx, "getCloudServerId")
	if err != nil {
		return "", fmt.Errorf("getCloudServerId: %w", err)
	}
	if result == nil {
		return "", nil
	}
	id, ok := result.(string)
	if !ok {
		return "", fmt.Errorf("getCloudServerId: unexpected result type %T", result)
	}
	return id, nil
}

// GetRestoreGeneration returns the id of the last restore on this server.
//
// It changes every time a backup is restored or a restore is undone and is empty
// before the first one. A plugin that keeps credentials for an outside service
// compares it with the id it saw when storing them: a different one means they
// came back with a backup and may be outdated.
func (cm *CoreManager) GetRestoreGeneration() (string, error) {
	ctx := context.Background()
	result, err := cm.proxy.Invoke(ctx, "getRestoreGeneration")
	if err != nil {
		return "", fmt.Errorf("getRestoreGeneration: %w", err)
	}
	if result == nil {
		return "", nil
	}
	generation, ok := result.(string)
	if !ok {
		return "", fmt.Errorf("getRestoreGeneration: unexpected result type %T", result)
	}
	return generation, nil
}

// GetInstanceID returns the id of this camera.ui installation.
//
// A copy of the server made from a backup gets a new id, while a move or an
// undone restore keeps it. A plugin that announces itself on the network under
// a fixed identity compares it with the id it saw before: a different one means
// it now runs on a copy and must not reuse that identity.
//
// Servers older than 2.4.0 do not know the call and return an error.
func (cm *CoreManager) GetInstanceID() (string, error) {
	ctx := context.Background()
	result, err := cm.proxy.Invoke(ctx, "getInstanceId")
	if err != nil {
		return "", fmt.Errorf("getInstanceId: %w", err)
	}
	if result == nil {
		return "", nil
	}
	id, ok := result.(string)
	if !ok {
		return "", fmt.Errorf("getInstanceId: unexpected result type %T", result)
	}
	return id, nil
}

// GetLanguage returns the instance language the admin picked under Settings,
// System, a language code like "de".
//
// Notifications and other texts a plugin writes without a user in front use
// it. Subscribe to OnEvent for "languageChanged" to learn about changes while
// running.
//
// Example:
//
//	language, err := api.CoreManager.GetLanguage()
//	if err != nil {
//		language = "en"
//	}
func (cm *CoreManager) GetLanguage() (string, error) {
	ctx := context.Background()
	result, err := cm.proxy.Invoke(ctx, "getLanguage")
	if err != nil {
		return "", fmt.Errorf("getLanguage: %w", err)
	}
	language, ok := result.(string)
	if !ok {
		return "", fmt.Errorf("getLanguage: unexpected result type %T", result)
	}
	return language, nil
}

// GetUnitSystem returns the unit system the admin picked under Settings,
// System.
//
// Readings keep their own unit. Texts a plugin writes for a person convert
// with ToUnitSystem. Subscribe to OnEvent for "unitSystemChanged" to learn
// about changes while running.
//
// Example:
//
//	system, err := api.CoreManager.GetUnitSystem()
//	if err != nil {
//		system = sdk.UnitSystemMetric
//	}
func (cm *CoreManager) GetUnitSystem() (UnitSystem, error) {
	ctx := context.Background()
	result, err := cm.proxy.Invoke(ctx, "getUnitSystem")
	if err != nil {
		return "", fmt.Errorf("getUnitSystem: %w", err)
	}
	system, ok := result.(string)
	if !ok {
		return "", fmt.Errorf("getUnitSystem: unexpected result type %T", result)
	}
	return UnitSystem(system), nil
}

// GetPluginsByInterface returns all installed, enabled plugins that implement a
// specific interface. Plugins the admin disabled are excluded. A returned plugin
// may still be starting up or may have crashed, so a call into one can fail.
func (cm *CoreManager) GetPluginsByInterface(interfaceName PluginInterface) ([]PluginInfo, error) {
	ctx := context.Background()
	result, err := cm.proxy.Invoke(ctx, "getPluginsByInterface", string(interfaceName))
	if err != nil {
		return nil, fmt.Errorf("getPluginsByInterface: %w", err)
	}
	if result == nil {
		return nil, nil
	}

	arr, ok := result.([]any)
	if !ok {
		return nil, fmt.Errorf("getPluginsByInterface: unexpected result type %T", result)
	}

	var plugins []PluginInfo
	for _, item := range arr {
		info := PluginInfo{}
		if err := decodePluginInfo(item, &info); err != nil {
			continue
		}
		plugins = append(plugins, info)
	}

	return plugins, nil
}

// InvokeInto calls a host method by name and decodes the result into out.
//
// It is the escape hatch for host methods that have no typed wrapper here,
// which are the ones camera.ui's own plugins use and nothing else. They carry
// no compatibility promise: names and shapes may change with any server
// release. Pass nil for out to ignore the result.
func (cm *CoreManager) InvokeInto(ctx context.Context, out any, method string, args ...any) error {
	result, err := cm.proxy.Invoke(ctx, method, args...)
	if err != nil {
		return fmt.Errorf("%s: %w", method, err)
	}
	if out == nil || result == nil {
		return nil
	}

	encoded, err := rpc.Encode(result)
	if err != nil {
		return fmt.Errorf("%s: %w", method, err)
	}
	if err := rpc.Decode(encoded, out); err != nil {
		return fmt.Errorf("%s: %w", method, err)
	}

	return nil
}

// ConnectToPlugin connects to a plugin by name and returns a proxy for RPC calls.
// Returns nil if the plugin is not found. Connections are cached. WithOptions
// on the proxy changes timeout and retry for its calls.
func (cm *CoreManager) ConnectToPlugin(pluginName string) (*pluginProxy, error) {
	plugin, err := cm.getPlugin(pluginName)
	if err != nil {
		return nil, err
	}
	if plugin == nil {
		return nil, nil
	}

	ns := getPluginNamespaces(plugin.ID)
	if existing, ok := cm.connections[ns.PluginChildRPC]; ok {
		return existing, nil
	}

	pp := &pluginProxy{
		proxy: cm.client.CreateProxy(ns.PluginChildRPC),
	}
	cm.connections[ns.PluginChildRPC] = pp
	return pp, nil
}

func (cm *CoreManager) callerAccess(ctx context.Context, userID, access string) (map[string]any, error) {
	var answer struct {
		Rights map[string]any `msgpack:"rights"`
	}
	if err := cm.InvokeInto(ctx, &answer, "getCallerAccess", userID, access); err != nil {
		return nil, err
	}
	return answer.Rights, nil
}

func (cm *CoreManager) init() error {
	ns := getCoreManagerNamespaces()
	unsub, err := cm.client.Subscribe(ns.CoreManagerSubject, func(data []byte) {
		var msg map[string]any
		if !decodeMsgpack(cm.logger, data, &msg, "CoreManagerEvent") {
			return
		}
		cm.handleCoreEvent(msg)
	})
	if err != nil {
		return fmt.Errorf("failed to subscribe to core events: %w", err)
	}
	cm.closeSub = unsub
	return nil
}

func (cm *CoreManager) close() {
	if cm.closeSub != nil {
		cm.closeSub()
		cm.closeSub = nil
	}
	if cm.event != nil {
		cm.event.Complete()
	}
}

func (cm *CoreManager) handleCoreEvent(msg map[string]any) {
	eventType, _ := msg["type"].(string)
	if eventType == "" {
		return
	}
	cm.event.Next(CoreManagerEvent{Type: eventType, Data: msg["data"]})
}

func (cm *CoreManager) getPlugin(pluginName string) (*PluginInfo, error) {
	ctx := context.Background()
	result, err := cm.proxy.Invoke(ctx, "getPlugin", pluginName)
	if err != nil {
		return nil, fmt.Errorf("getPlugin: %w", err)
	}
	if result == nil {
		return nil, nil
	}

	info := &PluginInfo{}
	if err := decodePluginInfo(result, info); err != nil {
		return nil, fmt.Errorf("getPlugin: %w", err)
	}

	return info, nil
}

type pluginProxy struct {
	proxy *rpc.Proxy
}

// Invoke calls a method on the remote plugin and returns the result.
func (pp *pluginProxy) Invoke(ctx context.Context, method string, args ...any) (any, error) {
	return pp.proxy.Invoke(ctx, method, args...)
}

// WithOptions returns a proxy to the same plugin whose calls use opts. A
// probe for an optional method can skip the retry this way.
//
// Example:
//
//	probe := proxy.WithOptions(sdk.PluginCallOptions{NoRetry: true})
//	result, err := probe.Invoke(ctx, "getTextEmbeddings", "a red car")
func (pp *pluginProxy) WithOptions(opts PluginCallOptions) *pluginProxy {
	return &pluginProxy{proxy: pp.proxy.WithOptions(requestOptions(opts))}
}

func decodePluginInfo(v any, out *PluginInfo) error {
	encoded, err := rpc.Encode(v)
	if err != nil {
		return err
	}
	return rpc.Decode(encoded, out)
}

func requestOptions(opts PluginCallOptions) rpc.RequestOptions {
	request := rpc.RequestOptions{Timeout: opts.Timeout}
	if opts.NoRetry {
		request.NoResponderRetry = &rpc.NoResponderRetryOptions{MaxRetries: -1}
	}
	return request
}
