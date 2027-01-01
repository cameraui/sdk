import type { CameraInputSettings } from '../internal/camera-config-internal.js';
import type { SENSOR_META } from '../sensor/registry.js';
import type { CameraDetectionSettings, CameraZones, PtzAutotrackSettings } from './detection.js';
import type {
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
} from './enums.js';
import type { CameraExportSettings } from './export.js';
import type { CameraFrameWorkerSettings, SnapshotSettings } from './frames.js';
import type { CameraNotificationSettings } from './notification.js';
import type { CameraPrivacy } from './privacy.js';
import type { CameraRecordingSettings } from './recording.js';
import type { StreamUrls } from './streaming.js';

/** Camera video input/source with resolved URLs. */
export interface CameraInput {
  /** Unique source ID. */
  readonly _id: string;
  /** Source display name. */
  name: string;
  /** Resolution role. */
  role: CameraRole;
  /** Use this source for snapshots. */
  useForSnapshot: boolean;
  /** Keep connection always active. */
  hotMode: boolean;
  /** Keep a keyframe cache for this source, so the view opens faster. Use `hotMode` to keep the stream connected. */
  preload: boolean;
  /** Strip the audio track from this source (defaults to false). */
  muted?: boolean;
  /** Drop the talk channel of this source, so clients get no microphone (defaults to false). */
  backchannelDisabled?: boolean;
  /** Seconds without media before the stream reconnects. Unset means the host default: 5 for cameras, 60 for plugin-served sources. */
  timeout?: number;
  /** Seconds allowed per RTSP request while connecting. Raise it for cameras that wake slowly. Unset means 5. */
  handshakeTimeout?: number;
  /** Generated streaming URLs. */
  urls: StreamUrls;
  /** Probed video codec of this source. Filled by the server once the stream has been probed; absent until then. */
  videoCodec?: VideoCodec;
  /** Probed audio codecs of this source (camera to client, deduplicated, in track order). Filled by the server once the stream has been probed; absent until then. */
  audioCodecs?: AudioCodec[];
  /** True when the probed source sends audio, also in a codec that is not an `AudioCodec`. Absent with `videoCodec` set means no audio, without it not probed yet. */
  hasAudio?: boolean;
  /** Probed talkback audio codec (client to camera). Present only when the probed source has a backchannel: absent with `videoCodec` set means none. */
  backchannelAudioCodec?: AudioCodec;
  /** Child source ID (for snapshot fallback). */
  childSourceId?: string;
  /** Camera whose stream shows in the picture-in-picture overlay, instead of a source of this camera. */
  childCameraId?: string;
  /** Role of the `childCameraId` stream shown in the overlay. */
  childCameraRole?: StreamingRole;
}

/** Source a camera is used without, because the user switched it off or the camera does not offer it. */
export interface CameraInactiveSource {
  /** Unique source ID. */
  readonly _id: string;
  /** Source display name. */
  name: string;
  /** Resolution role. */
  role: CameraRole;
  /** Switched off by the user. */
  disabled: boolean;
  /** Reported as not offered by the plugin that serves the camera. */
  unavailable: boolean;
}

/** Camera input settings for config. */
export interface CameraConfigInputSettings extends Omit<CameraInputSettings, '_id' | 'urls' | 'disabled' | 'pipDisabled'> {
  /** Raw source URLs, the server resolves them into streaming URLs. */
  urls?: string[];
}

/** Base camera configuration (shared fields). */
export interface BaseCameraConfig {
  /** Camera display name. */
  name: string;
  /** Native device ID from plugin. */
  nativeId?: string;
  /** Whether camera streams from cloud. */
  isCloud?: boolean;
  /** Disable this camera. */
  disabled?: boolean;
  /** Camera hardware information. */
  info?: Partial<CameraInformation>;
  /** Device type, `doorbell` for doorbell cameras. */
  type?: CameraType;
}

/** Camera hardware/firmware information. */
export interface CameraInformation {
  /** Camera model name. */
  model?: string;
  /** Manufacturer name. */
  manufacturer?: string;
  /** Hardware version/revision. */
  hardware?: string;
  /** Device serial number. */
  serialNumber?: string;
  /** Current firmware version. */
  firmwareVersion?: string;
  /** Manufacturer support URL. */
  supportUrl?: string;
  /** Power source. A battery camera is set up so it can sleep: no lasting connection, snapshots on request, live view on tap and event recording. */
  power?: CameraPower;
}

