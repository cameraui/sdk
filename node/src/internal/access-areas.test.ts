import { describe, expect, it } from 'vitest';

import { CAMERA_RIGHTS, SERVER_RIGHTS } from '../plugin/access.js';
import { SensorType } from '../sensor/base.js';
import { ACCESS_AREAS, sensorAccess } from './access-areas.js';

const ACCESS_RIGHTS = [...CAMERA_RIGHTS, ...SERVER_RIGHTS];

describe('access areas', () => {
  it('give every sensor type a right to switch it that exists', () => {
    const rights = new Set<string>(ACCESS_RIGHTS);
    for (const type of Object.values(SensorType)) {
      const { read = [], write } = sensorAccess(type);
      for (const right of [...read, write]) expect(rights.has(right), `${type}: ${right}`).toBe(true);
    }
  });

  it('keep what locks a door apart from lights', () => {
    for (const type of [SensorType.Lock, SensorType.Garage, SensorType.SecuritySystem]) expect(sensorAccess(type).write).toBe('locks:write');
    expect(sensorAccess(SensorType.Light).write).toBe('controls:write');
    expect(sensorAccess(SensorType.PTZ).write).toBe('ptz:write');
  });

  it('list exactly the rights a plugin can ask for', () => {
    const named = Object.entries(ACCESS_AREAS).flatMap(([area, { levels }]) => levels.map((level) => `${area}:${level}`));
    expect(named.sort()).toEqual([...ACCESS_RIGHTS].sort());
  });

  it('only require rights that exist', () => {
    for (const { requires } of Object.values(ACCESS_AREAS)) if (requires) expect(ACCESS_RIGHTS).toContain(requires);
  });
});
