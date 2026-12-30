from __future__ import annotations

from collections.abc import Set
from typing import Literal, NotRequired, Protocol, TypedDict, get_args, overload, runtime_checkable

CameraRight = Literal[
    "live:read",
    "talk:write",
    "ptz:write",
    "controls:read",
    "controls:write",
    "locks:read",
    "locks:write",
    "privacy:write",
    "events:read",
    "events:write",
    "recordings:read",
    "recordings:write",
    "export:write",
    "delete:write",
    "analysis:read",
    "shares:read",
    "shares:write",
    "settings:read",
    "settings:write",
    "sources:read",
    "sources:write",
    "cameras:read",
    "cameras:write",
]
"""A right that is given for single cameras."""

ServerRight = Literal[
    "sensors:read",
    "sensors:write",
    "rooms:write",
    "faces:read",
    "faces:write",
    "alerts:read",
    "alerts:write",
    "automations:read",
    "automations:write",
    "automations_run:write",
    "automations_web:write",
    "assistant:write",
    "assistant_settings:read",
    "assistant_settings:write",
    "system_notifications:read",
    "recording_settings:read",
    "recording_settings:write",
    "cast:write",
    "users:read",
    "users:write",
    "audit:read",
    "metrics:read",
    "logs:read",
    "logs:write",
    "training:read",
    "training:write",
    "mqtt:read",
    "mqtt:write",
    "instances:read",
    "instances:write",
    "plugins:read",
    "plugins:write",
    "updates:read",
    "updates:write",
    "workers:read",
    "workers:write",
    "remote:read",
    "remote:write",
    "streaming:read",
    "streaming:write",
    "backup:read",
    "backup:write",
    "system:read",
    "system:write",
    "plugins_install:write",
    "workers_pair:write",
    "backup_restore:write",
    "config:write",
    "terminal:write",
]
"""A right that counts for the whole server."""

AccessRight = CameraRight | ServerRight
"""A right a user can have."""

CAMERA_RIGHTS: tuple[CameraRight, ...] = get_args(CameraRight)
"""Every right an administrator can give for single cameras, as area and level. A user with the ``write`` level of an area also has its ``read`` level."""

SERVER_RIGHTS: tuple[ServerRight, ...] = get_args(ServerRight)
"""Every right that counts for the whole server, as area and level."""


class MethodAccess(TypedDict):
    """The right a user needs to call a method of the plugin.

    A camera right also needs ``cameraArg`` or ``filters``, otherwise the
    method stays with administrators.
    """

    right: AccessRight
    """The right a user needs."""
    cameraArg: NotRequired[int]
    """Position of the argument with the camera ID. The host checks the right on that camera before the method runs."""
    filters: NotRequired[bool]
    """The method spans several cameras and leaves out what ``callerAccess()`` does not allow. The host only checks that the user has the right on one of them."""
    logArgs: NotRequired[list[str]]
    """Names for the arguments the audit log keeps with the call, by position. An empty name leaves one out, a list is kept as its length. Never name a secret."""


@runtime_checkable
class CallerAccess(Protocol):
    """What the user behind a call may do.

    Example:
        ```python
        async def listClips(self) -> list[Clip]:
            access = self.api.callerAccess()
            return [clip for clip in self.clips if access.can("recordings:read", clip.camera_id)]
        ```
    """

    @overload
    def can(self, right: ServerRight) -> bool: ...
    @overload
    def can(self, right: CameraRight, camera_id: str) -> bool: ...
    def can(self, right: AccessRight, camera_id: str | None = None) -> bool:
        """Reports whether the user has a right, a camera right on the given camera.

        Args:
            right: The right to look up.
            camera_id: The camera a camera right is about.

        Returns:
            Whether the user has the right.
        """
        ...

    def cameras(self, right: CameraRight) -> Literal["all"] | Set[str]:
        """Returns the cameras the user has a right on.

        Args:
            right: The camera right to look up.

        Returns:
            The camera IDs, or ``"all"`` when the right covers every camera.
        """
        ...
