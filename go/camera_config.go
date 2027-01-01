package sdk

// CameraInput is a camera video input/source with resolved URLs.
type CameraInput struct {
	// ID is the unique source ID.
	ID string `msgpack:"_id" json:"_id"`
	// Name is the source display name.
	Name string `msgpack:"name,omitempty" json:"name,omitempty"`
	// Role is the resolution role of this source.
	Role CameraRole `msgpack:"role,omitempty" json:"role,omitempty"`
	// UseForSnapshot indicates whether this source is used for snapshots.
	UseForSnapshot bool `msgpack:"useForSnapshot,omitempty" json:"useForSnapshot,omitempty"`
	// HotMode keeps the connection always active.
	HotMode bool `msgpack:"hotMode,omitempty" json:"hotMode,omitempty"`
	// Preload keeps a keyframe cache for this source so the view opens faster.
	// Use HotMode to keep the stream connected.
	Preload bool `msgpack:"preload,omitempty" json:"preload,omitempty"`
	// Muted strips the audio track from this source.
	Muted bool `msgpack:"muted,omitempty" json:"muted,omitempty"`
	// BackchannelDisabled drops the talk channel of this source, so clients get no microphone.
	BackchannelDisabled bool `msgpack:"backchannelDisabled,omitempty" json:"backchannelDisabled,omitempty"`
	// Timeout is the seconds without media before the stream reconnects. Zero
	// means the host default: 5 for cameras, 60 for plugin-served sources.
	Timeout int `msgpack:"timeout,omitempty" json:"timeout,omitempty"`
	// HandshakeTimeout is the seconds allowed per RTSP request while
	// connecting. Raise it for cameras that wake slowly. Zero means 5.
	HandshakeTimeout int `msgpack:"handshakeTimeout,omitempty" json:"handshakeTimeout,omitempty"`
	// Urls are the generated streaming URLs.
	Urls StreamUrls `msgpack:"urls,omitempty" json:"urls"`
	// VideoCodec is the probed video codec of this source. Filled by the
	// server once the stream has been probed; empty until then.
	VideoCodec VideoCodec `msgpack:"videoCodec,omitempty" json:"videoCodec,omitempty"`
	// AudioCodecs are the probed audio codecs of this source (camera to
	// client, deduplicated, in track order). Filled by the server once the
	// stream has been probed; empty until then.
	AudioCodecs []AudioCodec `msgpack:"audioCodecs,omitempty" json:"audioCodecs,omitempty"`
	// HasAudio is true when the probed source sends audio, also in a codec that
	// is not an AudioCodec. False with VideoCodec set means no audio, false
	// without it means not probed yet.
	HasAudio bool `msgpack:"hasAudio,omitempty" json:"hasAudio,omitempty"`
	// BackchannelAudioCodec is the probed talkback audio codec (client to
	// camera). Set only when the probed source has a backchannel: empty with
	// VideoCodec set means none.
	BackchannelAudioCodec AudioCodec `msgpack:"backchannelAudioCodec,omitempty" json:"backchannelAudioCodec,omitempty"`
	// ChildSourceId is the child source ID (for snapshot fallback).
	ChildSourceId string `msgpack:"childSourceId,omitempty" json:"childSourceId,omitempty"`
	// ChildCameraId is the camera whose stream shows in the picture-in-picture
	// overlay, instead of a source of this camera.
	ChildCameraId string `msgpack:"childCameraId,omitempty" json:"childCameraId,omitempty"`
	// ChildCameraRole is the role of the ChildCameraId stream shown in the overlay.
	ChildCameraRole StreamingRole `msgpack:"childCameraRole,omitempty" json:"childCameraRole,omitempty"`
}

