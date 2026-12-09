import { describe, expect, it } from 'vitest';

import { ObjectSensor } from './object.js';

describe('sensor use', () => {
  it('counts as used until the host reports otherwise', () => {
    expect(new ObjectSensor('Object').isUsed).toBe(true);
  });

  it('keeps the newer state when an older report arrives later', () => {
    const sensor = new ObjectSensor('Object');
    const changes: boolean[] = [];
    sensor.onUseChanged.subscribe((used) => changes.push(used));

    sensor._setUse({ used: false, run: 'r1', seq: 2 });
    sensor._setUse({ used: true, run: 'r1', seq: 1 });
    expect(sensor.isUsed).toBe(false);

    sensor._setUse({ used: true, run: 'r2', seq: 1 });
    expect(sensor.isUsed).toBe(true);
    expect(changes).toEqual([false, true]);
  });
});
