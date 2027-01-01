from __future__ import annotations

from typing import TYPE_CHECKING, Any, Protocol, TypeAlias, runtime_checkable

if TYPE_CHECKING:
    from ..observable import Observable
    from ..sensor.base import Sensor
    from ..storage import DeviceStorage, JsonSchema
    from ..types import LoggerService

from .config import (
    CameraInactiveSource,
    CameraInformation,
    CameraPluginInfo,
    CameraPropertyObservableObject,
    CameraPublicProperties,
    CameraUiSettings,
    PluginAssignments,
)
from .detection import (
    CameraDetectionSettings,
    CameraZones,
    PtzAutotrackSettings,
)
from .enums import CameraRole, CameraType, StreamingRole
from .events import DetectionEventPayload
from .export import CameraExportSettings
from .frames import CameraFrameWorkerSettings, SnapshotSettings
from .notification import CameraNotificationSettings
from .privacy import CameraPrivacy
from .recording import CameraRecordingSettings
from .streaming import (
    ProbeConfig,
    ProbeStream,
    RTSPUrlOptions,
    SnapshotUrlOptions,
    StreamUrls,
    VideoBitrate,
)


@runtime_checkable
class CameraSource(Protocol):
    """Camera source with snapshot and probe capabilities."""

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
    muted: bool | None
    """Strip the audio track from this source (defaults to False)."""
    urls: StreamUrls
    """Generated streaming URLs."""
    childSourceId: str | None
    """Child source ID (for snapshot fallback)."""
    childCameraId: str | None
    """Camera whose stream shows in the picture-in-picture overlay, instead of a source of this camera."""
    childCameraRole: StreamingRole | None
    """Role of the ``childCameraId`` stream shown in the overlay."""

    async def snapshot(self, forceNew: bool = False) -> bytes | None:
        """
        Get camera snapshot image.

        Args:
            forceNew: Force fresh snapshot (ignore cache).

        Returns:
            JPEG image data or None if unavailable.
        """
        ...

    async def probeStream(
        self, probeConfig: ProbeConfig | None = None, refresh: bool = False
    ) -> ProbeStream | None:
        """
        Probe stream for codec and track information.

        Args:
            probeConfig: What to probe for.
            refresh: Force fresh probe (ignore cache).

        Returns:
            Stream information or None if unavailable.
        """
        ...

    async def getStreamStatus(self) -> str:
        """
        Get the current stream connection status.

        Returns:
            Status string: 'connected', 'connecting', 'error', or 'idle'.
        """
        ...

    async def getVideoBitrate(self) -> VideoBitrate:
        """
        Get the video bitrate the source sends while it streams, otherwise the one last measured.

        Returns:
            The bitrates in bits per second, each 0 while it was never measured.
        """
        ...

    def generateSnapshotUrl(self, options: SnapshotUrlOptions | None = None) -> str:
        """
        Generate Snapshot URL with specified options.

        Args:
            options: URL generation options.

        Returns:
            Snapshot URL string.
        """
        ...


@runtime_checkable
class CameraDeviceSource(CameraSource, Protocol):
    """Camera source with full streaming capabilities."""

    def generateRTSPUrl(self, options: RTSPUrlOptions | None = None) -> str:
        """
        Generate RTSP URL with specified options.

        Args:
            options: URL generation options.

        Returns:
            RTSP URL string.
        """
        ...


