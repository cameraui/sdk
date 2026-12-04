import { describe, expect, it } from 'vitest';

import { LightCapability, LightControl } from './light.js';

describe('sensor options', () => {
  it('start the sensor with the capabilities they list, each once', () => {
    const light = new LightControl('Porch', { capabilities: [LightCapability.Brightness, LightCapability.Brightness, LightCapability.Color] });

    expect(light.capabilities).toEqual([LightCapability.Brightness, LightCapability.Color]);
    expect(light.hasCapability(LightCapability.Color)).toBe(true);
    expect(light.toJSON().capabilities).toEqual([LightCapability.Brightness, LightCapability.Color]);
  });
});