// CameraInformation is camera hardware/firmware information.
type CameraInformation struct {
	// Manufacturer is the manufacturer name.
	Manufacturer string `msgpack:"manufacturer,omitempty" json:"manufacturer,omitempty"`
	// Model is the camera model name.
	Model string `msgpack:"model,omitempty" json:"model,omitempty"`
	// Hardware is the hardware version/revision.
	Hardware string `msgpack:"hardware,omitempty" json:"hardware,omitempty"`
	// SerialNumber is the device serial number.
	SerialNumber string `msgpack:"serialNumber,omitempty" json:"serialNumber,omitempty"`
	// FirmwareVersion is the current firmware version.
	FirmwareVersion string `msgpack:"firmwareVersion,omitempty" json:"firmwareVersion,omitempty"`
	// SupportUrl is the manufacturer support URL.
	SupportUrl string `msgpack:"supportUrl,omitempty" json:"supportUrl,omitempty"`
	// Power is the power source. A battery camera is set up so it can sleep:
	// no lasting connection, snapshots on request, live view on tap and event
	// recording.
	Power CameraPower `msgpack:"power,omitempty" json:"power,omitempty"`
}

// AssignedPlugin is plugin assignment info (id + display name).
type AssignedPlugin struct {
	// ID is the plugin ID.
	ID string `msgpack:"id" json:"id"`
	// Name is the plugin display name.
	Name string `msgpack:"name" json:"name"`
	// SensorID is the sensor the camera uses for this slot, owned by the plugin above. Empty while that plugin's sensor has not registered yet.
	SensorID string `msgpack:"sensorId,omitempty" json:"sensorId,omitempty"`
}

