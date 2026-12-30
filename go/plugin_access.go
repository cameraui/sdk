package sdk

import "context"

// AccessRight is a right a user can have, as area and level. A user with the
// write level of an area also has its read level.
type AccessRight string

// Rights that are given for single cameras.
const (
	AccessRightLiveRead        AccessRight = "live:read"
	AccessRightTalkWrite       AccessRight = "talk:write"
	AccessRightPtzWrite        AccessRight = "ptz:write"
	AccessRightControlsRead    AccessRight = "controls:read"
	AccessRightControlsWrite   AccessRight = "controls:write"
	AccessRightLocksRead       AccessRight = "locks:read"
	AccessRightLocksWrite      AccessRight = "locks:write"
	AccessRightPrivacyWrite    AccessRight = "privacy:write"
	AccessRightEventsRead      AccessRight = "events:read"
	AccessRightEventsWrite     AccessRight = "events:write"
	AccessRightRecordingsRead  AccessRight = "recordings:read"
	AccessRightRecordingsWrite AccessRight = "recordings:write"
	AccessRightExportWrite     AccessRight = "export:write"
	AccessRightDeleteWrite     AccessRight = "delete:write"
	AccessRightAnalysisRead    AccessRight = "analysis:read"
	AccessRightSharesRead      AccessRight = "shares:read"
	AccessRightSharesWrite     AccessRight = "shares:write"
	AccessRightSettingsRead    AccessRight = "settings:read"
	AccessRightSettingsWrite   AccessRight = "settings:write"
	AccessRightSourcesRead     AccessRight = "sources:read"
	AccessRightSourcesWrite    AccessRight = "sources:write"
	AccessRightCamerasRead     AccessRight = "cameras:read"
	AccessRightCamerasWrite    AccessRight = "cameras:write"
)

// Rights that count for the whole server.
const (
	AccessRightSensorsRead             AccessRight = "sensors:read"
	AccessRightSensorsWrite            AccessRight = "sensors:write"
	AccessRightRoomsWrite              AccessRight = "rooms:write"
	AccessRightFacesRead               AccessRight = "faces:read"
	AccessRightFacesWrite              AccessRight = "faces:write"
	AccessRightAlertsRead              AccessRight = "alerts:read"
	AccessRightAlertsWrite             AccessRight = "alerts:write"
	AccessRightAutomationsRead         AccessRight = "automations:read"
	AccessRightAutomationsWrite        AccessRight = "automations:write"
	AccessRightAutomationsRunWrite     AccessRight = "automations_run:write"
	AccessRightAutomationsWebWrite     AccessRight = "automations_web:write"
	AccessRightAssistantWrite          AccessRight = "assistant:write"
	AccessRightAssistantSettingsRead   AccessRight = "assistant_settings:read"
	AccessRightAssistantSettingsWrite  AccessRight = "assistant_settings:write"
	AccessRightSystemNotificationsRead AccessRight = "system_notifications:read"
	AccessRightRecordingSettingsRead   AccessRight = "recording_settings:read"
	AccessRightRecordingSettingsWrite  AccessRight = "recording_settings:write"
	AccessRightCastWrite               AccessRight = "cast:write"
	AccessRightUsersRead               AccessRight = "users:read"
	AccessRightUsersWrite              AccessRight = "users:write"
	AccessRightAuditRead               AccessRight = "audit:read"
	AccessRightMetricsRead             AccessRight = "metrics:read"
	AccessRightLogsRead                AccessRight = "logs:read"
	AccessRightLogsWrite               AccessRight = "logs:write"
	AccessRightTrainingRead            AccessRight = "training:read"
	AccessRightTrainingWrite           AccessRight = "training:write"
	AccessRightMqttRead                AccessRight = "mqtt:read"
	AccessRightMqttWrite               AccessRight = "mqtt:write"
	AccessRightInstancesRead           AccessRight = "instances:read"
	AccessRightInstancesWrite          AccessRight = "instances:write"
	AccessRightPluginsRead             AccessRight = "plugins:read"
	AccessRightPluginsWrite            AccessRight = "plugins:write"
	AccessRightUpdatesRead             AccessRight = "updates:read"
	AccessRightUpdatesWrite            AccessRight = "updates:write"
	AccessRightWorkersRead             AccessRight = "workers:read"
	AccessRightWorkersWrite            AccessRight = "workers:write"
	AccessRightRemoteRead              AccessRight = "remote:read"
	AccessRightRemoteWrite             AccessRight = "remote:write"
	AccessRightStreamingRead           AccessRight = "streaming:read"
	AccessRightStreamingWrite          AccessRight = "streaming:write"
	AccessRightBackupRead              AccessRight = "backup:read"
	AccessRightBackupWrite             AccessRight = "backup:write"
	AccessRightSystemRead              AccessRight = "system:read"
	AccessRightSystemWrite             AccessRight = "system:write"
	AccessRightPluginsInstallWrite     AccessRight = "plugins_install:write"
	AccessRightWorkersPairWrite        AccessRight = "workers_pair:write"
	AccessRightBackupRestoreWrite      AccessRight = "backup_restore:write"
	AccessRightConfigWrite             AccessRight = "config:write"
	AccessRightTerminalWrite           AccessRight = "terminal:write"
)