@runtime_checkable
class CameraDevice(Protocol):
    """
    Main camera device interface.
    Provides access to camera streams, sensors, and services.
    """

    @property
    def id(self) -> str:
        """Unique camera ID."""
        ...

    @property
    def nativeId(self) -> str | None:
        """Native device ID from plugin."""
        ...

    @property
    def pluginInfo(self) -> CameraPluginInfo | None:
        """Source plugin information."""
        ...

    @property
    def disabled(self) -> bool:
        """Whether camera is disabled."""
        ...

    @property
    def privacy(self) -> CameraPrivacy:
        """Privacy mode of the camera."""
        ...

    @property
    def name(self) -> str:
        """Camera display name."""
        ...

    @property
    def room(self) -> str:
        """Room this camera belongs to."""
        ...

    @property
    def type(self) -> CameraType:
        """Camera type (camera/doorbell)."""
        ...

    @property
    def snapshotSettings(self) -> SnapshotSettings:
        """Snapshot settings."""
        ...

    @property
    def info(self) -> CameraInformation:
        """Camera hardware information."""
        ...

    @property
    def isCloud(self) -> bool:
        """Whether camera streams from cloud."""
        ...

    @property
    def assignments(self) -> PluginAssignments:
        """Which plugin provides each sensor type of the camera."""
        ...

    @property
    def zones(self) -> CameraZones:
        """Zone configurations, one list per purpose."""
        ...

    @property
    def detectionSettings(self) -> CameraDetectionSettings:
        """Detection settings."""
        ...

    @property
    def ptzAutotrack(self) -> PtzAutotrackSettings:
        """PTZ autotracking settings."""
        ...

    @property
    def recordingSettings(self) -> CameraRecordingSettings:
        """Recording settings."""
        ...

    @property
    def notificationSettings(self) -> CameraNotificationSettings:
        """Push notification settings."""
        ...

    @property
    def exportSettings(self) -> CameraExportSettings:
        """How other apps reach the camera."""
        ...

    @property
    def snooze(self) -> bool:
        """Whether detections are snoozed (paused)."""
        ...

    @property
    def frameWorkerSettings(self) -> CameraFrameWorkerSettings:
        """Frame worker settings."""
        ...

    @property
    def interfaceSettings(self) -> CameraUiSettings:
        """UI display settings."""
        ...

    @property
    def sources(self) -> list[CameraDeviceSource]:
        """All video sources in use."""
        ...

    @property
    def inactiveSources(self) -> list[CameraInactiveSource]:
        """Sources the camera is used without."""
        ...

    @property
    def streamSource(self) -> CameraDeviceSource:
        """Primary streaming source."""
        ...

    @property
    def highResolutionSource(self) -> CameraDeviceSource | None:
        """High resolution source (if available)."""
        ...

    @property
    def midResolutionSource(self) -> CameraDeviceSource | None:
        """Mid resolution source (if available)."""
        ...

    @property
    def lowResolutionSource(self) -> CameraDeviceSource | None:
        """Low resolution source (if available)."""
        ...

    @property
    def snapshotSource(self) -> CameraSource | None:
        """Source that getSnapshot uses: the snapshot source or the one marked for snapshots, otherwise the low, mid or high resolution source."""
        ...

    @property
    def connected(self) -> bool:
        """Whether camera is connected."""
        ...

    @property
    def frameWorkerConnected(self) -> bool:
        """Whether frame worker is connected."""
        ...

    @property
    def onConnected(self) -> Observable[bool]:
        """Observable for connection state changes."""
        ...

    @property
    def onFrameWorkerConnected(self) -> Observable[bool]:
        """Observable for frame worker state changes."""
        ...

    @property
    def onDetectionEvent(self) -> Observable[DetectionEventPayload]:
        """
        Observable for detection events.

        Emits 'start', 'update', 'end', 'segment-start', 'segment-update' and 'segment-end'.
        Segments ride on the segment-* messages only, thumbnails on 'segment-start'
        and 'segment-end'.
        """
        ...

    @property
    def logger(self) -> LoggerService:
        """Logger service for this camera."""
        ...

    def getSourceById(self, id: str) -> CameraDeviceSource | None:
        """
        Get a source by its ID.

        Args:
            id: The source ID.

        Returns:
            The matching source, or None if not found.
        """
        ...

    async def getSnapshot(self, forceNew: bool = False) -> bytes | None:
        """
        Get a snapshot from the snapshot source, see ``snapshotSource``.

        Args:
            forceNew: Force fresh snapshot (ignore cache).

        Returns:
            JPEG image data, or None if the camera has no source or no picture.

        Example:
            jpeg = await camera.getSnapshot()
        """
        ...

    def createStorage(self, schemas: list[JsonSchema]) -> DeviceStorage:
        """
        Create storage for plugin-specific camera configuration.

        Args:
            schemas: Schema definitions for the storage.

        Returns:
            Typed device storage instance.
        """
        ...

    async def connect(self) -> None:
        """
        Tell the server this camera is online.

        Only the plugin that owns this camera (via pluginInfo) may connect it.
        """
        ...

    async def disconnect(self) -> None:
        """
        Tell the server this camera is offline.

        Only the plugin that owns this camera (via pluginInfo) may disconnect it.
        """
        ...

    async def setSourceAvailable(self, sourceId: str, available: bool) -> None:
        """
        Report whether the camera offers a source that this plugin serves itself.

        Without it the camera is used as if the source did not exist, its name and settings stay.
        Meant for streams that come and go with the camera's setup, an outage is a ``disconnect``.
        Calls that change nothing are ignored.
        Only the plugin that owns this camera (via pluginInfo) may report it.

        Args:
            sourceId: The source ID, from ``sources`` or ``inactiveSources``.
            available: Whether the camera offers the stream.

        Raises:
            Exception: When the source is not served by the plugin, or is the last high, mid or low resolution source in use.

        Example:
            ```python
            mid = camera.midResolutionSource
            if mid and "mid-resolution" not in streams:
                await camera.setSourceAvailable(mid._id, False)
            ```
        """
        ...

    async def setPipCamera(self, nativeId: str | None) -> None:
        """
        Suggest another camera of this plugin as picture-in-picture, for example the second lens of the same device.

        It applies to every source where the user picked nothing else. The other camera may be added later,
        the server links the two as soon as both exist. Calls that change nothing are ignored.
        Only the plugin that owns this camera (via pluginInfo) may suggest it.

        Args:
            nativeId: The ``nativeId`` of the other camera, ``None`` withdraws the suggestion.

        Example:
            ```python
            if device.lenses > 1:
                await camera.setPipCamera(f"{device.serial}:lens2")
            ```
        """
        ...

    def onPropertyChange(
        self, property: CameraPublicProperties | list[CameraPublicProperties]
    ) -> Observable[CameraPropertyObservableObject]:
        """
        Observe camera property changes.

        Args:
            property: Property name(s) to observe.

        Returns:
            Observable emitting old and new values.
        """
        ...

    async def addSensor(self, sensor: Sensor[Any, Any, Any]) -> None:
        """
        Register a sensor that belongs to this camera's hardware (spotlight,
        siren, PTZ, battery, ...). The host assigns it to this camera and
        reconciles it across restarts like a standalone sensor.

        Registering here declares "this sensor belongs to this camera and no
        other": the assignment is locked, users cannot re-assign it. Sensors
        the user should assign freely are standalone: they exist once the user
        adopted them from a ``SensorDiscoveryProvider``, a plugin never
        registers them itself.

        Args:
            sensor: Sensor instance to register.
        """
        ...

    async def removeSensor(self, sensorId: str) -> None:
        """
        Unregister a sensor this plugin registered on this camera. The
        persisted entity stays (shows disconnected) unless the user deletes it.

        Args:
            sensorId: ID of sensor to unregister.
        """
        ...

    async def implement(self, impl: CameraImplementation) -> None:
        """
        Register a camera implementation for streaming and/or snapshot.

        The impl value should implement StreamingInterface, SnapshotInterface,
        or both.

        Args:
            impl: Object or class implementing camera interfaces.
        """
        ...


