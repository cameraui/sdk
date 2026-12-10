import { Severity } from '../plugin/notifier.js';
import { Sensor, SensorCategory, SensorType } from './base.js';
import { defineSensor, SensorDomain } from './meta.js';

import type { Observable } from '../observable/index.js';
import type { PropertyChangeOf, SensorLike, SensorOptions } from './base.js';

/** Lock states. */
export enum LockState {
  /** Locked. */
  Secured = 0,
  /** Unlocked. */
  Unsecured = 1,
  /** State cannot be determined, e.g. while a motorized lock is moving. */
  Unknown = 2,
  /** Something blocks the bolt, the lock is neither locked nor unlocked. */
  Jammed = 3,
}

/** Property names of a lock control. */
export enum LockProperty {
  /** The actual current state of the lock. */
  CurrentState = 'currentState',
  /** The desired target state (set by user, transitions to currentState). */
  TargetState = 'targetState',
}

/** Property values of a lock control. */
export interface LockControlProperties {
  [LockProperty.CurrentState]: LockState;
  [LockProperty.TargetState]: LockState;
}

/** Read-only proxy interface for a lock control. */
export interface LockControlLike extends SensorLike {
  readonly type: SensorType.Lock;
  readonly onPropertyChanged: Observable<PropertyChangeOf<LockControlProperties>>;

  getValue(property: LockProperty.CurrentState): LockState | undefined;
  getValue(property: LockProperty.TargetState): LockState | undefined;
  getValue(property: string): unknown;
}

/**
 * Lock control. Override `setTargetState()` to drive hardware and call
 * `await super.setTargetState(value)` once the hardware confirms. The base
 * implementation updates both `targetState` and `currentState` to the new value.
 *
 * For asymmetric flows (long-running unlock with intermediate state) override
 * `setTargetState` and write `currentState` separately when transitions complete.
 *
 * When the device refuses a command, throw from the override instead of calling
 * `super`: the write fails for whoever sent it and the state stays as it was.
 */
export class LockControl<TStorage extends object = Record<string, any>> extends Sensor<LockControlProperties, TStorage, string> {
  readonly type = SensorType.Lock;
  readonly category = SensorCategory.Control;

  constructor(name = 'Lock', options?: SensorOptions) {
    super(name, options);

    this._writeState({
      [LockProperty.CurrentState]: LockState.Secured,
      [LockProperty.TargetState]: LockState.Secured,
    });
  }

  /** The actual current state of the lock. */
  get currentState(): LockState {
    return this.props.currentState;
  }

  /** The desired target state (set by user, transitions to currentState). */
  get targetState(): LockState {
    return this.props.targetState;
  }

  /**
   * Set the target state. Override to drive hardware and call
   * `await super.setTargetState(value)` after success. The base implementation
   * syncs both `targetState` and `currentState` to the new value.
   *
   * @param value - Desired lock state from the {@link LockState} enum.
   *
   * @example
   * ```ts
   * import { LockState } from '@camera.ui/sdk';
   * await lock.setTargetState(LockState.Secured);
   * ```
   */
  async setTargetState(value: LockState): Promise<void> {
    this._writeState({
      [LockProperty.TargetState]: value,
      [LockProperty.CurrentState]: value,
    });
  }

  /**
   * Publish the actual lock state. Use it when the physical state diverges from the
   * requested target: motorized locks that take time to rotate (publish `Unknown`
   * while moving), or hardware reporting an out-of-band state change. Read-only from
   * cross-process consumers (`updateValue` ignores it).
   *
   * @param value - Current physical lock state from the {@link LockState} enum.
   *
   * @example
   * ```ts
   * import { LockState } from '@camera.ui/sdk';
   * lock.setCurrentState(LockState.Unknown);
   * ```
   */
  setCurrentState(value: LockState): void {
    this._writeState({ [LockProperty.CurrentState]: value });
  }

  /** @internal */
  protected override async _applyValue(property: string, value: unknown): Promise<void> {
    if ((property as LockProperty) === LockProperty.TargetState) {
      await this.setTargetState(value as LockState);
    }
  }
}

/** Registry metadata for {@link LockControl}. */
export const lockMeta = defineSensor({
  type: SensorType.Lock,
  category: SensorCategory.Control,
  assignmentKey: 'lock',
  multiProvider: true,
  isDetectionType: false,
  properties: {
    [LockProperty.CurrentState]: {
      type: 'enum',
      values: { secured: LockState.Secured, unsecured: LockState.Unsecured, unknown: LockState.Unknown, jammed: LockState.Jammed },
    },
    [LockProperty.TargetState]: {
      type: 'enum',
      values: { secured: LockState.Secured, unsecured: LockState.Unsecured },
      writable: true,
    },
  },
  shortcutable: true,
  cascadeTrigger: { property: LockProperty.CurrentState, values: [1], sustained: true },
  virtual: { properties: { [LockProperty.CurrentState]: 0, [LockProperty.TargetState]: 0 } },
  semantics: {
    domain: SensorDomain.Lock,
    stateProperty: LockProperty.CurrentState,
    commandProperty: LockProperty.TargetState,
    states: { locked: LockState.Secured, unlocked: LockState.Unsecured, jammed: LockState.Jammed },
  },
  notify: {
    states: [
      { property: LockProperty.CurrentState, value: LockState.Secured, state: 'locked', severity: Severity.Info },
      { property: LockProperty.CurrentState, value: LockState.Unsecured, state: 'unlocked', severity: Severity.Info },
      { property: LockProperty.CurrentState, value: LockState.Jammed, state: 'jammed', severity: Severity.Warn },
    ],
    defaultOn: true,
  },
});
