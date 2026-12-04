from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from typing import (
    TYPE_CHECKING,
    Any,
    Literal,
    NotRequired,
    Protocol,
    TypedDict,
    runtime_checkable,
)

from .units import UnitSystem, UnitValue, fromUnitSystem, toUnitSystem

if TYPE_CHECKING:
    from ..camera import CameraDevice
    from ..observable import Observable
    from ..plugin import BasePlugin, PluginInfo, PluginInterface
    from ..plugin.notifier import Notification
    from ..sensor.base import SensorType
    from ..sensor.device import DeviceInfo
    from ..sensor.property_spec import PropertySpecOverride


class CoreManagerEvent(TypedDict):
    """
    Core manager event payload.

    Subscribe via ``coreManager.onEvent`` to react to it; the event types are listed there.
    """

    type: str
    """Event type identifier (e.g. ``cloudAccountChanged``)."""

    data: Any
    """Event-specific data payload. Shape depends on the event type."""


class AssistantAskImage(TypedDict):
    """One picture of an assistant request."""

    data: bytes
    """Encoded picture."""

    mimeType: str
    """Media type of the picture, e.g. ``image/jpeg``."""


class AssistantAskRequest(TypedDict, total=False):
    """One completion request to the assistant model the admin assigned to this plugin."""

    prompt: str
    """The user message."""

    system: str
    """Optional system instruction."""

    images: list[AssistantAskImage]
    """Pictures for the request, sent only when the answering model sees pictures."""

    outputSchema: dict[str, Any]
    """JSON schema of the expected answer; the result then carries ``json``."""

    timeoutMs: int
    """Timeout in milliseconds, default 45 s, at most 300 s."""

    modelId: str
    """Id of a configured model to answer with instead of the assigned one. The plugin still needs access, an unknown id falls back to the assigned model."""


class AssistantAskResult(TypedDict, total=False):
    """Answer of ``CoreManager.assistantAsk``: text (and ``json`` when a schema was given) or the reason it did not run."""

    ok: bool
    """Whether the model answered, otherwise ``reason`` and ``message`` say why the call did not run."""

    text: str
    """Answer text."""

    json: Any
    """Parsed answer, set when ``outputSchema`` was given."""

    usage: dict[str, int]
    """Tokens the call consumed, ``promptTokens`` and ``completionTokens``."""

    reason: str
    """Why the call did not run: ``not_allowed``, ``unconfigured``, ``timeout`` or ``error``."""

    message: str
    """Readable description of the failure."""


class AssistantAccess(TypedDict):
    """Whether this plugin may use the assistant model, and what the assigned model can do."""

    allowed: bool
    """True when the admin allowed this plugin under Settings, Assistant."""

    model: str | None
    """Model id of the assigned entry, ``None`` when not allowed."""

    vision: bool | None
    """Result of the picture probe for the assigned entry, ``None`` when unknown."""

    language: str | None
    """Language the assistant answers in (``de``), the instance language unless the assistant settings pick another one. Can be ``None`` on servers before 2.5.0."""


class SensorHistoryEntry(TypedDict):
    """One recorded change of one sensor property."""

    sensorId: str
    """The sensor it belongs to."""

    property: str
    """Property name, e.g. ``detected`` or ``current``."""

    value: str | float | bool | None
    """The value it changed to."""

    timestamp: int
    """When it changed, in milliseconds."""


class PluginCallOptions(TypedDict):
    """How the calls of a proxy from ``CoreManager.connectToPlugin`` wait for an answer."""

    timeoutMs: NotRequired[int]
    """Timeout of each attempt in milliseconds; omitted or zero keeps the default."""

    noRetry: NotRequired[bool]
    """Fail a call at once when no process serves the method, instead of retrying for about 3.5 s."""