// PluginAssignments maps sensor types to their assigned plugin(s) for a camera.
// A single-provider slot (*AssignedPlugin, nil when unassigned) names the one sensor
// the camera uses for that type. A multi-provider slot ([]AssignedPlugin) holds one
// entry per sensor in use. The camera controller and the hub name plugins.
type PluginAssignments struct {
	// Single-provider sensors

	// Motion is the assigned motion detection plugin.
	Motion *AssignedPlugin `msgpack:"motion,omitempty" json:"motion,omitempty"`
	// Object is the assigned object detection plugin.
	Object *AssignedPlugin `msgpack:"object,omitempty" json:"object,omitempty"`
	// Audio is the assigned audio detection plugin.
	Audio *AssignedPlugin `msgpack:"audio,omitempty" json:"audio,omitempty"`
	// Face is the assigned face detection plugin.
	Face *AssignedPlugin `msgpack:"face,omitempty" json:"face,omitempty"`
	// FaceEmbedder is the assigned face embedding plugin.
	FaceEmbedder *AssignedPlugin `msgpack:"faceEmbedder,omitempty" json:"faceEmbedder,omitempty"`
	// PersonEmbedder is the assigned person embedding plugin.
	PersonEmbedder *AssignedPlugin `msgpack:"personEmbedder,omitempty" json:"personEmbedder,omitempty"`
	// Segmenter is the assigned segmentation plugin.
	Segmenter *AssignedPlugin `msgpack:"segmenter,omitempty" json:"segmenter,omitempty"`
	// LicensePlate is the assigned license plate detection plugin.
	LicensePlate *AssignedPlugin `msgpack:"licensePlate,omitempty" json:"licensePlate,omitempty"`
	// PTZ is the assigned PTZ control plugin.
	PTZ *AssignedPlugin `msgpack:"ptz,omitempty" json:"ptz,omitempty"`
	// Battery is the assigned battery info plugin.
	Battery *AssignedPlugin `msgpack:"battery,omitempty" json:"battery,omitempty"`
	// CameraController is the assigned camera controller plugin.
	CameraController *AssignedPlugin `msgpack:"cameraController,omitempty" json:"cameraController,omitempty"`
	// Clip is the assigned CLIP embedding plugin.
	Clip *AssignedPlugin `msgpack:"clip,omitempty" json:"clip,omitempty"`
	// ObjectAssist is the assigned object assist plugin for camera-side detections.
	ObjectAssist *AssignedPlugin `msgpack:"objectAssist,omitempty" json:"objectAssist,omitempty"`

	// Multi-provider sensors

	// Light are the assigned light control plugins.
	Light []AssignedPlugin `msgpack:"light,omitempty" json:"light,omitempty"`
	// Siren are the assigned siren control plugins.
	Siren []AssignedPlugin `msgpack:"siren,omitempty" json:"siren,omitempty"`
	// Chime are the assigned chime control plugins.
	Chime []AssignedPlugin `msgpack:"chime,omitempty" json:"chime,omitempty"`
	// Display are the assigned display control plugins.
	Display []AssignedPlugin `msgpack:"display,omitempty" json:"display,omitempty"`
	// Contact are the assigned contact sensor plugins.
	Contact []AssignedPlugin `msgpack:"contact,omitempty" json:"contact,omitempty"`
	// Doorbell are the assigned doorbell trigger plugins.
	Doorbell []AssignedPlugin `msgpack:"doorbell,omitempty" json:"doorbell,omitempty"`
	// Button are the assigned button trigger plugins.
	Button []AssignedPlugin `msgpack:"button,omitempty" json:"button,omitempty"`
	// Access are the assigned access trigger plugins.
	Access []AssignedPlugin `msgpack:"access,omitempty" json:"access,omitempty"`
	// Switch are the assigned switch control plugins.
	Switch []AssignedPlugin `msgpack:"switch,omitempty" json:"switch,omitempty"`
	// Outlet are the assigned outlet control plugins.
	Outlet []AssignedPlugin `msgpack:"outlet,omitempty" json:"outlet,omitempty"`
	// SecuritySystem are the assigned security system control plugins.
	SecuritySystem []AssignedPlugin `msgpack:"securitySystem,omitempty" json:"securitySystem,omitempty"`
	// Lock are the assigned lock control plugins.
	Lock []AssignedPlugin `msgpack:"lock,omitempty" json:"lock,omitempty"`
	// Garage are the assigned garage control plugins.
	Garage []AssignedPlugin `msgpack:"garage,omitempty" json:"garage,omitempty"`
	// Cover are the assigned cover control plugins.
	Cover []AssignedPlugin `msgpack:"cover,omitempty" json:"cover,omitempty"`
	// Thermostat are the assigned thermostat control plugins.
	Thermostat []AssignedPlugin `msgpack:"thermostat,omitempty" json:"thermostat,omitempty"`
	// Fan are the assigned fan control plugins.
	Fan []AssignedPlugin `msgpack:"fan,omitempty" json:"fan,omitempty"`
	// Valve are the assigned valve control plugins.
	Valve []AssignedPlugin `msgpack:"valve,omitempty" json:"valve,omitempty"`
	// Scene are the assigned scene control plugins.
	Scene []AssignedPlugin `msgpack:"scene,omitempty" json:"scene,omitempty"`
	// Humidifier are the assigned humidifier control plugins.
	Humidifier []AssignedPlugin `msgpack:"humidifier,omitempty" json:"humidifier,omitempty"`
	// AirPurifier are the assigned air purifier control plugins.
	AirPurifier []AssignedPlugin `msgpack:"airPurifier,omitempty" json:"airPurifier,omitempty"`
	// WaterHeater are the assigned water heater control plugins.
	WaterHeater []AssignedPlugin `msgpack:"waterHeater,omitempty" json:"waterHeater,omitempty"`
	// Vacuum are the assigned vacuum control plugins.
	Vacuum []AssignedPlugin `msgpack:"vacuum,omitempty" json:"vacuum,omitempty"`
	// LawnMower are the assigned lawn mower control plugins.
	LawnMower []AssignedPlugin `msgpack:"lawnMower,omitempty" json:"lawnMower,omitempty"`
	// MediaPlayer are the assigned media player control plugins.
	MediaPlayer []AssignedPlugin `msgpack:"mediaPlayer,omitempty" json:"mediaPlayer,omitempty"`
	// Occupancy are the assigned occupancy sensor plugins.
	Occupancy []AssignedPlugin `msgpack:"occupancy,omitempty" json:"occupancy,omitempty"`
	// Smoke are the assigned smoke sensor plugins.
	Smoke []AssignedPlugin `msgpack:"smoke,omitempty" json:"smoke,omitempty"`
	// Leak are the assigned leak sensor plugins.
	Leak []AssignedPlugin `msgpack:"leak,omitempty" json:"leak,omitempty"`
	// Gas are the assigned gas sensor plugins.
	Gas []AssignedPlugin `msgpack:"gas,omitempty" json:"gas,omitempty"`
	// CarbonMonoxide are the assigned carbon monoxide sensor plugins.
	CarbonMonoxide []AssignedPlugin `msgpack:"carbonMonoxide,omitempty" json:"carbonMonoxide,omitempty"`
	// Heat are the assigned heat sensor plugins.
	Heat []AssignedPlugin `msgpack:"heat,omitempty" json:"heat,omitempty"`
	// Cold are the assigned cold sensor plugins.
	Cold []AssignedPlugin `msgpack:"cold,omitempty" json:"cold,omitempty"`
	// Vibration are the assigned vibration sensor plugins.
	Vibration []AssignedPlugin `msgpack:"vibration,omitempty" json:"vibration,omitempty"`
	// Tamper are the assigned tamper sensor plugins.
	Tamper []AssignedPlugin `msgpack:"tamper,omitempty" json:"tamper,omitempty"`
	// Problem are the assigned problem sensor plugins.
	Problem []AssignedPlugin `msgpack:"problem,omitempty" json:"problem,omitempty"`
	// Power are the assigned power sensor plugins.
	Power []AssignedPlugin `msgpack:"power,omitempty" json:"power,omitempty"`
	// GlassBreak are the assigned glass break sensor plugins.
	GlassBreak []AssignedPlugin `msgpack:"glassBreak,omitempty" json:"glassBreak,omitempty"`
	// Temperature are the assigned temperature info plugins.
	Temperature []AssignedPlugin `msgpack:"temperature,omitempty" json:"temperature,omitempty"`
	// Humidity are the assigned humidity info plugins.
	Humidity []AssignedPlugin `msgpack:"humidity,omitempty" json:"humidity,omitempty"`
	// Illuminance are the assigned illuminance info plugins.
	Illuminance []AssignedPlugin `msgpack:"illuminance,omitempty" json:"illuminance,omitempty"`
	// CarbonDioxide are the assigned carbon dioxide info plugins.
	CarbonDioxide []AssignedPlugin `msgpack:"carbonDioxide,omitempty" json:"carbonDioxide,omitempty"`
	// AirQuality are the assigned air quality info plugins.
	AirQuality []AssignedPlugin `msgpack:"airQuality,omitempty" json:"airQuality,omitempty"`
	// Presence are the assigned presence sensor plugins.
	Presence []AssignedPlugin `msgpack:"presence,omitempty" json:"presence,omitempty"`
	// Classifier are the assigned image classifier plugins.
	Classifier []AssignedPlugin `msgpack:"classifier,omitempty" json:"classifier,omitempty"`
	// Hub are the assigned hub/bridge plugins.
	Hub []AssignedPlugin `msgpack:"hub,omitempty" json:"hub,omitempty"`
}

