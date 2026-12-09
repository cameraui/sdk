package sdk

import "testing"

func useEvent(sensorID, pluginID string, used bool, run string, seq int64) sensorRegistryEventMessage {
	return sensorRegistryEventMessage{Type: "sensor:use:changed", Data: map[string]any{
		"sensorId": sensorID,
		"pluginId": pluginID,
		"use":      map[string]any{"used": used, "run": run, "seq": seq},
	}}
}

func TestSensorIsUsedUntilTheHostSaysOtherwise(t *testing.T) {
	sensor := NewObjectSensor("Object")
	if !sensor.IsUsed() {
		t.Fatal("a sensor on a host that reports no use should count as used")
	}
	applyRegistration(sensor, &sensorRegistration{ID: "s-1", AssignedCameraIDs: []string{"cam-1"}})
	if !sensor.IsUsed() {
		t.Error("a registration without use changed the default")
	}
}

func TestOlderUseNeverReplacesANewerOne(t *testing.T) {
	sensor := NewObjectSensor("Object")
	var changes []bool
	sensor.OnUseChanged(func(used bool) { changes = append(changes, used) })

	sensor.setUse(&sensorUse{Used: false, Run: "r1", Seq: 2})
	sensor.setUse(&sensorUse{Used: true, Run: "r1", Seq: 1})
	if sensor.IsUsed() {
		t.Error("the registration reply overwrote the newer event")
	}
	sensor.setUse(&sensorUse{Used: true, Run: "r2", Seq: 1})
	if !sensor.IsUsed() {
		t.Error("a new host run did not replace the state of the old one")
	}
	if len(changes) != 2 || changes[0] || !changes[1] {
		t.Errorf("changes = %v, want [false true]", changes)
	}
}

func TestUseEventBeforeTrackingReachesTheCameraSensor(t *testing.T) {
	client := liveClient(t, "plugin")
	manager := newSensorManager(client, nil, &PluginInfo{ID: "p1"}, newLogger(&loggerOptions{Prefix: "test"}))

	sensor := NewObjectSensor("Object")
	sensor.setID("s-1")
	manager.handleGlobalSensorEvent(useEvent("s-1", "p1", true, "r1", 2))
	manager.handleGlobalSensorEvent(useEvent("s-2", "other", true, "r1", 3))
	applyRegistration(sensor, &sensorRegistration{ID: "s-1", Use: &sensorUse{Used: false, Run: "r1", Seq: 1}})
	if sensor.IsUsed() {
		t.Fatal("the registration reply was not applied")
	}
	if err := manager.trackCameraSensor(sensor); err != nil {
		t.Fatal(err)
	}
	if !sensor.IsUsed() {
		t.Error("the use event that arrived during registration was lost")
	}
	if _, ok := manager.uses["s-2"]; ok {
		t.Error("the manager kept the use of another plugin's sensor")
	}

	manager.handleGlobalSensorEvent(useEvent("s-1", "p1", false, "r1", 4))
	if sensor.IsUsed() {
		t.Error("a use event did not reach the tracked sensor")
	}
	manager.untrackCameraSensor("s-1")
	if _, ok := manager.uses["s-1"]; ok {
		t.Error("untracking kept the cached use")
	}
}
