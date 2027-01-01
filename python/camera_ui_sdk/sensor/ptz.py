from __future__ import annotations

from collections.abc import Mapping, Sequence
from enum import StrEnum
from typing import Any, Generic, Literal, NotRequired, Protocol, overload, runtime_checkable

from typing_extensions import TypedDict, TypeVar

from ..observable import Observable
from .base import Sensor, SensorCategory, SensorLike, SensorType
from .device import DeviceInfo
from .property_spec import PropertySpecOverride


class PTZCapability(StrEnum):
    """Optional capabilities of a PTZ control."""

    Pan = "pan"
    """Camera supports panning (horizontal movement)."""
    Tilt = "tilt"
    """Camera supports tilting (vertical movement)."""
    Zoom = "zoom"
    """Camera supports zoom."""
    Presets = "presets"
    """Camera supports named position presets."""
    Home = "home"
    """Camera supports a home position."""
    RelativeMove = "relativeMove"
    """Camera executes relative displacement moves."""
    StepMove = "stepMove"
    """Camera turns one fixed step per relative move, whatever displacement was asked for. Set it together with `RelativeMove`."""
    PointMove = "pointMove"
    """Camera turns to a point of its picture. Not needed with an exact `RelativeMove`, camera.ui works out the displacement itself."""
    AbsolutePosition = "absolutePosition"
    """Camera accepts absolute position writes via `setPosition()`."""
    VelocityControl = "velocityControl"
    """Camera accepts continuous-move commands via `setVelocity()`."""


class PTZProperty(StrEnum):
    """Property names of a PTZ control."""

    Position = "position"
    """Current pan/tilt/zoom position."""
    Moving = "moving"
    """Whether the camera is currently moving."""
    Presets = "presets"
    """List of available preset names, empty until `setPresets()` runs."""
    Velocity = "velocity"
    """Current movement velocity (continuous move), None until one was issued."""
    TargetPreset = "targetPreset"
    """Target preset to move to, None until a preset was requested."""
    RelativeMove = "relativeMove"
    """Relative displacement move command (write-only)."""
    PointMove = "pointMove"
    """Turn to a point of the picture (write-only command)."""
    Home = "home"
    """Move to the home position (write-only command, carries no state)."""


class PTZPosition(TypedDict):
    """Absolute PTZ position."""

    pan: float
    """Horizontal position."""
    tilt: float
    """Vertical position."""
    zoom: float
    """Zoom level."""


class PTZDirection(TypedDict):
    """PTZ movement speed for continuous move commands.

    Speeds are in normalized range ``[-1, 1]`` where:

    - ``-1`` = maximum speed in negative direction
    - ``0`` = stop movement
    - ``1`` = maximum speed in positive direction

    Plugins should clamp values to ``[-1, 1]`` and map them to hardware-specific
    speeds.
    """

    panSpeed: float
    """Horizontal speed, positive moves right."""
    tiltSpeed: float
    """Vertical speed, positive moves up."""
    zoomSpeed: float
    """Zoom speed, positive zooms in."""


class PTZRelativeMove(TypedDict):
    """Relative displacement for a single PTZ move.

    Deltas are normalized to the camera's field of view: ``panDelta: 1`` moves
    the view by one full frame width, ``tiltDelta: 1`` by one full frame height.
    Plugins map the deltas to hardware-specific translation spaces (e.g. ONVIF
    RelativeMove).
    """

    panDelta: float
    """Horizontal move, positive moves right."""
    tiltDelta: float
    """Vertical move, positive moves up."""
    zoomDelta: float
    """Zoom change, positive zooms in."""


class PTZPoint(TypedDict):
    """A point of the camera picture. The top left corner is ``(0, 0)``, the
    bottom right corner ``(1, 1)``.
    """

    x: float
    """Horizontal position, ``0`` is the left edge."""
    y: float
    """Vertical position, ``0`` is the top edge."""


class PTZControlProperties(TypedDict):
    """Property values of a PTZ control."""

    position: PTZPosition
    moving: bool
    presets: list[str]
    velocity: NotRequired[PTZDirection | None]
    targetPreset: NotRequired[str | None]
    relativeMove: NotRequired[PTZRelativeMove | None]
    pointMove: NotRequired[PTZPoint | None]