@runtime_checkable
class CoreManager(Protocol):
    """
    Core manager interface for system-level operations.

    Provides access to cross-cutting services like the FFmpeg binary path,
    server addresses, the cloud server id, inter-plugin lookup, and a stream
    of core system events.

    Accessed via `api.coreManager` in plugins.

    Example:
        ```python
        ffmpeg_path = await api.coreManager.getFFmpegPath()
        addresses = await api.coreManager.getServerAddresses()


        def on_event(e):
            if e["type"] == "cloudAccountChanged":
                print("Cloud account state:", e["data"])


        api.coreManager.onEvent.subscribe(on_event)
        ```
    """

    @property
    def onEvent(self) -> Observable[CoreManagerEvent]:
        """
        Observable for core manager events (e.g. cloud account changes, ``assistantModelChanged``
        with ``{pluginId, configured}``, ``languageChanged`` with ``{language}``,
        ``unitSystemChanged`` with ``{unitSystem}``).

        Example:
            ```python
            api.coreManager.onEvent.subscribe(lambda e: print(e["type"], e["data"]))
            ```
        """
        ...

    async def connectToPlugin(
        self, pluginName: str, options: PluginCallOptions | None = None
    ) -> BasePlugin | None:
        """
        Connect to another plugin by name. Proxies are cached per plugin and options and share one connection per plugin.

        Args:
            pluginName: Name of the plugin to connect to
            options: Timeout and retry for the calls of the returned proxy

        Returns:
            Plugin instance or None if not found. Cast to specific interface as needed.

        Example:
            ```python
            clip = await api.coreManager.connectToPlugin("CLIP Plugin", {"noRetry": True})
            get_text_embeddings = getattr(clip, "getTextEmbeddings", None)
            if get_text_embeddings is not None:
                try:
                    embeddings = await get_text_embeddings("a red car")
                except Exception:
                    pass  # stopped, or no getTextEmbeddings
            ```
        """
        ...

    async def assistantAsk(self, request: AssistantAskRequest) -> AssistantAskResult:
        """
        Ask the assistant model for one completion.

        The admin decides under Settings, Assistant which plugins may use the model and
        which entry they get; the key never reaches the plugin.

        Args:
            request: Prompt, optional system text, pictures and output schema. ``timeoutMs``
                defaults to 45 s and is capped at 300 s.

        Returns:
            The answer, or ``ok: False`` with the reason when the plugin is not allowed or the call failed.

        Example:
            answer = await api.coreManager.assistantAsk({
                "system": "Answer with one word.",
                "prompt": "Is there a person in this picture?",
                "images": [{"data": jpeg, "mimeType": "image/jpeg"}],
            })
            if answer["ok"]:
                print(answer["text"])
        """
        ...

    async def assistantAccess(self) -> AssistantAccess:
        """
        Check whether this plugin may use the assistant model and what the assigned entry can do.

        Subscribe to the ``assistantModelChanged`` event to learn about changes while running.

        Returns:
            Access flag, model id and picture support.
        """
        ...

    async def getFFmpegPath(self) -> str:
        """
        Get the FFmpeg executable path.

        Returns:
            Path to FFmpeg binary
        """
        ...

    async def getServerAddresses(self) -> list[str]:
        """
        Get server addresses (IP addresses the server is listening on). A plugin running on a worker
        gets the addresses selected for that worker, empty when none are selected.

        Returns:
            List of server addresses
        """
        ...

    async def getCloudServerId(self) -> str:
        """
        Get the cloud server identity this server is registered as.

        Returns the cloud ``server_id`` from the active cloud pairing, or an
        empty string when the server is not connected to the cloud.

        Returns:
            Cloud server id, or an empty string if not paired
        """
        ...

    async def getRestoreGeneration(self) -> str:
        """
        Get the id of the last restore on this server.

        It changes every time a backup is restored or a restore is undone and is
        empty before the first one. A plugin that keeps credentials for an outside
        service compares it with the id it saw when storing them: a different one
        means they came back with a backup and may be outdated.

        Returns:
            Restore id, or an empty string before the first restore
        """
        ...

    async def getInstanceId(self) -> str:
        """
        Get the id of this camera.ui installation.

        A copy of the server made from a backup gets a new id, while a move or
        an undone restore keeps it. A plugin that announces itself on the
        network under a fixed identity compares it with the id it saw before:
        a different one means it now runs on a copy and must not reuse that
        identity.

        Servers older than 2.4.0 do not know the call and reject it.

        Returns:
            Installation id
        """
        ...

    async def getLanguage(self) -> str:
        """
        Get the instance language the admin picked under Settings, System.

        Notifications and other texts a plugin writes without a user in front
        use it. It is a language code like ``de``. Subscribe to the
        ``languageChanged`` event to learn about changes while running.

        Returns:
            Language code, for example ``en`` or ``de``

        Example:
            ```python
            try:
                language = await api.coreManager.getLanguage()
            except Exception:
                language = "en"
            ```
        """
        ...

    async def getUnitSystem(self) -> UnitSystem:
        """
        Get the unit system the admin picked under Settings, System.

        Readings keep their own unit. Texts a plugin writes for a person
        convert with ``toUnitSystem``. Subscribe to the ``unitSystemChanged``
        event to learn about changes while running.

        Returns:
            ``metric`` or ``imperial``

        Example:
            ```python
            try:
                system = await api.coreManager.getUnitSystem()
            except Exception:
                system = UnitSystem.Metric
            ```
        """
        ...

    async def getPluginsByInterface(self, interfaceName: PluginInterface) -> list[PluginInfo]:
        """
        Get all installed, enabled plugins that implement a specific interface.

        Plugins the admin disabled are excluded. A returned plugin may still be
        starting up or may have crashed, so a call into one can fail.

        Args:
            interfaceName: Plugin interface name (e.g., 'ClipDetection')

        Returns:
            List of plugin info dicts with id, name, contract
        """
        ...


