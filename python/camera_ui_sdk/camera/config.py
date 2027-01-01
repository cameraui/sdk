from __future__ import annotations

from typing import Any, Literal, NotRequired, TypedDict

from .detection import (
    CameraDetectionSettings,
    CameraZones,
    PtzAutotrackSettings,
)
from .enums import (
    AudioCodec,
    CameraActivityMode,
    CameraAspectRatio,
    CameraPlayerFormat,
    CameraPower,
    CameraRole,
    CameraType,
    PlaybackSource,
    StreamingRole,
    StreamingSource,
    VideoCodec,
    VideoStreamingMode,
)
from .export import CameraExportSettings
from .frames import CameraFrameWorkerSettings, SnapshotSettings
from .notification import CameraNotificationSettings
from .privacy import CameraPrivacy
from .recording import CameraRecordingSettings
from .streaming import StreamUrls


class CameraInformation(TypedDict, total=False):
    """Camera hardware/firmware information."""

    model: str
    """Camera model name."""
    manufacturer: str
    """Manufacturer name."""
    hardware: str
    """Hardware version/revision."""
    serialNumber: str
    """Device serial number."""
    firmwareVersion: str
    """Current firmware version."""
    supportUrl: str
    """Manufacturer support URL."""
    power: CameraPower
    """Power source. A battery camera is set up so it can sleep: no lasting connection, snapshots on request, live view on tap and event recording."""


class CameraInput(TypedDict):
    """Camera video input/source with resolved URLs."""

    _id: str
    """Unique source ID."""
    name: str
    """Source display name."""
    role: CameraRole
    """Resolution role."""
    useForSnapshot: bool
    """Use this source for snapshots."""
    hotMode: bool
    """Keep connection always active."""
    preload: bool
    """Keep a keyframe cache for this source, so the view opens faster. Use hotMode to keep the stream connected."""
    muted: NotRequired[bool]
    """Strip the audio track from this source (defaults to False)."""
    backchannelDisabled: NotRequired[bool]
    """Drop the talk channel of this source, so clients get no microphone (defaults to False)."""
    timeout: NotRequired[int]
    """Seconds without media before the stream reconnects. Unset means the host default: 5 for cameras, 60 for plugin-served sources."""
    handshakeTimeout: NotRequired[int]
    """Seconds allowed per RTSP request while connecting. Raise it for cameras that wake slowly. Unset means 5."""
    urls: StreamUrls
    """Generated streaming URLs."""
    videoCodec: NotRequired[VideoCodec]
    """Probed video codec of this source. Filled by the server once the stream has been probed; absent until then."""
    audioCodecs: NotRequired[list[AudioCodec]]
    """Probed audio codecs of this source (camera to client, deduplicated, in track order). Filled by the server once the stream has been probed; absent until then."""
    hasAudio: NotRequired[bool]
    """True when the probed source sends audio, also in a codec that is not an ``AudioCodec``. Absent with ``videoCodec`` set means no audio, without it not probed yet."""
    backchannelAudioCodec: NotRequired[AudioCodec]
    """Probed talkback audio codec (client to camera). Present only when the probed source has a backchannel: absent with ``videoCodec`` set means none."""
    childSourceId: NotRequired[str]
    """Child source ID (for snapshot fallback)."""
    childCameraId: NotRequired[str]
    """Camera whose stream shows in the picture-in-picture overlay, instead of a source of this camera."""
    childCameraRole: NotRequired[StreamingRole]
    """Role of the ``childCameraId`` stream shown in the overlay."""


class CameraInactiveSource(TypedDict):
    """Source a camera is used without, because the user switched it off or the camera does not offer it."""

    _id: str
    """Unique source ID."""
    name: str
    """Source display name."""
    role: CameraRole
    """Resolution role."""
    disabled: bool
    """Switched off by the user."""
    unavailable: bool
    """Reported as not offered by the plugin that serves the camera."""


class CameraConfigInputSettings(TypedDict):
    """Camera input settings for config."""

    name: str
    """Source display name."""
    role: CameraRole
    """Resolution role."""
    useForSnapshot: bool
    """Use this source for snapshots."""
    hotMode: bool
    """Keep connection always active."""
    preload: bool
    """Keep a keyframe cache for this source, so the view opens faster. Use hotMode to keep the stream connected."""
    muted: NotRequired[bool]
    """Strip the audio track from this source (defaults to False)."""
    backchannelDisabled: NotRequired[bool]
    """Drop the talk channel of this source, so clients get no microphone (defaults to False)."""
    timeout: NotRequired[int]
    """Seconds without media before the stream reconnects. Unset means the host default: 5 for cameras, 60 for plugin-served sources."""
    handshakeTimeout: NotRequired[int]
    """Seconds allowed per RTSP request while connecting. Raise it for cameras that wake slowly. Unset means 5."""
    unavailable: NotRequired[bool]
    """The camera does not offer this stream at the moment, see ``CameraDevice.setSourceAvailable``. Only for sources the plugin serves itself."""
    childSourceId: NotRequired[str]
    """Child source ID (for snapshot fallback)."""
    childCameraId: NotRequired[str]
    """Camera whose stream shows in the picture-in-picture overlay, instead of a source of this camera."""
    childCameraRole: NotRequired[StreamingRole]
    """Role of the ``childCameraId`` stream shown in the overlay."""
    urls: NotRequired[list[str]]
    """Raw source URLs, the server resolves them into streaming URLs. ``cui://talk`` adds the talkback endpoint of ``TalkbackInterface``."""