class PTZPropertyChangeData(TypedDict):
    """Property change payload emitted on PTZControlLike.onPropertyChanged."""

    property: str
    """Name of the changed property, a PTZProperty value."""
    value: PTZPosition | bool | list[str] | PTZDirection | PTZRelativeMove | PTZPoint | str | None
    """New value of the property."""


TStorage = TypeVar("TStorage", bound=Mapping[str, Any], default=dict[str, Any])


@runtime_checkable
class PTZControlLike(SensorLike, Protocol):
    """Read-only proxy interface for a PTZ control."""

    @property
    def type(self) -> SensorType:
        return SensorType.PTZ

    @property
    def onPropertyChanged(self) -> Observable[PTZPropertyChangeData]: ...

    @property
    def onCapabilitiesChanged(self) -> Observable[list[PTZCapability]]: ...

    @overload
    def getValue(self, property: Literal[PTZProperty.Position]) -> PTZPosition | None: ...
    @overload
    def getValue(self, property: Literal[PTZProperty.Moving]) -> bool | None: ...
    @overload
    def getValue(self, property: Literal[PTZProperty.Presets]) -> list[str] | None: ...
    @overload
    def getValue(self, property: Literal[PTZProperty.Velocity]) -> PTZDirection | None: ...
    @overload
    def getValue(self, property: Literal[PTZProperty.TargetPreset]) -> str | None: ...
    @overload
    def getValue(self, property: Literal[PTZProperty.RelativeMove]) -> PTZRelativeMove | None: ...
    @overload
    def getValue(self, property: Literal[PTZProperty.PointMove]) -> PTZPoint | None: ...
    @overload
    def getValue(self, property: str) -> object | None: ...


