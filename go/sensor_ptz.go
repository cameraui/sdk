package sdk

// PTZCapability is an optional capability of a PTZ control.
type PTZCapability string

// Optional capabilities of a PTZ control.
const (
	PTZCapabilityPan              PTZCapability = "pan"              // Camera supports panning (horizontal movement)
	PTZCapabilityTilt             PTZCapability = "tilt"             // Camera supports tilting (vertical movement)
	PTZCapabilityZoom             PTZCapability = "zoom"             // Camera supports zoom
	PTZCapabilityPresets          PTZCapability = "presets"          // Camera supports named position presets
	PTZCapabilityHome             PTZCapability = "home"             // Camera supports a home position
	PTZCapabilityRelativeMove     PTZCapability = "relativeMove"     // Camera executes relative displacement moves
	PTZCapabilityStepMove         PTZCapability = "stepMove"         // Camera turns one fixed step per relative move, whatever displacement was asked for. Set it together with PTZCapabilityRelativeMove
	PTZCapabilityPointMove        PTZCapability = "pointMove"        // Camera turns to a point of its picture. Not needed with an exact PTZCapabilityRelativeMove, camera.ui works out the displacement itself
	PTZCapabilityAbsolutePosition PTZCapability = "absolutePosition" // Camera accepts absolute position writes via `setPosition()`
	PTZCapabilityVelocityControl  PTZCapability = "velocityControl"  // Camera accepts continuous-move commands via `setVelocity()`
)

// PTZProperty is a property name of a PTZ control.
type PTZProperty = string

// Property names of a PTZ control.
const (
	PTZPropertyPosition     PTZProperty = "position"     // Current pan/tilt/zoom position
	PTZPropertyMoving       PTZProperty = "moving"       // Whether the camera is currently moving
	PTZPropertyPresets      PTZProperty = "presets"      // List of available preset names. Empty until `setPresets()` runs
	PTZPropertyVelocity     PTZProperty = "velocity"     // Current movement velocity (continuous move). Undefined until a continuous move was issued
	PTZPropertyTargetPreset PTZProperty = "targetPreset" // Target preset to move to. Undefined until a preset was requested
	PTZPropertyRelativeMove PTZProperty = "relativeMove" // Relative displacement move command (write-only)
	PTZPropertyPointMove    PTZProperty = "pointMove"    // Turn to a point of the picture (write-only command)
	PTZPropertyHome         PTZProperty = "home"         // Move to the home position (write-only command, carries no state)
)

// PTZDirection represents PTZ movement speed for continuous move commands.
//
// Speeds are in normalized range [-1, 1] where -1 is maximum speed in the
// negative direction, 0 stops movement, and 1 is maximum speed in the positive
// direction. Plugins should clamp values to [-1, 1] and map them to
// hardware-specific speeds.
type PTZDirection struct {
	// PanSpeed is the horizontal speed, positive moves right.
	PanSpeed float64 `msgpack:"panSpeed" json:"panSpeed"`
	// TiltSpeed is the vertical speed, positive moves up.
	TiltSpeed float64 `msgpack:"tiltSpeed" json:"tiltSpeed"`
	// ZoomSpeed is the zoom speed, positive zooms in.
	ZoomSpeed float64 `msgpack:"zoomSpeed" json:"zoomSpeed"`
}

// PTZPosition represents an absolute PTZ position.
type PTZPosition struct {
	// Pan is the horizontal position.
	Pan float64 `msgpack:"pan" json:"pan"`
	// Tilt is the vertical position.
	Tilt float64 `msgpack:"tilt" json:"tilt"`
	// Zoom is the zoom level.
	Zoom float64 `msgpack:"zoom" json:"zoom"`
}

// PTZRelativeMove represents a relative displacement for a single PTZ move.
//
// Deltas are normalized to the camera's field of view: PanDelta 1 moves the
// view by one full frame width, TiltDelta 1 by one full frame height. Plugins
// map the deltas to hardware-specific translation spaces (e.g. ONVIF
// RelativeMove).
type PTZRelativeMove struct {
	// PanDelta is the horizontal move, positive moves right.
	PanDelta float64 `msgpack:"panDelta" json:"panDelta"`
	// TiltDelta is the vertical move, positive moves up.
	TiltDelta float64 `msgpack:"tiltDelta" json:"tiltDelta"`
	// ZoomDelta is the zoom change, positive zooms in.
	ZoomDelta float64 `msgpack:"zoomDelta" json:"zoomDelta"`
}

// PTZPoint is a point of the camera picture. The top left corner is (0, 0), the
// bottom right corner (1, 1).
type PTZPoint struct {
	// X is the horizontal position, 0 is the left edge.
	X float64 `msgpack:"x" json:"x"`
	// Y is the vertical position, 0 is the top edge.
	Y float64 `msgpack:"y" json:"y"`
}

