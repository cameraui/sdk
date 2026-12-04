from __future__ import annotations

from camera_ui_sdk import LightCapability, LightControl


class TestSensorOptions:
    def test_start_the_sensor_with_the_capabilities_they_list_each_once(self) -> None:
        light: LightControl = LightControl(
            "Porch",
            capabilities=[LightCapability.Brightness, LightCapability.Brightness, LightCapability.Color],
        )

        assert light.capabilities == [LightCapability.Brightness, LightCapability.Color]
        assert light.hasCapability(LightCapability.Color)
        assert light.toJSON()["capabilities"] == [LightCapability.Brightness, LightCapability.Color]