class PTZControl(Sensor[PTZControlProperties, TStorage, PTZCapability], Generic[TStorage]):
    """Pan-tilt-zoom camera control.

    Override `setPosition()` / `setVelocity()` / `setTargetPreset()` to drive
    hardware, then call the corresponding `super().X()` method after success to
    sync the SDK state. For hardware-pushed state updates (e.g. PTZ position
    change events), call the super methods from your event handler. That
    bypasses any plugin override and only syncs state.

    Set `capabilities` to advertise supported axes and features. Use
    `setPresets()` to publish the discovered preset list and `setMoving()` to
    publish movement state.

    When the device refuses a command, raise from the override instead of calling
    ``super()``: the write fails for whoever sent it and the state stays as it was.
    """

    _requires_frames = False

    def __init__(
        self,
        name: str = "PTZ",
        *,
        native_id: str | None = None,
        origin: str | None = None,
        address: str | None = None,
        device: DeviceInfo | None = None,
        primary: bool = False,
        property_specs: Mapping[str, PropertySpecOverride] | None = None,
        capabilities: Sequence[str] | None = None,
    ) -> None:
        super().__init__(
            name,
            native_id=native_id,
            origin=origin,
            address=address,
            device=device,
            primary=primary,
            property_specs=property_specs,
            capabilities=capabilities,
        )
        self._write_state(
            {
                PTZProperty.Position.value: {"pan": 0, "tilt": 0, "zoom": 0},
                PTZProperty.Moving.value: False,
                PTZProperty.Presets.value: [],
            }
        )

    @property
    def type(self) -> SensorType:
        return SensorType.PTZ

    @property
    def category(self) -> SensorCategory:
        return SensorCategory.Control

    @property
    def position(self) -> PTZPosition:
        """Current pan/tilt/zoom position."""
        return self.props.position  # type: ignore[no-any-return]

    @property
    def moving(self) -> bool:
        """Whether the camera is currently moving."""
        return bool(self.props.moving)

    @property
    def presets(self) -> list[str]:
        """List of available preset names, empty until `setPresets()` runs."""
        return self.props.presets or []

    @property
    def velocity(self) -> PTZDirection | None:
        """Current movement velocity (continuous move), None until one was issued."""
        return self.props.velocity  # type: ignore[no-any-return]

    @property
    def targetPreset(self) -> str | None:
        """Target preset to move to, None until a preset was requested."""
        return self.props.targetPreset  # type: ignore[no-any-return]

    async def setPosition(self, value: PTZPosition) -> None:
        """Move to an absolute pan/tilt/zoom position. Override to drive hardware
        and call `await super().setPosition(value)` after success to sync the SDK state.

        Args:
            value: Absolute pan/tilt/zoom target position.

        Example:
            ```python
            await ptz.setPosition({"pan": 0.25, "tilt": -0.1, "zoom": 0.5})
            ```
        """
        self._write_state({PTZProperty.Position.value: value})

    async def setVelocity(self, value: PTZDirection | None) -> None:
        """Continuous-move command. Override to drive hardware and call
        `await super().setVelocity(value)` after success to sync the SDK state.

        Args:
            value: Per-axis speeds in ``[-1, 1]``. Stop is zero on every axis.
                ``None`` is ignored and the published ``velocity`` keeps its
                last value.

        Example:
            ```python
            await ptz.setVelocity({"panSpeed": 0.5, "tiltSpeed": 0, "zoomSpeed": 0})
            await ptz.setVelocity({"panSpeed": 0, "tiltSpeed": 0, "zoomSpeed": 0})  # stop
            ```
        """
        self._write_state({PTZProperty.Velocity.value: value})

    async def setRelativeMove(self, value: PTZRelativeMove) -> None:
        """Relative displacement move. Override to drive hardware (e.g. ONVIF
        RelativeMove in a translation space) and call
        `await super().setRelativeMove(value)` after success to sync the SDK state.
        Advertise `PTZCapability.RelativeMove` when the camera supports it.

        Args:
            value: Per-axis displacement, normalized to the field of view.

        Example:
            ```python
            # move the view a third of a frame to the right, a tenth down
            await ptz.setRelativeMove({"panDelta": 0.33, "tiltDelta": -0.1, "zoomDelta": 0})
            ```
        """
        self._write_state({PTZProperty.RelativeMove.value: value})

    async def setPointMove(self, value: PTZPoint) -> None:
        """Turn the camera until a point of its current picture is in the centre.
        Override to drive hardware and call `await super().setPointMove(value)`
        after success to sync the SDK state. End the move early when another
        command arrives. Advertise `PTZCapability.PointMove` when you override it.

        Args:
            value: Point of the picture to turn to.

        Example:
            ```python
            # a point to the right, at half height
            await ptz.setPointMove({"x": 0.8, "y": 0.5})
            ```
        """
        self._write_state({PTZProperty.PointMove.value: value})

    async def setTargetPreset(self, value: str | None) -> None:
        """Preset-move command. Override to drive hardware and call
        `await super().setTargetPreset(value)` after success to sync the SDK state.

        Args:
            value: Preset name to move to. ``None`` is ignored and the published
                ``targetPreset`` keeps its last value.

        Example:
            ```python
            await ptz.setTargetPreset("Driveway")
            ```
        """
        self._write_state({PTZProperty.TargetPreset.value: value})

    def setPresets(self, value: list[str]) -> None:
        """Publish the discovered preset list (typically called once at startup).

        Args:
            value: List of preset names supported by the camera.

        Example:
            ```python
            ptz.setPresets(["Home", "Driveway", "Backyard"])
            ```
        """
        self._write_state({PTZProperty.Presets.value: value})

    def setMoving(self, value: bool) -> None:
        """Publish movement state (e.g. when continuous-move starts/stops).

        Args:
            value: True while the camera is moving.

        Example:
            ```python
            ptz.setMoving(True)
            ```
        """
        self._write_state({PTZProperty.Moving.value: value})

    async def goHome(self) -> None:
        """Move the camera to the home position (pan=0, tilt=0, zoom=0).

        Example:
            ```python
            await ptz.goHome()
            ```
        """
        await self.setPosition({"pan": 0, "tilt": 0, "zoom": 0})

    def _is_command(self, property: str) -> bool:
        return property in (PTZProperty.RelativeMove.value, PTZProperty.PointMove.value)

    async def _apply_value(self, property: str, value: Any) -> None:
        """Routes generic property writes to the semantic setters."""
        if property == PTZProperty.Position.value:
            await self.setPosition(value)
            return
        if property == PTZProperty.Velocity.value:
            await self.setVelocity(value)
            return
        if property == PTZProperty.TargetPreset.value:
            await self.setTargetPreset(value)
            return
        if property == PTZProperty.RelativeMove.value:
            await self.setRelativeMove(value)
            return
        if property == PTZProperty.PointMove.value:
            await self.setPointMove(value)
            return
        if property == PTZProperty.Home.value:
            await self.goHome()
            return