// BaseCamera is the stored camera data structure (database row) without
// resolved video sources. See Camera for the resolved form.
type BaseCamera struct {
	// ID is the unique camera ID.
	ID string `msgpack:"_id" json:"_id"`
	// Name is the camera display name.
	Name string `msgpack:"name" json:"name"`
	// Room is the room this camera belongs to.
	Room string `msgpack:"room" json:"room"`
	// NativeID is the native device ID from the source plugin.
	NativeID string `msgpack:"nativeId,omitempty" json:"nativeId,omitempty"`
	// PluginInfo identifies the source plugin.
	PluginInfo *CameraPluginInfo `msgpack:"pluginInfo,omitempty" json:"pluginInfo,omitempty"`
	// Type is the camera type (camera/doorbell).
	Type CameraType `msgpack:"type,omitempty" json:"type,omitempty"`
	// Disabled indicates whether the camera is disabled.
	Disabled bool `msgpack:"disabled,omitempty" json:"disabled,omitempty"`
	// Privacy is the privacy mode of the camera.
	Privacy CameraPrivacy `msgpack:"privacy,omitempty" json:"privacy"`
	// IsCloud indicates whether the camera streams from cloud.
	IsCloud bool `msgpack:"isCloud,omitempty" json:"isCloud,omitempty"`
	// Info is the camera hardware information.
	Info CameraInformation `msgpack:"info,omitempty" json:"info"`
	// Assignments are sensor-to-plugin assignments.
	Assignments PluginAssignments `msgpack:"assignments,omitempty" json:"assignments"`
	// SnapshotSettings are the snapshot settings.
	SnapshotSettings SnapshotSettings `msgpack:"snapshotSettings,omitempty" json:"snapshotSettings"`
	// Zones are the zone configurations, one list per purpose.
	Zones CameraZones `msgpack:"zones,omitempty" json:"zones"`
	// DetectionSettings are the detection settings.
	DetectionSettings CameraDetectionSettings `msgpack:"detectionSettings,omitempty" json:"detectionSettings"`
	// PtzAutotrack is the PTZ autotracking configuration.
	PtzAutotrack PtzAutotrackSettings `msgpack:"ptzAutotrack,omitempty" json:"ptzAutotrack"`
	// RecordingSettings is the recording configuration.
	RecordingSettings CameraRecordingSettings `msgpack:"recordingSettings,omitempty" json:"recordingSettings"`
	// NotificationSettings is the push notification configuration.
	NotificationSettings CameraNotificationSettings `msgpack:"notificationSettings,omitempty" json:"notificationSettings"`
	// ExportSettings decide how other apps reach the camera.
	ExportSettings CameraExportSettings `msgpack:"exportSettings,omitempty" json:"exportSettings"`
	// FrameWorkerSettings is the frame worker configuration.
	FrameWorkerSettings CameraFrameWorkerSettings `msgpack:"frameWorkerSettings,omitempty" json:"frameWorkerSettings"`
	// InterfaceSettings is the UI display settings.
	InterfaceSettings CameraUiSettings `msgpack:"interfaceSettings,omitempty" json:"interfaceSettings"`
	// Plugins are the installed plugins for this camera.
	Plugins []AssignedPlugin `msgpack:"plugins,omitempty" json:"plugins,omitempty"`
}

