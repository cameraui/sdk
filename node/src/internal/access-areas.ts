import { CAMERA_RIGHTS, SERVER_RIGHTS } from '../plugin/access.js';
import { SensorCategory, SensorType } from '../sensor/base.js';
import { sensorMeta } from '../sensor/registry.js';

import type { AccessRight, CameraRight } from '../plugin/access.js';

/** @internal */
export type AccessLevel = 'read' | 'write';

type AreaOf<R> = R extends `${infer A}:${string}` ? A : never;

type LevelOf<A extends string, R = AccessRight> = R extends `${A}:${infer L}` ? L : never;

/** @internal */
export type AccessArea = AreaOf<AccessRight>;

/**
 * Granted level per area.
 *
 * @internal
 */
export type AccessRights = { [A in AccessArea]?: LevelOf<A> };

interface AreaFlags {
  // on the same camera, the area is worth nothing without it
  requires?: CameraRight;
  // mixes data of every camera, counts only for a grant on all of them
  allCameras?: true;
  // whoever may write here can take over the server
  critical?: true;
}

/** @internal */
export interface AccessAreaInfo extends AreaFlags {
  scope: 'camera' | 'server';
  levels: AccessLevel[];
}

const FLAGS: Partial<Record<AccessArea, AreaFlags>> = {
  talk: { requires: 'live:read' },
  recordings: { requires: 'events:read' },
  export: { requires: 'recordings:read' },
  analysis: { requires: 'events:read' },
  shares: { requires: 'live:read' },
  sources: { critical: true },
  faces: { allCameras: true },
  recording_settings: { allCameras: true },
  automations: { critical: true, allCameras: true },
  logs: { allCameras: true },
  plugins: { critical: true },
  updates: { critical: true },
  workers: { critical: true },
  remote: { critical: true },
  streaming: { critical: true },
  backup: { critical: true },
  system: { critical: true },
  terminal: { critical: true },
};

const areas: Partial<Record<AccessArea, AccessAreaInfo>> = {};

for (const [scope, rights] of [
  ['camera', CAMERA_RIGHTS],
  ['server', SERVER_RIGHTS],
] as const) {
  for (const right of rights) {
    const [area, level] = right.split(':') as [AccessArea, AccessLevel];
    (areas[area] ??= { scope, levels: [], ...FLAGS[area] }).levels.push(level);
  }
}

/**
 * Every area an administrator can grant, in the order they are shown.
 *
 * @internal
 */
export const ACCESS_AREAS = areas as Record<AccessArea, AccessAreaInfo>;

/**
 * Interface methods the UI calls on a plugin itself, with the right a user needs for them.
 *
 * @internal
 */
export const INTERFACE_METHODS = {
  testObjectDetection: 'analysis:read',
  testFaceDetection: 'analysis:read',
  testLicensePlateDetection: 'analysis:read',
  testClipEmbedding: 'analysis:read',
  embedImages: 'analysis:read',
  embedFaceImages: 'analysis:read',
  embedPersonImages: 'analysis:read',
  segmentImages: 'analysis:read',
  getOAuthMetadata: 'plugins:read',
  getOAuthState: 'plugins:write',
  startDeviceFlow: 'plugins:write',
  cancelDeviceFlow: 'plugins:write',
  startAuthCodeFlow: 'plugins:write',
  completeAuthCodeFlow: 'plugins:write',
  cancelAuthCodeFlow: 'plugins:write',
  configureClientCredentials: 'plugins:write',
  disconnect: 'plugins:write',
} as const satisfies Record<string, AccessRight>;

const LOCKING_SENSORS: ReadonlySet<SensorType> = new Set([SensorType.Lock, SensorType.Garage, SensorType.SecuritySystem]);
const DETECTION_READ: CameraRight[] = ['live:read', 'events:read'];

/** @internal */
export interface SensorAccess {
  /** One of them shows the sensor, without any it comes with the camera. */
  read?: CameraRight[];
  write: CameraRight;
}

/**
 * Rights that show a sensor of this type and that switch it.
 *
 * @internal
 */
export function sensorAccess(type: SensorType): SensorAccess {
  if (type === SensorType.PTZ) return { read: ['live:read', 'ptz:write'], write: 'ptz:write' };
  if (LOCKING_SENSORS.has(type)) return { read: ['locks:read'], write: 'locks:write' };

  const meta = sensorMeta(type);
  if (meta?.category === SensorCategory.Control) return { read: ['controls:read'], write: 'controls:write' };
  return { read: meta?.isDetectionType ? DETECTION_READ : undefined, write: 'controls:write' };
}