class BaseCameraConfig(TypedDict):
    """Base camera configuration (shared fields)."""

    name: str
    """Camera display name."""
    nativeId: NotRequired[str]
    """Native device ID from plugin."""
    isCloud: NotRequired[bool]
    """Whether camera streams from cloud."""
    disabled: NotRequired[bool]
    """Disable this camera."""
    info: NotRequired[CameraInformation]
    """Camera hardware information."""
    type: NotRequired[CameraType]
    """Device type, `doorbell` for doorbell cameras."""


class CameraConfig(BaseCameraConfig):
    """Full camera configuration with sources."""

    sources: list[CameraConfigInputSettings]
    """Video input sources."""


class CameraUiSettings(TypedDict):
    """UI display settings for a camera."""

    streamingMode: VideoStreamingMode
    """Preferred streaming method."""
    streamingSource: StreamingSource
    """Live view quality. Auto lowers it while the connection is too slow."""
    playbackSource: PlaybackSource
    """Recorded playback quality. Auto picks the best tier with footage and may switch at coverage edges."""
    activityMode: CameraActivityMode
    """When the live stream runs: continuously, only during activity, or on demand."""
    aspectRatio: CameraAspectRatio
    """Display aspect ratio."""
    playerFormat: NotRequired[CameraPlayerFormat]
    """Shape of the large player in the UI. Unset means ``picture``."""


class AssignedPlugin(TypedDict):
    """Plugin assignment info."""

    id: str
    """Plugin ID."""
    name: str
    """Plugin display name."""
    sensorId: NotRequired[str]
    """Sensor the camera uses for this slot, owned by the plugin above. Unset while that plugin's sensor has not registered yet."""


class PluginAssignments(TypedDict, total=False):
    """
    Plugin assignments for a camera, keyed by sensor type.

    A single-provider slot names the one sensor the camera uses for that type,
    a multi-provider slot holds one entry per sensor in use, and the camera
    controller and the hub name plugins.
    """

    motion: AssignedPlugin
    """Motion detection plugin."""
    object: AssignedPlugin
    """Object detection plugin."""
    audio: AssignedPlugin
    """Audio detection plugin."""
    face: AssignedPlugin
    """Face detection plugin."""
    faceEmbedder: AssignedPlugin
    """Face embedding plugin."""
    personEmbedder: AssignedPlugin
    """Person embedding plugin."""
    segmenter: AssignedPlugin
    """Segmentation plugin."""
    licensePlate: AssignedPlugin
    """License plate detection plugin."""
    ptz: AssignedPlugin
    """PTZ control plugin."""
    battery: AssignedPlugin
    """Battery info plugin."""
    clip: AssignedPlugin
    """CLIP embedding plugin."""
    objectAssist: AssignedPlugin
    """Object assist plugin for camera-side detections."""
    cameraController: AssignedPlugin
    """Camera controller plugin."""
    light: list[AssignedPlugin]
    """Light control plugins."""
    siren: list[AssignedPlugin]
    """Siren control plugins."""
    chime: list[AssignedPlugin]
    """Chime control plugins."""
    display: list[AssignedPlugin]
    """Display control plugins."""
    switch: list[AssignedPlugin]
    """Switch control plugins."""
    outlet: list[AssignedPlugin]
    """Outlet control plugins."""
    securitySystem: list[AssignedPlugin]
    """Security system control plugins."""
    lock: list[AssignedPlugin]
    """Lock control plugins."""
    garage: list[AssignedPlugin]
    """Garage control plugins."""
    cover: list[AssignedPlugin]
    """Cover control plugins."""
    thermostat: list[AssignedPlugin]
    """Thermostat control plugins."""
    fan: list[AssignedPlugin]
    """Fan control plugins."""
    valve: list[AssignedPlugin]
    """Valve control plugins."""
    scene: list[AssignedPlugin]
    """Scene control plugins."""
    humidifier: list[AssignedPlugin]
    """Humidifier control plugins."""
    airPurifier: list[AssignedPlugin]
    """Air purifier control plugins."""
    waterHeater: list[AssignedPlugin]
    """Water heater control plugins."""
    vacuum: list[AssignedPlugin]
    """Vacuum control plugins."""
    lawnMower: list[AssignedPlugin]
    """Lawn mower control plugins."""
    mediaPlayer: list[AssignedPlugin]
    """Media player control plugins."""
    contact: list[AssignedPlugin]
    """Contact sensor plugins."""
    occupancy: list[AssignedPlugin]
    """Occupancy sensor plugins."""
    smoke: list[AssignedPlugin]
    """Smoke sensor plugins."""
    leak: list[AssignedPlugin]
    """Leak sensor plugins."""
    gas: list[AssignedPlugin]
    """Gas sensor plugins."""
    carbonMonoxide: list[AssignedPlugin]
    """Carbon monoxide sensor plugins."""
    heat: list[AssignedPlugin]
    """Heat sensor plugins."""
    cold: list[AssignedPlugin]
    """Cold sensor plugins."""
    vibration: list[AssignedPlugin]
    """Vibration sensor plugins."""
    tamper: list[AssignedPlugin]
    """Tamper sensor plugins."""
    problem: list[AssignedPlugin]
    """Problem sensor plugins."""
    power: list[AssignedPlugin]
    """Power sensor plugins."""
    glassBreak: list[AssignedPlugin]
    """Glass break sensor plugins."""
    doorbell: list[AssignedPlugin]
    """Doorbell trigger plugins."""
    button: list[AssignedPlugin]
    """Button trigger plugins."""
    access: list[AssignedPlugin]
    """Access trigger plugins."""
    temperature: list[AssignedPlugin]
    """Temperature info plugins."""
    humidity: list[AssignedPlugin]
    """Humidity info plugins."""
    illuminance: list[AssignedPlugin]
    """Illuminance info plugins."""
    carbonDioxide: list[AssignedPlugin]
    """Carbon dioxide info plugins."""
    airQuality: list[AssignedPlugin]
    """Air quality info plugins."""
    presence: list[AssignedPlugin]
    """Presence sensor plugins."""
    classifier: list[AssignedPlugin]
    """Image classifier plugins."""
    hub: list[AssignedPlugin]
    """Hub/bridge plugins."""


