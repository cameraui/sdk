from __future__ import annotations

from typing import Literal

CameraType = Literal["camera", "doorbell"]
"""
Camera device type.
- `camera`: Standard surveillance camera
- `doorbell`: Doorbell camera
"""

CameraPower = Literal["mains", "battery"]
"""
Camera power source.
- `mains`: Wired or PoE, may stay connected
- `battery`: Battery powered, sleeps between events
"""

ZoneType = Literal["intersect", "contain"]
"""
Detection zone intersection type.
- `intersect`: Trigger when object overlaps the zone at all
- `contain`: Trigger only when object is fully inside the zone
"""

CameraRole = Literal["high-resolution", "mid-resolution", "low-resolution", "snapshot"]
"""
Camera stream resolution role.
Used to identify different quality streams from the same camera.
"""

StreamingRole = Literal["high-resolution", "mid-resolution", "low-resolution"]
"""Streaming roles (excludes snapshot)."""

StreamingSource = Literal["auto", "high-resolution", "mid-resolution", "low-resolution"]
"""Live view quality selection: a fixed source, or automatic choice by what the connection carries."""

PlaybackSource = Literal["auto", "high", "mid", "low"]
"""Recorded playback quality selection: a fixed tier, or automatic tier choice from the recorded coverage."""

CameraActivityMode = Literal["always-on", "activity", "standby"]
"""When the live stream runs: continuously, only during activity, or on demand."""

MotionResolution = Literal["low", "medium", "high"]
"""
Motion detection resolution setting.
Higher resolution = more accurate but slower.
"""

AudioCodec = Literal[
    "PCMU", "PCMA", "MPEG4-GENERIC", "opus", "G722", "G726", "MPA", "PCM", "FLAC", "ELD", "PCML", "L16"
]
"""Supported audio codecs (RTP/SDP format names)."""

AudioFFmpegCodec = Literal[
    "pcm_mulaw", "pcm_alaw", "aac", "libopus", "g722", "g726", "mp3", "pcm_s16be", "pcm_s16le", "flac"
]
"""FFmpeg audio codec names for transcoding."""

VideoCodec = Literal["H264", "H265", "VP8", "VP9", "AV1", "JPEG", "RAW"]
"""Supported video codecs (RTP/SDP format names)."""

VideoFFmpegCodec = Literal["h264", "hevc", "vp8", "vp9", "av1", "mjpeg", "rawvideo"]
"""FFmpeg video codec names for transcoding."""

RTSPAudioCodec = Literal["aac", "opus", "pcma"]
"""Audio codecs supported for RTSP streaming."""

ProbeAudioCodec = Literal["aac", "opus", "pcma"]
"""Audio codecs supported for stream probing."""

VideoStreamingMode = Literal["auto", "webrtc", "mse", "webrtc/tcp"]
"""
Video streaming mode for UI playback.
- `auto`: Automatically select best method
- `webrtc`: WebRTC with UDP (lowest latency)
- `webrtc/tcp`: WebRTC with TCP fallback
- `mse`: Media Source Extensions (browser native)
"""

CameraAspectRatioPreset = Literal["16:9", "9:16", "8:3", "4:3", "1:1"]
"""Built-in aspect ratio presets offered as quick picks in the UI."""

CameraAspectRatio = CameraAspectRatioPreset | str
"""Camera aspect ratio for UI display: a preset or any custom ``width:height`` ratio."""

CameraPlayerFormat = Literal["picture", "16:9", "4:3"]
"""
Shape of the large player in the UI. ``picture`` follows the aspect ratio of the
camera, a ratio fits the picture into that shape with black bars.
"""

Point = tuple[float, float]
"""Zone polygon coordinate as [x, y] tuple (0-100 percentage)."""

LineDirection = Literal["both", "a-to-b", "b-to-a"]
"""
Line crossing direction filter.
- `both`: Trigger on crossings in either direction
- `a-to-b`: Trigger only when crossing from A side to B side
- `b-to-a`: Trigger only when crossing from B side to A side
"""

StreamDirection = Literal["sendonly", "recvonly", "sendrecv", "inactive"]
"""Stream direction (from SDP)."""

DetectionEventState = Literal["active", "ended"]
"""Event lifecycle state."""

EventTriggerType = Literal[
    "motion",
    "audio",
    "contact",
    "doorbell",
    "switch",
    "light",
    "siren",
    "security_system",
    "line-crossing",
    "occupancy",
    "smoke",
    "leak",
    "gas",
    "carbonMonoxide",
    "heat",
    "cold",
    "vibration",
    "tamper",
    "problem",
    "power",
    "lock",
    "garage",
    "glassBreak",
    "access",
    "presence",
    "cover",
    "valve",
    "fan",
    "humidifier",
    "airPurifier",
    "thermostat",
    "waterHeater",
    "vacuum",
    "lawnMower",
    "mediaPlayer",
    "scene",
    "chime",
    "button",
    "battery",
    "airQuality",
]
"""Event trigger type."""

EVENT_TRIGGER_TYPES: tuple[str, ...] = (
    "motion",
    "audio",
    "contact",
    "doorbell",
    "switch",
    "light",
    "siren",
    "security_system",
    "line-crossing",
    "occupancy",
    "smoke",
    "leak",
    "gas",
    "carbonMonoxide",
    "heat",
    "cold",
    "vibration",
    "tamper",
    "problem",
    "power",
    "lock",
    "garage",
    "glassBreak",
    "access",
    "presence",
    "cover",
    "valve",
    "fan",
    "humidifier",
    "airPurifier",
    "thermostat",
    "waterHeater",
    "vacuum",
    "lawnMower",
    "mediaPlayer",
    "scene",
    "chime",
    "button",
    "battery",
    "airQuality",
)
"""All event trigger types as a runtime-accessible tuple."""

DetectionEventType = Literal["start", "end", "update", "segment-start", "segment-update", "segment-end"]
"""Detection event message type (lifecycle phase)."""
