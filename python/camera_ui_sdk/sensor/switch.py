from __future__ import annotations

from collections.abc import Mapping, Sequence
from enum import StrEnum
from typing import Any, Generic, Literal, Protocol, overload, runtime_checkable

from typing_extensions import TypedDict, TypeVar

from ..observable import Observable
from .base import Sensor, SensorCategory, SensorLike, SensorType
from .device import DeviceInfo
from .property_spec import PropertySpecOverride


class SwitchProperty(StrEnum):
    """Property names of a switch control."""

    On = "on"
    """Whether the switch is on."""


class SwitchControlProperties(TypedDict):
    """Property values of a switch control."""

    on: bool


class SwitchPropertyChangeData(TypedDict):
    """Property change payload emitted on SwitchControlLike.onPropertyChanged."""

    property: str
    """Name of the changed property, a SwitchProperty value."""
    value: bool
    """New value of the property."""


TStorage = TypeVar("TStorage", bound=Mapping[str, Any], default=dict[str, Any])


@runtime_checkable
class SwitchControlLike(SensorLike, Protocol):
    """Read-only proxy interface for a switch control."""

    @property
    def type(self) -> SensorType:
        return SensorType.Switch

    @property
    def onPropertyChanged(self) -> Observable[SwitchPropertyChangeData]: ...

    @overload
    def getValue(self, property: Literal[SwitchProperty.On]) -> bool | None: ...
    @overload
    def getValue(self, property: str) -> object | None: ...


class SwitchControl(Sensor[SwitchControlProperties, TStorage, str], Generic[TStorage]):
    """Generic on/off switch control. Override `setOn()` / `setOff()` to drive
    hardware and call `await super().setOn()` / `await super().setOff()` after
    success to sync the SDK state. For hardware-pushed updates, call the super
    methods from your event handler. That bypasses any plugin override and only
    syncs state.

    When the device refuses a command, raise from the override instead of calling
    ``super()``: the write fails for whoever sent it and the state stays as it was.
    """

    _requires_frames = False

    def __init__(
        self,
        name: str = "Switch",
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
        self._write_state({SwitchProperty.On.value: False})

    @property
    def type(self) -> SensorType:
        return SensorType.Switch

    @property
    def category(self) -> SensorCategory:
        return SensorCategory.Control

    @property
    def on(self) -> bool:
        """Whether the switch is on."""
        return bool(self.props.on)

    async def setOn(self) -> None:
        """Turn the switch on. Override to drive hardware and call
        `await super().setOn()` after success to sync the SDK state.

        Example:
            ```python
            await sw.setOn()
            ```
        """
        self._write_state({SwitchProperty.On.value: True})

    async def setOff(self) -> None:
        """Turn the switch off. Override to drive hardware and call
        `await super().setOff()` after success to sync the SDK state.

        Example:
            ```python
            await sw.setOff()
            ```
        """
        self._write_state({SwitchProperty.On.value: False})

    async def _apply_value(self, property: str, value: Any) -> None:
        """Routes generic property writes to the semantic setters."""
        if property == SwitchProperty.On.value:
            if value:
                await self.setOn()
            else:
                await self.setOff()
