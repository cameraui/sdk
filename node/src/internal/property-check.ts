import type { SensorPropertySpec } from '../sensor/meta.js';

/** @internal */
export function checkPropertyWrite(specs: Readonly<Record<string, SensorPropertySpec>>, property: string, value: unknown): unknown {
  const spec = specs[property];
  if (!spec) return value;

  if (typeof value === 'number') {
    if (spec.min !== undefined && value < spec.min) throw new Error(`${property} must be at least ${spec.min}, got ${value}`);
    if (spec.max !== undefined && value > spec.max) throw new Error(`${property} must be at most ${spec.max}, got ${value}`);
    if (spec.step) value = roundToStep(value, spec);
  }
  if (spec.values && !Object.values(spec.values).includes(value as string | number)) {
    throw new Error(`${property} does not support ${String(value)}`);
  }
  if (spec.choices && !spec.choices.some((choice) => choice.value === value)) {
    throw new Error(`${property} has no choice ${String(value)}`);
  }
  if (typeof value === 'string' && spec.maxLength !== undefined && value.length > spec.maxLength) {
    throw new Error(`${property} is longer than ${spec.maxLength} characters`);
  }
  return value;
}

/** @internal */
export function checkSensorWrite(specs: Readonly<Record<string, SensorPropertySpec>>, property: string, value: unknown): unknown {
  const spec = specs[property];
  if (!spec) return value;
  if (!spec.writable) throw new Error(`${property} is not writable`);
  // callers parse typed-in text, so "1234" for a text property arrives as a number
  if (spec.type === 'string' && (typeof value === 'number' || typeof value === 'boolean')) value = String(value);
  // null and undefined stay allowed, some setters take them as stop or clear
  if (value !== null && value !== undefined && !matchesType(spec, value)) throw new Error(`${property} takes a value of type ${spec.type}`);
  return checkPropertyWrite(specs, property, value);
}

/** @internal */
function matchesType(spec: SensorPropertySpec, value: unknown): boolean {
  switch (spec.type) {
    case 'boolean':
      return typeof value === 'boolean';
    case 'number':
      return Number.isFinite(value);
    case 'string':
      return typeof value === 'string';
    case 'enum':
      return typeof value === 'string' || Number.isFinite(value);
    case 'object':
      return typeof value === 'object';
  }
}

/** @internal */
function roundToStep(value: number, spec: SensorPropertySpec): number {
  const step = spec.step!;
  const base = spec.min ?? 0;
  const digits = String(step).split('.')[1]?.length ?? 0;
  const rounded = Number((base + Math.round((value - base) / step) * step).toFixed(digits));
  return Math.min(Math.max(rounded, spec.min ?? -Infinity), spec.max ?? Infinity);
}
