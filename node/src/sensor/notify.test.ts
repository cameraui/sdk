import { describe, expect, it } from 'vitest';

import { SensorType } from './base.js';
import { SENSOR_META } from './registry.js';

import type { SensorMeta } from './meta.js';

const metas = SENSOR_META as readonly SensorMeta[];

describe('sensor notify rules', () => {
  it('name a property and a value the type has', () => {
    for (const meta of metas) {
      for (const state of meta.notify?.states ?? []) {
        const spec = meta.properties[state.property];
        expect(spec, `${meta.type}.${state.property}`).toBeDefined();
        if (spec.type === 'boolean') expect(typeof state.value, `${meta.type}.${state.state}`).toBe('boolean');
        if (spec.type === 'enum') expect(Object.values(spec.values ?? {}), `${meta.type}.${state.state}`).toContain(state.value);
      }
    }
  });

  it('give every state its own name', () => {
    for (const meta of metas) {
      const names = meta.notify?.states.map((state) => state.state) ?? [];
      expect(new Set(names).size, meta.type).toBe(names.length);
    }
  });

  it('are on by default for alarms, locks and doorbells only', () => {
    const on = metas.filter((meta) => meta.notify?.defaultOn).map((meta) => meta.type);
    expect(on.sort()).toEqual(
      [
        SensorType.Smoke,
        SensorType.CarbonMonoxide,
        SensorType.Gas,
        SensorType.Heat,
        SensorType.Leak,
        SensorType.SecuritySystem,
        SensorType.Lock,
        SensorType.Doorbell,
      ].sort(),
    );
  });
});
