from __future__ import annotations

from collections.abc import Mapping, Sequence
from enum import IntEnum, StrEnum
from typing import Any, Generic, Literal, Protocol, overload, runtime_checkable

from typing_extensions import TypedDict, TypeVar

from ..observable import Observable
from .base import Sensor, SensorCategory, SensorLike, SensorType
from .device import DeviceInfo
from .property_spec import PropertySpecOverride


class SecuritySystemState(IntEnum):
    """Security system arm/disarm states."""

    StayArm = 0
    """Armed, occupants home."""
    AwayArm = 1
    """Armed, occupants away."""
    NightArm = 2
    """Armed for night mode."""
    Disarmed = 3
    """System disarmed."""
    AlarmTriggered = 4
    """Alarm is triggered."""


class SecuritySystemProperty(StrEnum):
    """Property names of a security system control."""

    CurrentState = "currentState"
    """The actual current state of the security system."""
    TargetState = "targetState"
    """The desired target state (set by user, transitions to currentState), never AlarmTriggered."""


class SecuritySystemProperties(TypedDict):
    """Property values of a security system control."""

    currentState: SecuritySystemState
    targetState: SecuritySystemState


class SecuritySystemPropertyChangeData(TypedDict):
    """Property change payload emitted on SecuritySystemLike.onPropertyChanged."""

    property: str
    """Name of the changed property, a SecuritySystemProperty value."""
    value: SecuritySystemState
    """New value of the property."""


TStorage = TypeVar("TStorage", bound=Mapping[str, Any], default=dict[str, Any])


@runtime_checkable
class SecuritySystemLike(SensorLike, Protocol):
    """Read-only proxy interface for a security system control."""

    @property
    def type(self) -> SensorType:
        return SensorType.SecuritySystem

    @property
    def onPropertyChanged(self) -> Observable[SecuritySystemPropertyChangeData]: ...

    @overload
    def getValue(
        self, property: Literal[SecuritySystemProperty.CurrentState]
    ) -> SecuritySystemState | None: ...
    @overload
    def getValue(
        self, property: Literal[SecuritySystemProperty.TargetState]
    ) -> SecuritySystemState | None: ...
    @overload
    def getValue(self, property: str) -> object | None: ...


class SecuritySystem(Sensor[SecuritySystemProperties, TStorage, str], Generic[TStorage]):
    """Security system control.

    Override `setTargetState()` to drive hardware and call
    `await super().setTargetState(value)` once the hardware confirms. The base
    implementation updates both `targetState` and `currentState`.

    When the device refuses a command, raise from the override instead of calling
    ``super()``: the write fails for whoever sent it and the state stays as it was.
    """

    _requires_frames = False

    def __init__(
        self,
        name: str = "Security System",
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
                SecuritySystemProperty.CurrentState.value: int(SecuritySystemState.Disarmed),
                SecuritySystemProperty.TargetState.value: int(SecuritySystemState.Disarmed),
            }
        )

    @property
    def type(self) -> SensorType:
        return SensorType.SecuritySystem

    @property
    def category(self) -> SensorCategory:
        return SensorCategory.Control

    @property
    def currentState(self) -> SecuritySystemState:
        """The actual current state of the security system."""
        value = self.props.currentState
        return SecuritySystemState(value) if value is not None else SecuritySystemState.Disarmed

    @property
    def targetState(self) -> SecuritySystemState:
        """The desired target state (set by user, transitions to currentState), never AlarmTriggered."""
        value = self.props.targetState
        return SecuritySystemState(value) if value is not None else SecuritySystemState.Disarmed

    async def setTargetState(self, value: SecuritySystemState) -> None:
        """Set the target state. Override to drive hardware and call
        `await super().setTargetState(value)` after success. The base implementation
        syncs both `targetState` and `currentState` to the new value.

        Args:
            value: Desired armed/disarmed state from ``SecuritySystemState``.

        Example:
            ```python
            from camera_ui_sdk import SecuritySystemState

            await alarm.setTargetState(SecuritySystemState.AwayArm)
            ```
        """
        self._write_state(
            {
                SecuritySystemProperty.TargetState.value: int(value),
                SecuritySystemProperty.CurrentState.value: int(value),
            }
        )

    def setCurrentState(self, value: SecuritySystemState) -> None:
        """Publish the actual security system state. Use this for transitions
        that diverge from the user-requested target: ``AlarmTriggered`` when an
        intruder is detected, or arming-delay intermediate states. Read-only
        from cross-process consumers (``updateValue`` ignores it).

        Args:
            value: Current security system state from ``SecuritySystemState``.

        Example:
            ```python
            from camera_ui_sdk import SecuritySystemState

            alarm.setCurrentState(SecuritySystemState.AlarmTriggered)
            ```
        """
        self._write_state({SecuritySystemProperty.CurrentState.value: int(value)})

    async def _apply_value(self, property: str, value: Any) -> None:
        """Routes generic property writes to the semantic setters."""
        if property == SecuritySystemProperty.TargetState.value:
            await self.setTargetState(SecuritySystemState(value))