@runtime_checkable
class SensorManager(Protocol):
    """
    Read access to the host's sensor registry, via ``api.sensorManager``.

    Sensors are never created here: a camera's own sensors go through
    ``camera.addSensor()``, standalone sensors exist only once the user adopted
    them from a ``SensorDiscoveryProvider``.
    """

    async def getSensorHistory(self, sensorIds: list[str], start: int, end: int) -> list[SensorHistoryEntry]:
        """
        Get what a set of sensors did during a window of time.

        Returns every recorded change between ``start`` and ``end``, and for
        each property also the value it already had when the window opened,
        because a door that was open the whole time says as much as one that
        opened halfway through. Entries come back oldest first.

        The history is a short tail, not an archive: it is coalesced to one
        entry per second and capped per sensor, so a window far in the past may
        be gone.

        Args:
            sensorIds: Sensors to read
            start: Start of the window, in milliseconds
            end: End of the window, in milliseconds

        Returns:
            Recorded changes, oldest first

        Example:
            ```python
            changes = await api.sensorManager.getSensorHistory([contact_id], event_start, event_end)
            opened = [c for c in changes if c["property"] == "detected" and c["value"] is True]
            ```
        """
        ...


@runtime_checkable
class DeviceManager(Protocol):
    """
    Device manager interface for camera operations.
    Provides methods to push discovered cameras and get camera devices.

    Accessed via `api.deviceManager` in plugins.

    Example:
        ```python
        # Get a camera by ID or name
        camera = await api.deviceManager.getCamera("Front Door")

        # Push discovered cameras (for cloud-based discovery)
        discovered = await fetch_cameras_from_cloud()
        await api.deviceManager.pushDiscoveredCameras(discovered)
        ```
    """

    async def pushDiscoveredCameras(self, cameras: list[DiscoveredCamera]) -> None:
        """
        Push discovered cameras to the backend.
        Use this when cameras are discovered asynchronously (e.g., after cloud login).
        Cameras become visible in the UI without waiting for the next poll.
        Only available for CameraController and CameraAndSensorProvider plugins.

        Args:
            cameras: List of discovered cameras to push
        """
        ...

    async def getCamera(self, cameraIdOrName: str) -> CameraDevice | None:
        """
        Get a camera by ID or name.

        Args:
            cameraIdOrName: Camera ID or name

        Returns:
            Camera device or None if not found
        """
        ...


class DiscoveredCamera(TypedDict):
    """
    Discovered camera from a discovery provider.

    Represents a camera found during network scanning or cloud lookup that
    can be adopted into the system. Push these via
    ``deviceManager.pushDiscoveredCameras`` so the user can pick them in
    the UI without waiting for the next discovery poll.
    """

    id: str
    """Unique, stable identifier for this discovered camera (used for deduplication)."""

    name: str
    """Display name shown in the UI adoption list."""

    manufacturer: NotRequired[str]
    """Camera manufacturer label (optional)."""

    model: NotRequired[str]
    """Camera model label (optional)."""

    address: NotRequired[str]
    """Network address (IP or hostname) shown in the UI to disambiguate same-model cameras."""


