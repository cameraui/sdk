from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..plugin.access import AccessRight

INTERFACE_METHODS: dict[str, AccessRight] = {
    "testObjectDetection": "analysis:read",
    "testFaceDetection": "analysis:read",
    "testLicensePlateDetection": "analysis:read",
    "testClipEmbedding": "analysis:read",
    "embedImages": "analysis:read",
    "embedFaceImages": "analysis:read",
    "embedPersonImages": "analysis:read",
    "segmentImages": "analysis:read",
    "getOAuthMetadata": "plugins:read",
    "getOAuthState": "plugins:write",
    "startDeviceFlow": "plugins:write",
    "cancelDeviceFlow": "plugins:write",
    "startAuthCodeFlow": "plugins:write",
    "completeAuthCodeFlow": "plugins:write",
    "cancelAuthCodeFlow": "plugins:write",
    "configureClientCredentials": "plugins:write",
    "disconnect": "plugins:write",
}
"""Interface methods the UI calls on a plugin itself, with the right a user needs for them."""