class CameraPluginInfo(TypedDict):
    """Camera source plugin information."""

    id: str
    """Plugin ID."""
    name: str
    """Plugin display name."""


class BaseCamera(TypedDict):
    """Base camera data structure (stored in database)."""

    _id: str
    """Unique camera ID."""
    nativeId: str | None
    """Native device ID from plugin."""
    pluginInfo: CameraPluginInfo | None
    """Source plugin information."""
    name: str
    """Camera display name."""
    room: str
    """Room this camera belongs to."""
    disabled: bool
    """Whether camera is disabled."""
    privacy: CameraPrivacy
    """Privacy mode of the camera."""
    isCloud: bool
    """Whether camera streams from cloud."""
    info: CameraInformation
    """Camera hardware information."""
    type: CameraType
    """Camera type (camera/doorbell)."""
    snapshotSettings: SnapshotSettings
    """Snapshot settings."""
    zones: NotRequired[CameraZones]
    """Zone configurations, one list per purpose."""
    detectionSettings: CameraDetectionSettings
    """Detection settings."""
    ptzAutotrack: PtzAutotrackSettings
    """PTZ autotracking settings."""
    recordingSettings: CameraRecordingSettings
    """Recording settings."""
    notificationSettings: CameraNotificationSettings
    """Push notification settings."""
    exportSettings: CameraExportSettings
    """How other apps reach the camera."""
    frameWorkerSettings: CameraFrameWorkerSettings
    """Frame worker settings."""
    interfaceSettings: CameraUiSettings
    """UI display settings."""
    plugins: list[AssignedPlugin]
    """Installed plugins."""
    assignments: PluginAssignments
    """Sensor-to-plugin assignments."""


class Camera(BaseCamera):
    """Camera with resolved video sources."""

    sources: list[CameraInput]
    """Video input sources."""
    inactiveSources: NotRequired[list[CameraInactiveSource]]
    """Sources the camera is used without."""


CameraPublicProperties = Literal[
    "_id",
    "nativeId",
    "pluginInfo",
    "name",
    "room",
    "disabled",
    "privacy",
    "isCloud",
    "info",
    "type",
    "snapshotSettings",
    "zones",
    "detectionSettings",
    "ptzAutotrack",
    "frameWorkerSettings",
    "interfaceSettings",
    "recordingSettings",
    "notificationSettings",
    "exportSettings",
    "plugins",
    "assignments",
    "sources",
    "inactiveSources",
]
"""Camera public property names for observation."""


class CameraPropertyObservableObject(TypedDict):
    """Camera property change event."""

    property: str
    """Property name that changed."""
    old_state: Any
    """Previous value."""
    new_state: Any
    """New value."""