type ptzSetters interface {
	SetPosition(value PTZPosition) error
	SetVelocity(value PTZDirection) error
	SetRelativeMove(value PTZRelativeMove) error
	SetPointMove(value PTZPoint) error
	SetTargetPreset(value string) error
	GoHome() error
}

// PTZControl is a pan-tilt-zoom camera control sensor. Override SetPosition /
// SetVelocity / SetTargetPreset (by embedding PTZControl in your own type and
// shadowing the methods) to drive hardware, then call the corresponding
// embedded method after success to sync the SDK state. For hardware-pushed
// state updates (e.g. PTZ position change events), call the embedded methods
// directly from your event handler. That bypasses any plugin override and only
// syncs state.
//
// Set capabilities to advertise supported axes and features. Use SetPresets to
// publish the discovered preset list and SetMoving to publish movement state.
//
// When the device refuses a command, return an error from the override instead of
// calling the embedded method: the write fails for whoever sent it and the state
// stays as it was.
type PTZControl struct{ BaseSensor }

// NewPTZControl creates a PTZ control with the given name and options.
func NewPTZControl(name string, opts ...SensorOption) *PTZControl {
	s := &PTZControl{BaseSensor: NewBaseSensor(name, opts...)}
	s.writeState(map[string]any{
		PTZPropertyPosition: PTZPosition{Pan: 0, Tilt: 0, Zoom: 0},
		PTZPropertyMoving:   false,
		PTZPropertyPresets:  []string{},
	})
	s.handleWrites(s)
	return s
}

func (s *PTZControl) GetType() SensorType         { return SensorTypePTZ }
func (s *PTZControl) GetCategory() SensorCategory { return SensorCategoryControl }
func (s *PTZControl) ToJSON() sensorJSON          { return s.toBaseJSON(s.GetType(), s.GetCategory()) }

// GetPosition returns the current pan/tilt/zoom position.
func (s *PTZControl) GetPosition() PTZPosition {
	if v, ok := s.GetValue(PTZPropertyPosition).(PTZPosition); ok {
		return v
	}
	return PTZPosition{}
}

// IsMoving reports whether the camera is currently moving.
func (s *PTZControl) IsMoving() bool {
	v, _ := s.GetValue(PTZPropertyMoving).(bool)
	return v
}

// GetPresets returns the available preset names, empty until SetPresets runs.
func (s *PTZControl) GetPresets() []string {
	if v, ok := s.GetValue(PTZPropertyPresets).([]string); ok {
		return v
	}
	return nil
}

// GetVelocity returns the current movement velocity (continuous move). ok is false until a continuous move was issued.
func (s *PTZControl) GetVelocity() (PTZDirection, bool) {
	v, ok := s.GetValue(PTZPropertyVelocity).(PTZDirection)
	return v, ok
}

// GetTargetPreset returns the target preset to move to. ok is false until a preset was requested.
func (s *PTZControl) GetTargetPreset() (string, bool) {
	v, ok := s.GetValue(PTZPropertyTargetPreset).(string)
	return v, ok
}

// SetPosition sets the absolute PTZ position.
//
// Example:
//
//	ptz.SetPosition(PTZPosition{Pan: 0.25, Tilt: -0.1, Zoom: 0.5})
func (s *PTZControl) SetPosition(value PTZPosition) error {
	s.writeState(map[string]any{PTZPropertyPosition: value})
	return nil
}

// SetVelocity sets the continuous-move velocity. The velocity property is unset
// until the first continuous move is issued.
//
// Example:
//
//	ptz.SetVelocity(PTZDirection{PanSpeed: 0.5, TiltSpeed: 0, ZoomSpeed: 0})
//	ptz.SetVelocity(PTZDirection{}) // stop
func (s *PTZControl) SetVelocity(value PTZDirection) error {
	s.writeState(map[string]any{PTZPropertyVelocity: value})
	return nil
}

// SetRelativeMove issues a relative displacement move. Shadow this method to
// drive hardware (e.g. ONVIF RelativeMove in a translation space) and call the
// embedded method after success to sync the SDK state. Advertise
// PTZCapabilityRelativeMove when the camera supports it.
//
// Example:
//
//	// move the view a third of a frame to the right, a tenth down
//	ptz.SetRelativeMove(PTZRelativeMove{PanDelta: 0.33, TiltDelta: -0.1, ZoomDelta: 0})
func (s *PTZControl) SetRelativeMove(value PTZRelativeMove) error {
	s.writeState(map[string]any{PTZPropertyRelativeMove: value})
	return nil
}