// CameraRights is every right an administrator can give for single cameras.
var CameraRights = []AccessRight{
	AccessRightLiveRead,
	AccessRightTalkWrite,
	AccessRightPtzWrite,
	AccessRightControlsRead,
	AccessRightControlsWrite,
	AccessRightLocksRead,
	AccessRightLocksWrite,
	AccessRightPrivacyWrite,
	AccessRightEventsRead,
	AccessRightEventsWrite,
	AccessRightRecordingsRead,
	AccessRightRecordingsWrite,
	AccessRightExportWrite,
	AccessRightDeleteWrite,
	AccessRightAnalysisRead,
	AccessRightSharesRead,
	AccessRightSharesWrite,
	AccessRightSettingsRead,
	AccessRightSettingsWrite,
	AccessRightSourcesRead,
	AccessRightSourcesWrite,
	AccessRightCamerasRead,
	AccessRightCamerasWrite,
}

// ServerRights is every right that counts for the whole server.
var ServerRights = []AccessRight{
	AccessRightSensorsRead,
	AccessRightSensorsWrite,
	AccessRightRoomsWrite,
	AccessRightFacesRead,
	AccessRightFacesWrite,
	AccessRightAlertsRead,
	AccessRightAlertsWrite,
	AccessRightAutomationsRead,
	AccessRightAutomationsWrite,
	AccessRightAutomationsRunWrite,
	AccessRightAutomationsWebWrite,
	AccessRightAssistantWrite,
	AccessRightAssistantSettingsRead,
	AccessRightAssistantSettingsWrite,
	AccessRightSystemNotificationsRead,
	AccessRightRecordingSettingsRead,
	AccessRightRecordingSettingsWrite,
	AccessRightCastWrite,
	AccessRightUsersRead,
	AccessRightUsersWrite,
	AccessRightAuditRead,
	AccessRightMetricsRead,
	AccessRightLogsRead,
	AccessRightLogsWrite,
	AccessRightTrainingRead,
	AccessRightTrainingWrite,
	AccessRightMqttRead,
	AccessRightMqttWrite,
	AccessRightInstancesRead,
	AccessRightInstancesWrite,
	AccessRightPluginsRead,
	AccessRightPluginsWrite,
	AccessRightUpdatesRead,
	AccessRightUpdatesWrite,
	AccessRightWorkersRead,
	AccessRightWorkersWrite,
	AccessRightRemoteRead,
	AccessRightRemoteWrite,
	AccessRightStreamingRead,
	AccessRightStreamingWrite,
	AccessRightBackupRead,
	AccessRightBackupWrite,
	AccessRightSystemRead,
	AccessRightSystemWrite,
	AccessRightPluginsInstallWrite,
	AccessRightWorkersPairWrite,
	AccessRightBackupRestoreWrite,
	AccessRightConfigWrite,
	AccessRightTerminalWrite,
}

// MethodAccessProvider is implemented by a plugin that opens methods to users
// who are not administrators. Without it only administrators, the server and
// other plugins call the plugin.
//
// Example:
//
//	func (p *MyPlugin) MethodAccess() map[string]sdk.MethodAccess {
//	    return map[string]sdk.MethodAccess{
//	        "getClip":   {Right: sdk.AccessRightRecordingsRead, CameraArg: sdk.Int(0)},
//	        "listClips": {Right: sdk.AccessRightRecordingsRead, Filters: true},
//	    }
//	}
type MethodAccessProvider interface {
	// MethodAccess returns the right each open method needs, by method name on
	// the wire.
	MethodAccess() map[string]MethodAccess
}

// MethodAccess is the right a user needs to call a method of the plugin. A
// camera right also needs CameraArg or Filters, otherwise the method stays
// with administrators.
type MethodAccess struct {
	// Right is the right a user needs.
	Right AccessRight `msgpack:"right" json:"right"`
	// CameraArg is the position of the argument with the camera ID, the context not counted. The host checks the right on that camera before the method runs.
	CameraArg *int `msgpack:"cameraArg,omitempty" json:"cameraArg,omitempty"`
	// Filters means the method spans several cameras and leaves out what CallerAccess does not allow. The host only checks that the user has the right on one of them.
	Filters bool `msgpack:"filters,omitempty" json:"filters,omitempty"`
	// LogArgs holds names for the arguments the audit log keeps with the call, by position, the context not counted. An empty name leaves one out, a list is kept as its length. Never name a secret.
	LogArgs []string `msgpack:"logArgs,omitempty" json:"logArgs,omitempty"`
}

// CallerAccess is what the user behind a call may do. The zero value allows
// nothing.
//
// Example:
//
//	access := p.api.CallerAccess(ctx)
//	if access.Can(sdk.AccessRightRecordingsRead, clip.CameraID) {
//	    clips = append(clips, clip)
//	}
type CallerAccess struct {
	full   bool
	rights map[AccessRight]accessReach
}

type accessReach struct {
	all     bool
	cameras map[string]struct{}
}

// Can reports whether the user has a right, a camera right on the given
// camera. A right that counts for the whole server takes an empty cameraID.
func (a CallerAccess) Can(right AccessRight, cameraID string) bool {
	if a.full {
		return true
	}
	reach, ok := a.rights[right]
	if !ok {
		return false
	}
	_, onCamera := reach.cameras[cameraID]
	return reach.all || onCamera
}

// Cameras returns the IDs of the cameras the user has a camera right on, or
// all when the right covers every camera.
func (a CallerAccess) Cameras(right AccessRight) (ids []string, all bool) {
	if a.full {
		return nil, true
	}
	reach := a.rights[right]
	if reach.all {
		return nil, true
	}
	ids = make([]string, 0, len(reach.cameras))
	for id := range reach.cameras {
		ids = append(ids, id)
	}
	return ids, false
}

// CallerAccess returns what the user behind the call of ctx may do. An
// administrator, the server and other plugins may do everything.
func (a *PluginAPI) CallerAccess(ctx context.Context) CallerAccess {
	return a.accessGate.accessOf(ctx)
}
