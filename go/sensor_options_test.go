package sdk

import (
	"slices"
	"testing"
)

func TestWithCapabilitiesStartsTheSensorWithThem(t *testing.T) {
	capabilities := []string{LightCapabilityBrightness, LightCapabilityColor}
	light := NewLightControl("Porch", WithCapabilities(capabilities...))
	capabilities[0] = LightCapabilityColorTemperature

	if got := light.GetCapabilities(); !slices.Equal(got, []string{LightCapabilityBrightness, LightCapabilityColor}) {
		t.Fatalf("capabilities = %v", got)
	}
	if !light.HasCapability(LightCapabilityColor) {
		t.Fatal("color capability missing")
	}
}
