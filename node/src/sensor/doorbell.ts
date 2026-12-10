import { Severity } from '../plugin/notifier.js';
import { Sensor, SensorType, SensorCategory } from './base.js';
import { defineSensor, SensorDomain } from './meta.js';

import type { Observable } from '../observable/index.js';
import type { PropertyChangeOf, SensorLike, SensorOptions } from './base.js';

/** Property names of a doorbell trigger. */
export enum DoorbellProperty {
  /** Whether the doorbell is currently ringing. */
  Ring = 'ring',
}

/** Property values of a doorbell trigger. */
export interface DoorbellTriggerProperties {
  [DoorbellProperty.Ring]: boolean;
}

/** Read-only proxy interface for a doorbell trigger. */
export interface DoorbellTriggerLike extends SensorLike {
  readonly type: SensorType.Doorbell;
  readonly onPropertyChanged: Observable<PropertyChangeOf<DoorbellTriggerProperties>>;

  getValue(property: DoorbellProperty.Ring): boolean | undefined;
  getValue(property: string): unknown;
}

/** Auto-reset duration after `trigger()` is called (ms). */
export const RING_AUTO_RESET_MS = 2000;

/**
 * Doorbell trigger sensor.
 *
 * Plugin authors call `trigger()` to fire a doorbell event. The `ring` property
 * is set to true and automatically reset to false after a short delay
 * ({@link RING_AUTO_RESET_MS}). Calling `trigger()` again while still ringing
 * resets the timer (extends the ring phase).
 *
 * When the device refuses a command, throw from the override instead of calling
 * `super`: the write fails for whoever sent it and the state stays as it was.
 */
export class DoorbellTrigger<TStorage extends object = Record<string, any>> extends Sensor<DoorbellTriggerProperties, TStorage> {
  readonly type = SensorType.Doorbell;
  readonly category = SensorCategory.Trigger;

  private _ringResetTimer?: ReturnType<typeof setTimeout>;

  constructor(name = 'Doorbell', options?: SensorOptions) {
    super(name, options);

    this._writeState({ [DoorbellProperty.Ring]: false });
  }

  /** Whether the doorbell is currently ringing. */
  get ring(): boolean {
    return this.props.ring;
  }

  /**
   * Trigger a doorbell ring. Sets `ring = true` and auto-resets after a
   * short delay. Re-triggering while still ringing extends the ring phase.
   *
   * @example
   * ```ts
   * doorbell.trigger();
   * ```
   */
  trigger(): void {
    if (this._ringResetTimer) {
      clearTimeout(this._ringResetTimer);
    }
    this._writeState({ [DoorbellProperty.Ring]: true });
    this._ringResetTimer = setTimeout(() => {
      this._ringResetTimer = undefined;
      this._writeState({ [DoorbellProperty.Ring]: false });
    }, RING_AUTO_RESET_MS);
  }

  /** @internal */
  protected override _applyValue(property: string, value: unknown): void {
    // ring=false is ignored, the auto-reset timer owns the off transition
    if ((property as DoorbellProperty) === DoorbellProperty.Ring && value) {
      this.trigger();
    }
  }

  override _cleanup(): void {
    if (this._ringResetTimer) {
      clearTimeout(this._ringResetTimer);
      this._ringResetTimer = undefined;
    }
    super._cleanup();
  }
}

/** Registry metadata for {@link DoorbellTrigger}. */
export const doorbellMeta = defineSensor({
  type: SensorType.Doorbell,
  category: SensorCategory.Trigger,
  assignmentKey: 'doorbell',
  multiProvider: true,
  isDetectionType: false,
  properties: {
    [DoorbellProperty.Ring]: { type: 'boolean', writable: true },
  },
  shortcutable: true,
  cascadeTrigger: { property: DoorbellProperty.Ring, values: [true], sustained: false },
  virtual: { properties: { [DoorbellProperty.Ring]: false } },
  semantics: {
    domain: SensorDomain.Binary,
    stateProperty: DoorbellProperty.Ring,
    commandProperty: DoorbellProperty.Ring,
    icon: 'mdi:doorbell',
  },
  notify: { states: [{ property: DoorbellProperty.Ring, value: true, state: 'ring', severity: Severity.Critical }], defaultOn: true },
});
