/**
 * Camera device type.
 * - `camera`: Standard surveillance camera
 * - `doorbell`: Doorbell camera
 */
export type CameraType = 'camera' | 'doorbell';

/**
 * Camera power source.
 * - `mains`: Wired or PoE, may stay connected
 * - `battery`: Battery powered, sleeps between events
 */
export type CameraPower = 'mains' | 'battery';

/**
 * Detection zone intersection type.
 * - `intersect`: Trigger when object overlaps the zone at all
 * - `contain`: Trigger only when object is fully inside the zone
 */
export type ZoneType = 'intersect' | 'contain';

/**
 * Detection zone filter mode.
 * - `include`: Only consider detections inside this zone
 * - `exclude`: Only consider detections outside this zone
 */

/**
 * Camera stream resolution role.
 * Used to identify different quality streams from the same camera.
 */
export type CameraRole = 'high-resolution' | 'mid-resolution' | 'low-resolution' | 'snapshot';

/** Streaming roles (excludes snapshot). */
export type StreamingRole = Exclude<CameraRole, 'snapshot'>;

/** Live view quality selection: a fixed source, or automatic choice by what the connection carries. */
export type StreamingSource = 'auto' | StreamingRole;

/** Recorded playback quality selection: a fixed tier, or automatic tier choice from the recorded coverage. */
export type PlaybackSource = 'auto' | 'high' | 'mid' | 'low';

/** When the live stream runs: continuously, only during activity, or on demand. */
export type CameraActivityMode = 'always-on' | 'activity' | 'standby';

/** Zone polygon coordinate as [x, y] tuple (0-100 percentage). */
export type Point = [number, number];

/** Supported audio codecs (RTP/SDP format names). */
export type AudioCodec = 'PCMU' | 'PCMA' | 'MPEG4-GENERIC' | 'opus' | 'G722' | 'G726' | 'MPA' | 'PCM' | 'FLAC' | 'ELD' | 'PCML' | 'L16';

/** FFmpeg audio codec names for transcoding. */
export type AudioFFmpegCodec = 'pcm_mulaw' | 'pcm_alaw' | 'aac' | 'libopus' | 'g722' | 'g726' | 'mp3' | 'pcm_s16be' | 'pcm_s16le' | 'flac';

/** Supported video codecs (RTP/SDP format names). */
export type VideoCodec = 'H264' | 'H265' | 'VP8' | 'VP9' | 'AV1' | 'JPEG' | 'RAW';

/** FFmpeg video codec names for transcoding. */
export type VideoFFmpegCodec = 'h264' | 'hevc' | 'vp8' | 'vp9' | 'av1' | 'mjpeg' | 'rawvideo';

/** Audio codecs supported for RTSP streaming. */
export type RTSPAudioCodec = 'aac' | 'opus' | 'pcma';

/** Audio codecs supported for stream probing. */
export type ProbeAudioCodec = 'aac' | 'opus' | 'pcma';

/**
 * Motion detection resolution setting.
 * Higher resolution = more accurate but slower.
 */
export type MotionResolution = 'low' | 'medium' | 'high';

/**
 * Video streaming mode for UI playback.
 * - `auto`: Automatically select best method
 * - `webrtc`: WebRTC with UDP (lowest latency)
 * - `webrtc/tcp`: WebRTC with TCP fallback
 * - `mse`: Media Source Extensions (browser native)
 */
export type VideoStreamingMode = 'auto' | 'webrtc' | 'mse' | 'webrtc/tcp';

/** Built-in aspect ratio presets offered as quick picks in the UI. */
export type CameraAspectRatioPreset = '16:9' | '9:16' | '8:3' | '4:3' | '1:1';

/**
 * Camera aspect ratio for UI display. One of the presets, or any custom
 * `width:height` ratio (validated as `W:H` on the server).
 */
export type CameraAspectRatio = CameraAspectRatioPreset | `${number}:${number}`;

/**
 * Shape of the large player in the UI. `picture` follows the aspect ratio of the
 * camera, a ratio fits the picture into that shape with black bars.
 */
export type CameraPlayerFormat = 'picture' | '16:9' | '4:3';

/**
 * Line crossing direction filter.
 * - `both`: Trigger on crossings in either direction
 * - `a-to-b`: Trigger only when crossing from A side to B side
 * - `b-to-a`: Trigger only when crossing from B side to A side
 */
export type LineDirection = 'both' | 'a-to-b' | 'b-to-a';

/** Detection event message type (lifecycle phase). */
export type DetectionEventType = 'start' | 'end' | 'update' | 'segment-start' | 'segment-update' | 'segment-end';

/** Event lifecycle state. */
export type DetectionEventState = 'active' | 'ended';

/** Event trigger type. */
export type EventTriggerType =
  | 'motion'
  | 'audio'
  | 'contact'
  | 'doorbell'
  | 'switch'
  | 'light'
  | 'siren'
  | 'security_system'
  | 'line-crossing'
  | 'occupancy'
  | 'smoke'
  | 'leak'
  | 'gas'
  | 'carbonMonoxide'
  | 'heat'
  | 'cold'
  | 'vibration'
  | 'tamper'
  | 'problem'
  | 'power'
  | 'lock'
  | 'garage'
  | 'glassBreak'
  | 'access'
  | 'presence'
  | 'cover'
  | 'valve'
  | 'fan'
  | 'humidifier'
  | 'airPurifier'
  | 'thermostat'
  | 'waterHeater'
  | 'vacuum'
  | 'lawnMower'
  | 'mediaPlayer'
  | 'scene'
  | 'chime'
  | 'button'
  | 'battery'
  | 'airQuality';

/** Stream direction (from SDP). */
export type StreamDirection = 'sendonly' | 'recvonly' | 'sendrecv' | 'inactive';
