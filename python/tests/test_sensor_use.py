from __future__ import annotations

from camera_ui_sdk import ObjectSensor


class TestSensorUse:
    def test_count_as_used_until_the_host_reports_otherwise(self) -> None:
        assert ObjectSensor("Object").isUsed

    def test_keep_the_newer_state_when_an_older_report_arrives_later(self) -> None:
        sensor: ObjectSensor = ObjectSensor("Object")
        changes: list[bool] = []
        sensor.onUseChanged.subscribe(changes.append)

        sensor._setUse({"used": False, "run": "r1", "seq": 2})
        sensor._setUse({"used": True, "run": "r1", "seq": 1})
        assert not sensor.isUsed

        sensor._setUse({"used": True, "run": "r2", "seq": 1})
        assert sensor.isUsed
        assert changes == [False, True]
