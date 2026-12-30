/**
 * Every right an administrator can give for single cameras, as area and level.
 * A user with the `write` level of an area also has its `read` level.
 */
export const CAMERA_RIGHTS = [
  'live:read',
  'talk:write',
  'ptz:write',
  'controls:read',
  'controls:write',
  'locks:read',
  'locks:write',
  'privacy:write',
  'events:read',
  'events:write',
  'recordings:read',
  'recordings:write',
  'export:write',
  'delete:write',
  'analysis:read',
  'shares:read',
  'shares:write',
  'settings:read',
  'settings:write',
  'sources:read',
  'sources:write',
  'cameras:read',
  'cameras:write',
] as const;

/** Every right that counts for the whole server, as area and level. */
export const SERVER_RIGHTS = [
  'sensors:read',
  'sensors:write',
  'rooms:write',
  'faces:read',
  'faces:write',
  'alerts:read',
  'alerts:write',
  'automations:read',
  'automations:write',
  'automations_run:write',
  'automations_web:write',
  'assistant:write',
  'assistant_settings:read',
  'assistant_settings:write',
  'system_notifications:read',
  'recording_settings:read',
  'recording_settings:write',
  'cast:write',
  'users:read',
  'users:write',
  'audit:read',
  'metrics:read',
  'logs:read',
  'logs:write',
  'training:read',
  'training:write',
  'mqtt:read',
  'mqtt:write',
  'instances:read',
  'instances:write',
  'plugins:read',
  'plugins:write',
  'updates:read',
  'updates:write',
  'workers:read',
  'workers:write',
  'remote:read',
  'remote:write',
  'streaming:read',
  'streaming:write',
  'backup:read',
  'backup:write',
  'system:read',
  'system:write',
  'plugins_install:write',
  'workers_pair:write',
  'backup_restore:write',
  'config:write',
  'terminal:write',
] as const;

/** A right that is given for single cameras. */
export type CameraRight = (typeof CAMERA_RIGHTS)[number];

/** A right that counts for the whole server. */
export type ServerRight = (typeof SERVER_RIGHTS)[number];

/** A right a user can have. */
export type AccessRight = CameraRight | ServerRight;

/**
 * The right a user needs to call a method of the plugin. A camera right also
 * needs `cameraArg` or `filters`, otherwise the method stays with administrators.
 */
export interface MethodAccess {
  /** The right a user needs. */
  right: AccessRight;
  /** Position of the argument with the camera ID. The host checks the right on that camera before the method runs. */
  cameraArg?: number;
  /** The method spans several cameras and leaves out what `callerAccess()` does not allow. The host only checks that the user has the right on one of them. */
  filters?: boolean;
  /** Names for the arguments the audit log keeps with the call, by position. An empty name leaves one out, a list is kept as its length. Never name a secret. */
  logArgs?: string[];
}

/**
 * What the user behind a call may do.
 *
 * @example
 * ```ts
 * async listClips(): Promise<Clip[]> {
 *   const access = this.api.callerAccess();
 *   return this.clips.filter((clip) => access.can('recordings:read', clip.cameraId));
 * }
 * ```
 */
export interface CallerAccess {
  /**
   * Reports whether the user has a right that counts for the whole server.
   *
   * @param right - The right to look up.
   *
   * @returns Whether the user has the right.
   */
  can(right: ServerRight): boolean;

  /**
   * Reports whether the user has a right on a camera.
   *
   * @param right - The camera right to look up.
   *
   * @param cameraId - The camera it is about.
   *
   * @returns Whether the user has the right.
   */
  can(right: CameraRight, cameraId: string): boolean;

  /**
   * Returns the cameras the user has a right on.
   *
   * @param right - The camera right to look up.
   *
   * @returns The camera IDs, or `'all'` when the right covers every camera.
   */
  cameras(right: CameraRight): 'all' | ReadonlySet<string>;
}