@runtime_checkable
class StreamingInterface(Protocol):
    """Optional implementation that provides stream URLs."""

    async def streamUrl(self, source_id: str) -> str:
        """
        Get the streaming URL for a source.

        Args:
            source_id: The ID of the source.

        Returns:
            The streaming URL (e.g. rtsp://, rtmp://, or custom protocol).
        """
        ...


@runtime_checkable
class SnapshotInterface(Protocol):
    """Optional implementation that provides snapshots."""

    async def snapshot(self, source_id: str, force_new: bool = False) -> bytes | None:
        """
        Get a snapshot image from the camera.

        Args:
            source_id: The source ID to get the snapshot from.
            force_new: If True, bypass cache and get a fresh snapshot.

        Returns:
            Image data as bytes, or None if unavailable.
        """
        ...


@runtime_checkable
class TalkbackInterface(Protocol):
    """
    Optional implementation that serves two-way audio apart from the video.

    A source that lists ``cui://talk`` next to ``cui://`` in its ``urls`` dials this endpoint only to talk,
    so the video can come straight from the camera.
    """

    async def talkUrl(self, source_id: str) -> str:
        """
        Get the URL of an RTSP endpoint that offers only the talkback audio of a source.

        Args:
            source_id: The ID of the source.

        Returns:
            The talkback URL (rtsp://).
        """
        ...


CameraImplementation: TypeAlias = StreamingInterface | SnapshotInterface | TalkbackInterface
"""Value accepted by CameraDevice.implement: streaming, snapshot, or both, each optionally with talkback."""