// Camera is BaseCamera with its video sources resolved into streaming URLs.
type Camera struct {
	BaseCamera
	// Sources are the video input sources.
	Sources []CameraInput `msgpack:"sources,omitempty" json:"sources,omitempty"`
	// InactiveSources are the sources the camera is used without.
	InactiveSources []CameraInactiveSource `msgpack:"inactiveSources,omitempty" json:"inactiveSources,omitempty"`
}

// CameraPluginInfo identifies the plugin that provides a camera (id + display name).
type CameraPluginInfo struct {
	// ID is the plugin ID.
	ID string `msgpack:"id" json:"id"`
	// Name is the plugin display name.
	Name string `msgpack:"name" json:"name"`
}

// CameraUiSettings is UI display settings for a camera.
type CameraUiSettings struct {
	// StreamingMode is the preferred streaming method.
	StreamingMode VideoStreamingMode `msgpack:"streamingMode" json:"streamingMode"`
	// StreamingSource is the live view quality. Auto lowers it while the
	// connection is too slow.
	StreamingSource StreamingSource `msgpack:"streamingSource" json:"streamingSource"`
	// PlaybackSource is the recorded playback quality. Auto picks the best
	// tier with footage and may switch at coverage edges.
	PlaybackSource PlaybackSource `msgpack:"playbackSource" json:"playbackSource"`
	// ActivityMode is when the live stream runs: continuously, only during
	// activity, or on demand.
	ActivityMode CameraActivityMode `msgpack:"activityMode" json:"activityMode"`
	// AspectRatio is the display aspect ratio.
	AspectRatio CameraAspectRatio `msgpack:"aspectRatio" json:"aspectRatio"`
	// PlayerFormat is the shape of the large player in the UI. Empty means
	// CameraPlayerFormatPicture.
	PlayerFormat CameraPlayerFormat `msgpack:"playerFormat,omitempty" json:"playerFormat,omitempty"`
}

// CameraInactiveSource is a source a camera is used without, because the user
// switched it off or the camera does not offer it.
type CameraInactiveSource struct {
	// ID is the unique source ID.
	ID string `msgpack:"_id" json:"_id"`
	// Name is the source display name.
	Name string `msgpack:"name" json:"name"`
	// Role is the resolution role of this source.
	Role CameraRole `msgpack:"role" json:"role"`
	// Disabled is true when the user switched the source off.
	Disabled bool `msgpack:"disabled" json:"disabled"`
	// Unavailable is true when the plugin that serves the camera reported the
	// source as not offered.
	Unavailable bool `msgpack:"unavailable" json:"unavailable"`
}