class DiscoveredSensor(TypedDict):
    """A sensor a plugin can offer for adoption (see ``SensorDiscoveryProvider``)."""

    id: str
    """The source's stable identity for this sensor, never its address: a Home
    Assistant entity-registry id, an MQTT ``unique_id``, a vendor device id.
    It becomes the sensor's ``nativeId``, and a sensor keeps its record,
    assignments and history for as long as this id stays the same. Using a
    mutable address (a Home Assistant ``entity_id``) here turns every rename at
    the source into an orphan plus a new sensor."""

    address: NotRequired[str]
    """Current address at the source (e.g. a Home Assistant entity id), shown next to the name."""

    name: str
    """Display name shown in the UI adoption list."""

    type: SensorType
    """Sensor type the plugin would register the sensor as."""

    room: NotRequired[str]
    """Room or area label from the source system (optional)."""

    manufacturer: NotRequired[str]
    """Manufacturer label (optional). Deprecated: set ``device["manufacturer"]``."""

    model: NotRequired[str]
    """Model label (optional). Deprecated: set ``device["model"]``."""

    device: NotRequired[DeviceInfo]
    """Device the sensor belongs to; the adoption list groups by it and adopting creates it (optional)."""

    primary: NotRequired[bool]
    """Whether the sensor is the main sensor of its ``device`` (optional)."""


class AdoptedSensor(TypedDict):
    """A sensor the user adopted; what the host hands a ``SensorDiscoveryProvider`` to build its runtime sensor from."""

    id: str
    """Persistent registry id, the sensor's ``id`` once bound."""

    nativeId: str
    """The ``DiscoveredSensor.id`` the adoption used."""

    address: NotRequired[str]
    """Last known address at the source, if any."""

    name: str
    """Name at adoption time; the user may have renamed the sensor since."""

    type: SensorType
    """Sensor type the plugin offered it as."""

    capabilities: NotRequired[list[str]]
    """Capabilities the sensor had in the last run, if any."""

    propertySpecs: NotRequired[dict[str, PropertySpecOverride]]
    """Property specs the plugin set in the last run, see ``setPropertySpec()``."""


class CreateDownloadOptions(TypedDict):
    """Options for creating a download."""

    filePath: str
    """Absolute path to the file on disk, inside the plugin's storage folder (``api.storagePath``)."""

    filename: NotRequired[str]
    """Filename for Content-Disposition header (defaults to basename of filePath)."""

    mimeType: NotRequired[str]
    """MIME type for Content-Type header (defaults to application/octet-stream)."""

    ttlMs: NotRequired[int]
    """Time-to-live in milliseconds (defaults to 10 minutes)."""

    cleanup: NotRequired[Literal["never", "on-expiry", "on-download"]]
    """When the file on disk is deleted (registry always expires at TTL).

    - ``never`` (default): file persists; caller manages it.
    - ``on-expiry``: deleted at TTL. Can be fetched N times during the
      window, the right mode for notification images that fan out to
      multiple devices or recipients.
    - ``on-download``: deleted after first successful download OR on TTL,
      whichever first. One-shot mode for things like backup exports."""


class CreateStreamDownloadOptions(CreateDownloadOptions):
    """Options for creating a streaming download (progressive file tailing)."""

    markerPath: str
    """Path to a marker file that signals export is still in progress, inside the plugin's storage folder."""


class CreatePipeDownloadOptions(TypedDict):
    """Options for creating a pipe download (bytes straight from the plugin)."""

    filename: str
    """Filename for Content-Disposition header."""

    mimeType: NotRequired[str]
    """MIME type for Content-Type header (defaults to application/octet-stream)."""

    ttlMs: NotRequired[int]
    """How long the download waits to be fetched, in milliseconds (defaults to 10 minutes)."""


PipeDownloadSource = Callable[[], AsyncIterator[bytes]]
"""Yields the bytes of a pipe download, as fast as the client reads them.

The iterator is closed when the client is gone, a raised error fails the download."""


