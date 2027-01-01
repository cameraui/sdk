package sdk

import "testing"

type shadowPTZ struct {
	*PTZControl
	velocities []PTZDirection
	positions  []PTZPosition
	points     []PTZPoint
}

func (s *shadowPTZ) SetVelocity(value PTZDirection) error {
	s.velocities = append(s.velocities, value)
	return s.PTZControl.SetVelocity(value)
}

func (s *shadowPTZ) SetPosition(value PTZPosition) error {
	s.positions = append(s.positions, value)
	return s.PTZControl.SetPosition(value)
}

func (s *shadowPTZ) SetPointMove(value PTZPoint) error {
	s.points = append(s.points, value)
	return s.PTZControl.SetPointMove(value)
}

type shadowSiren struct {
	*SirenControl
	activated int
}

func (s *shadowSiren) SetActive() error {
	s.activated++
	return s.SirenControl.SetActive()
}

func TestUpdateValueReachesShadowedSetters(t *testing.T) {
	ptz := &shadowPTZ{PTZControl: NewPTZControl("ptz")}
	if err := ptz.setOuter(ptz); err != nil {
		t.Fatal(err)
	}

	// a full-speed 1 from the browser arrives as int8
	if err := ptz.UpdateValue("velocity", map[string]any{"panSpeed": int8(-1), "tiltSpeed": 0.45, "zoomSpeed": int8(0)}); err != nil {
		t.Fatal(err)
	}
	if err := ptz.UpdateValue("home", nil); err != nil {
		t.Fatal(err)
	}
	if want := (PTZDirection{PanSpeed: -1, TiltSpeed: 0.45}); len(ptz.velocities) != 1 || ptz.velocities[0] != want {
		t.Fatalf("velocities = %v, want [%v]", ptz.velocities, want)
	}
	if len(ptz.positions) != 1 || ptz.positions[0] != (PTZPosition{}) {
		t.Fatalf("home did not reach the shadowed SetPosition: %v", ptz.positions)
	}

	if err := ptz.UpdateValue("pointMove", map[string]any{"x": int8(1), "y": 0.25}); err != nil {
		t.Fatal(err)
	}
	if want := (PTZPoint{X: 1, Y: 0.25}); len(ptz.points) != 1 || ptz.points[0] != want {
		t.Fatalf("points = %v, want [%v]", ptz.points, want)
	}

	siren := &shadowSiren{SirenControl: NewSirenControl("siren")}
	if err := siren.setOuter(siren); err != nil {
		t.Fatal(err)
	}
	if err := siren.UpdateValue("active", true); err != nil {
		t.Fatal(err)
	}
	if siren.activated != 1 || siren.GetValue("active") != true {
		t.Fatalf("activated = %d, active = %v", siren.activated, siren.GetValue("active"))
	}
}

func TestUpdateValueWithoutOuterSyncsState(t *testing.T) {
	ptz := NewPTZControl("ptz")
	if err := ptz.UpdateValue("velocity", map[string]any{"panSpeed": int8(1), "tiltSpeed": int8(0), "zoomSpeed": int8(0)}); err != nil {
		t.Fatal(err)
	}
	if got := ptz.GetValue("velocity"); got != (PTZDirection{PanSpeed: 1}) {
		t.Fatalf("velocity = %v", got)
	}
}