// CameraConfigInputSettings is a camera input/source definition supplied when
// creating or adopting a camera (e.g. from DiscoveryProvider.OnAdoptCamera).
// Unlike CameraInput, the URLs are raw source URLs the host resolves into
// streaming URLs.
type CameraConfigInputSettings struct {
	// Name is the source display name.
	Name string `msgpack:"name" json:"name"`
	// Role is the resolution role of this source.
	Role CameraRole `msgpack:"role" json:"role"`
	// UseForSnapshot indicates whether this source is used for snapshots.
	UseForSnapshot bool `msgpack:"useForSnapshot" json:"useForSnapshot"`
	// HotMode keeps the connection always active.
	HotMode bool `msgpack:"hotMode" json:"hotMode"`
	// Preload keeps a keyframe cache for this source so the view opens faster.
	// Use HotMode to keep the stream connected.
	Preload bool `msgpack:"preload" json:"preload"`
	// Muted strips the audio track from this source.
	Muted bool `msgpack:"muted,omitempty" json:"muted,omitempty"`
	// BackchannelDisabled drops the talk channel of this source, so clients get no microphone.
	BackchannelDisabled bool `msgpack:"backchannelDisabled,omitempty" json:"backchannelDisabled,omitempty"`
	// Timeout is the seconds without media before the stream reconnects. Zero
	// means the host default: 5 for cameras, 60 for plugin-served sources.
	Timeout int `msgpack:"timeout,omitempty" json:"timeout,omitempty"`
	// HandshakeTimeout is the seconds allowed per RTSP request while
	// connecting. Raise it for cameras that wake slowly. Zero means 5.
	HandshakeTimeout int `msgpack:"handshakeTimeout,omitempty" json:"handshakeTimeout,omitempty"`
	// ChildSourceId is the child source ID (for snapshot fallback).
	ChildSourceId string `msgpack:"childSourceId,omitempty" json:"childSourceId,omitempty"`
	// ChildCameraId is the camera whose stream shows in the picture-in-picture
	// overlay, instead of a source of this camera.
	ChildCameraId string `msgpack:"childCameraId,omitempty" json:"childCameraId,omitempty"`
	// ChildCameraRole is the role of the ChildCameraId stream shown in the overlay.
	ChildCameraRole StreamingRole `msgpack:"childCameraRole,omitempty" json:"childCameraRole,omitempty"`
	// Unavailable is true while the camera does not offer this stream, see
	// CameraDevice.SetSourceAvailable. Only for sources the plugin serves itself.
	Unavailable bool `msgpack:"unavailable,omitempty" json:"unavailable,omitempty"`
	// Urls are the raw source URLs (resolved into streaming URLs by the host).
	Urls []string `msgpack:"urls,omitempty" json:"urls,omitempty"`
}

// BaseCameraConfig holds the camera configuration fields shared between
// creation and update operations.
type BaseCameraConfig struct {
	// Name is the camera display name.
	Name string `msgpack:"name" json:"name"`
	// NativeID is the native device ID from the source plugin.
	NativeID string `msgpack:"nativeId,omitempty" json:"nativeId,omitempty"`
	// IsCloud indicates whether the camera streams from cloud.
	IsCloud bool `msgpack:"isCloud,omitempty" json:"isCloud,omitempty"`
	// Disabled disables this camera.
	Disabled bool `msgpack:"disabled,omitempty" json:"disabled,omitempty"`
	// Info is the camera hardware information.
	Info *CameraInformation `msgpack:"info,omitempty" json:"info,omitempty"`
	// Type is the device type, CameraTypeDoorbell for doorbell cameras.
	Type CameraType `msgpack:"type,omitempty" json:"type,omitempty"`
}

// CameraConfig is the full camera configuration with sources, supplied when
// creating or adopting a camera.
type CameraConfig struct {
	BaseCameraConfig
	// Sources are the video input sources.
	Sources []CameraConfigInputSettings `msgpack:"sources" json:"sources"`
}
