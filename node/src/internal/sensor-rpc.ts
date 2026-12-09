import type { SensorCategory, SensorPropertyType, SensorSourceState, SensorType } from '../sensor/base.js';
import type { DeviceInfo, SensorDevice } from '../sensor/device.js';
import type { PropertySpecOverride } from '../sensor/meta.js';
import type { ModelSpec } from '../sensor/spec.js';

export interface PropertyChangedEvent {
  sensorId: string;
  sensorType: SensorType;
  property: SensorPropertyType;
  value: unknown;
  /** Not sent by the server. */
  previousValue?: unknown;
  /** Change time in epoch milliseconds. */
  timestamp: number;
}

/** @internal */
export type PropertyUpdateFn = (properties: Record<string, unknown>) => void;

/** @internal */
export type CapabilityUpdateFn = (capabilities: string[]) => void;

/** @internal */
export interface SensorMembership {
  /** `null` leaves the device. */
  device: DeviceInfo | null;
  primary: boolean;
}

/** @internal */
export interface SensorDeviceState {
  device?: SensorDevice;
  displayName: string;
  shortName: string;
  primary: boolean;
}

/** @internal */
export interface SensorUse {
  used: boolean;
  run: string;
  seq: number;
}

export interface SensorSourcePatch {
  sourceState?: SensorSourceState;
  address?: string;
  membership?: SensorMembership;
  /** The full map, replaces the one the host has. */
  propertySpecs?: Record<string, PropertySpecOverride>;
}

export type SourceUpdateFn = (patch: SensorSourcePatch) => void;

export interface SensorJSON {
  id: string;
  type: SensorType;
  name: string;
  displayName: string;
  category: SensorCategory;
  nativeId?: string;
  pluginId?: string;
  properties: Record<string, unknown>;
  capabilities?: string[];
  requiresFrames?: boolean;
  origin?: string;
  modelSpec?: ModelSpec;
  sourceState?: SensorSourceState;
  address?: string;
  /** Absent when the plugin never set a device, the host then keeps the one it has. */
  membership?: SensorMembership;
  /** Absent from an older SDK, the host then keeps the one it has. */
  propertySpecs?: Record<string, PropertySpecOverride>;
}

/** @internal */
export function isSourceReachable(state: SensorSourceState | undefined): boolean {
  return state !== 'unavailable' && state !== 'removed';
}