// SetPointMove turns the camera until a point of its current picture is in the
// centre. Shadow this method to drive hardware and call the embedded method
// after success to sync the SDK state. End the move early when another command
// arrives. Advertise PTZCapabilityPointMove when you shadow it.
//
// Example:
//
//	// a point to the right, at half height
//	ptz.SetPointMove(PTZPoint{X: 0.8, Y: 0.5})
func (s *PTZControl) SetPointMove(value PTZPoint) error {
	s.writeState(map[string]any{PTZPropertyPointMove: value})
	return nil
}

// SetTargetPreset sets the target preset ID. The property is unset until this
// runs.
//
// Example:
//
//	ptz.SetTargetPreset("Driveway")
func (s *PTZControl) SetTargetPreset(value string) error {
	s.writeState(map[string]any{PTZPropertyTargetPreset: value})
	return nil
}

// SetPresets publishes the discovered preset list. The preset list stays empty
// until this runs.
//
// Example:
//
//	ptz.SetPresets([]string{"Home", "Driveway", "Backyard"})
func (s *PTZControl) SetPresets(value []string) {
	s.writeState(map[string]any{PTZPropertyPresets: value})
}

// SetMoving publishes the movement state.
//
// Example:
//
//	ptz.SetMoving(true)
func (s *PTZControl) SetMoving(value bool) {
	s.writeState(map[string]any{PTZPropertyMoving: value})
}

// GoHome moves the PTZ to the home position (0, 0, 0).
//
// Example:
//
//	ptz.GoHome()
func (s *PTZControl) GoHome() error {
	return outerOr[ptzSetters](&s.BaseSensor, s).SetPosition(PTZPosition{Pan: 0, Tilt: 0, Zoom: 0})
}

func (s *PTZControl) isCommand(property string) bool {
	return property == PTZPropertyRelativeMove || property == PTZPropertyPointMove
}

func (s *PTZControl) applyValue(property string, value any) error {
	setters := outerOr[ptzSetters](&s.BaseSensor, s)
	switch property {
	case PTZPropertyPosition:
		if pos, ok := coercePTZPosition(value); ok {
			if err := setters.SetPosition(pos); err != nil {
				return err
			}
		}
	case PTZPropertyVelocity:
		if dir, ok := coercePTZDirection(value); ok {
			if err := setters.SetVelocity(dir); err != nil {
				return err
			}
		}
	case PTZPropertyTargetPreset:
		if str, ok := value.(string); ok {
			if err := setters.SetTargetPreset(str); err != nil {
				return err
			}
		}
	case PTZPropertyRelativeMove:
		if move, ok := coercePTZRelativeMove(value); ok {
			if err := setters.SetRelativeMove(move); err != nil {
				return err
			}
		}
	case PTZPropertyPointMove:
		if point, ok := coercePTZPoint(value); ok {
			if err := setters.SetPointMove(point); err != nil {
				return err
			}
		}
	case PTZPropertyHome:
		if err := setters.GoHome(); err != nil {
			return err
		}
	}
	return nil
}

func coercePTZPosition(value any) (PTZPosition, bool) {
	switch v := value.(type) {
	case PTZPosition:
		return v, true
	case map[string]any:
		pan, _ := toFloat64(v["pan"])
		tilt, _ := toFloat64(v["tilt"])
		zoom, _ := toFloat64(v["zoom"])
		return PTZPosition{Pan: pan, Tilt: tilt, Zoom: zoom}, true
	}
	return PTZPosition{}, false
}

func coercePTZDirection(value any) (PTZDirection, bool) {
	switch v := value.(type) {
	case PTZDirection:
		return v, true
	case map[string]any:
		pan, _ := toFloat64(v["panSpeed"])
		tilt, _ := toFloat64(v["tiltSpeed"])
		zoom, _ := toFloat64(v["zoomSpeed"])
		return PTZDirection{PanSpeed: pan, TiltSpeed: tilt, ZoomSpeed: zoom}, true
	}
	return PTZDirection{}, false
}

func coercePTZRelativeMove(value any) (PTZRelativeMove, bool) {
	switch v := value.(type) {
	case PTZRelativeMove:
		return v, true
	case map[string]any:
		pan, _ := toFloat64(v["panDelta"])
		tilt, _ := toFloat64(v["tiltDelta"])
		zoom, _ := toFloat64(v["zoomDelta"])
		return PTZRelativeMove{PanDelta: pan, TiltDelta: tilt, ZoomDelta: zoom}, true
	}
	return PTZRelativeMove{}, false
}

func coercePTZPoint(value any) (PTZPoint, bool) {
	switch v := value.(type) {
	case PTZPoint:
		return v, true
	case map[string]any:
		x, _ := toFloat64(v["x"])
		y, _ := toFloat64(v["y"])
		return PTZPoint{X: x, Y: y}, true
	}
	return PTZPoint{}, false
}