/** Full camera configuration with sources. */
export type CameraConfig = BaseCameraConfig & {
  /** Video input sources. */
  sources: CameraConfigInputSettings[];
};

/** UI display settings for a camera. */
export interface CameraUiSettings {
  /** Preferred streaming method. */
  streamingMode: VideoStreamingMode;
  /** Live view quality. Auto lowers it while the connection is too slow. */
  streamingSource: StreamingSource;
  /** Recorded playback quality. Auto picks the best tier with footage and may switch at coverage edges. */
  playbackSource: PlaybackSource;
  /** When the live stream runs: continuously, only during activity, or on demand. */
  activityMode: CameraActivityMode;
  /** Display aspect ratio. */
  aspectRatio: CameraAspectRatio;
  /** Shape of the large player in the UI. Unset means `picture`. */
  playerFormat?: CameraPlayerFormat;
}

/** Plugin assignment info. */
export interface AssignedPlugin {
  /** Plugin ID. */
  id: string;
  /** Plugin display name. */
  name: string;
  /** Sensor the camera uses for this slot, owned by the plugin above. Unset while that plugin's sensor has not registered yet. */
  sensorId?: string;
}

/** @internal */
type SingleProviderAssignmentKey = Extract<(typeof SENSOR_META)[number], { multiProvider: false }>['assignmentKey'];
/** @internal */
type MultiProviderAssignmentKey = Extract<(typeof SENSOR_META)[number], { multiProvider: true }>['assignmentKey'];

/**
 * Plugin assignments for a camera, keyed by the assignment keys the SDK sensor
 * registry declares. A single-provider slot names the one sensor the camera uses
 * for that type, a multi-provider slot holds one entry per sensor in use, and the
 * camera controller and the hub name plugins. Derived from the registry so a new
 * sensor type gains its assignment slot automatically.
 */
export type PluginAssignments = Partial<Record<SingleProviderAssignmentKey, AssignedPlugin>> &
  Partial<Record<MultiProviderAssignmentKey, AssignedPlugin[]>> & {
    /** Camera controller plugin. */
    cameraController?: AssignedPlugin;
    /** Hub/bridge plugins. */
    hub?: AssignedPlugin[];
  };

/** Camera source plugin information. */
export interface CameraPluginInfo {
  /** Plugin ID. */
  id: string;
  /** Plugin display name. */
  name: string;
}

/** Base camera data structure (stored in database). */
export interface BaseCamera {
  /** Unique camera ID. */
  readonly _id: string;
  /** Native device ID from plugin. */
  nativeId?: string;
  /** Source plugin information. */
  pluginInfo?: CameraPluginInfo;
  /** Camera display name. */
  name: string;
  /** Room this camera belongs to. */
  room: string;
  /** Whether camera is disabled. */
  disabled: boolean;
  /** Privacy mode of the camera. */
  privacy: CameraPrivacy;
  /** Whether camera streams from cloud. */
  isCloud: boolean;
  /** Camera hardware information. */
  info: CameraInformation;
  /** Camera type (camera/doorbell). */
  type: CameraType;
  /** Snapshot settings. */
  snapshotSettings: SnapshotSettings;
  /** Zone configurations, one list per purpose. */
  zones: CameraZones;
  /** Detection settings. */
  detectionSettings: CameraDetectionSettings;
  /** PTZ autotracking settings. */
  ptzAutotrack: PtzAutotrackSettings;
  /** Recording settings. */
  recordingSettings: CameraRecordingSettings;
  /** Push notification settings. */
  notificationSettings: CameraNotificationSettings;
  /** How other apps reach the camera. */
  exportSettings: CameraExportSettings;
  /** Frame worker settings. */
  frameWorkerSettings: CameraFrameWorkerSettings;
  /** UI display settings. */
  interfaceSettings: CameraUiSettings;
  /** Installed plugins. */
  plugins: AssignedPlugin[];
  /** Sensor-to-plugin assignments. */
  assignments: PluginAssignments;
}

/** Camera with resolved video sources. */
export interface Camera extends BaseCamera {
  /** Video input sources. */
  sources: CameraInput[];
  /** Sources the camera is used without. */
  inactiveSources?: CameraInactiveSource[];
}