class DownloadToken(TypedDict):
    """Token returned after registering a download."""

    token: str
    """Unique download token."""

    url: str
    """In-app, same-origin URL: ``/api/download/<token>``.
    Use for callers already authenticated against this server."""

    publicUrl: str
    """Externally-reachable, session-less URL the server publishes for
    out-of-band fetchers (push-notification image attachments, FCM / APNs
    payloads, share recipients). Shape: ``<externalUrl>/api/download/<token>``,
    where the token is the auth. Empty string when the server has no external
    URL configured (LAN-only deployments); fall back to ``url`` for in-app
    callers."""

    expiresAt: int
    """Unix timestamp (ms) when the token expires."""


@runtime_checkable
class DownloadManager(Protocol):
    """
    Download manager interface for token-based file downloads.

    Plugins register a file and get back a token URL. No JWT is involved, the
    token itself is the auth.

    Accessed via ``api.downloadManager`` in plugins.

    Example:
        ```python
        result = await api.downloadManager.createDownload(
            {
                "filePath": f"{api.storagePath}/export.mp4",
                "filename": "recording.mp4",
                "mimeType": "video/mp4",
                "ttlMs": 600000,
                "cleanup": "on-download",
            }
        )
        token, url = result["token"], result["url"]
        ```
    """

    async def createDownload(self, options: CreateDownloadOptions) -> DownloadToken:
        """
        Register a file for download and get a token-based URL.

        Args:
            options: Download options

        Returns:
            Token, URL, and expiry information
        """
        ...

    async def createStreamDownload(self, options: CreateStreamDownloadOptions) -> DownloadToken:
        """
        Register a streaming file for progressive download.

        The file is tailed during writing; the marker file signals completion.

        Args:
            options: Streaming download options (includes markerPath)

        Returns:
            Token, URL, and expiry information
        """
        ...

    async def createPipeDownload(
        self, options: CreatePipeDownloadOptions, source: PipeDownloadSource
    ) -> DownloadToken:
        """
        Register a download whose bytes the plugin produces while the client receives them.

        Nothing is written to disk, and one request gets the bytes.

        Args:
            options: Pipe download options
            source: Yields the bytes, called once when the client fetches the download

        Returns:
            Token, URL, and expiry information

        Example:
            ```python
            async def rows() -> AsyncIterator[bytes]:
                async for row in read_rows():
                    yield row.encode()


            result = await api.downloadManager.createPipeDownload(
                {"filename": "events.csv", "mimeType": "text/csv"},
                rows,
            )
            ```
        """
        ...

    async def deleteDownload(self, token: str) -> None:
        """
        Remove a download token and optionally delete the file.

        Args:
            token: The download token to remove
        """
        ...


@runtime_checkable
class NotificationManager(Protocol):
    """
    Notification manager interface for publishing notifications into the host.

    Plugins call ``publish`` to ask the host to fan a Notification out to every
    installed Notifier-plugin and the in-app UI. The host applies user settings
    (master toggle, per-source toggle, quiet hours) and the publishing plugin's
    declared capabilities; calls from plugins without
    :attr:`PluginCapability.PublishNotifications` are silently dropped.

    Accessed via ``api.notificationManager`` in plugins.

    Example:
        ```python
        await api.notificationManager.publish(
            {
                "title": "Camera offline",
                "body": "Front Door stopped recording",
                "severity": Severity.Warn,
                "deepLink": "/cameras/front-door",
                "data": {"cameraId": "front-door"},
            }
        )
        ```
    """

    async def publish(self, notification: Notification) -> None:
        """
        Send a notification to the host for fan-out to every installed
        Notifier-plugin and the in-app UI.

        Resolves once the publish was handed to the transport. Downstream
        delivery is async and failures there never propagate back here.

        Args:
            notification: Notification payload to publish.
        """
        ...


__all__ = [
    # Manager interfaces
    "AssistantAccess",
    "AssistantAskImage",
    "AssistantAskRequest",
    "AssistantAskResult",
    "CoreManager",
    "CoreManagerEvent",
    "DeviceManager",
    "DownloadManager",
    "NotificationManager",
    "PluginCallOptions",
    "SensorManager",
    # Download types
    "CreateDownloadOptions",
    "CreatePipeDownloadOptions",
    "CreateStreamDownloadOptions",
    "DownloadToken",
    "PipeDownloadSource",
    # Discovery types
    "DiscoveredCamera",
    # Units
    "UnitSystem",
    "UnitValue",
    "fromUnitSystem",
    "toUnitSystem",
]
