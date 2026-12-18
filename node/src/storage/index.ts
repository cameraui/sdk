/**
 * Plugin configuration type.
 * Generic wrapper for typed plugin configuration objects.
 */
export type PluginConfig<T = Record<string, any>> = T;

/** Available schema field types for configuration UI. */
export type JsonSchemaType = 'string' | 'number' | 'boolean' | 'array' | 'object' | 'button' | 'submit' | 'link';

/** Condition operator for conditional field visibility. */
export type SchemaConditionOperator = 'eq' | 'neq' | 'gt' | 'lt' | 'in' | 'nin';

/**
 * Condition that controls when a field is visible.
 * The field is shown only when the condition evaluates to true against
 * the current form values.
 *
 * Combine multiple conditions on a field via an array: all must pass
 * (logical AND).
 *
 * @example
 * ```typescript
 * // Show 'apiKey' only when 'authMode' equals 'token':
 * { key: 'apiKey', type: 'string', title: 'API Key', description: '',
 *   condition: { key: 'authMode', value: 'token' } }
 *
 * // Show 'port' only when 'protocol' is one of the listed values:
 * condition: { key: 'protocol', operator: 'in', value: ['http', 'https'] }
 * ```
 */
export interface SchemaCondition {
  /** Key of another field whose value drives visibility. */
  key: string;
  /** Expected value: a single value, or an array for `'in'` / `'nin'`. */
  value: any;
  /** Comparison operator (default: `'eq'`). */
  operator?: SchemaConditionOperator;
}

/**
 * Base schema interface for all schema types.
 * Contains common fields like type, key, title, description.
 */
export interface JsonFactorySchema {
  /** Field type. */
  type: JsonSchemaType;
  /** Unique field identifier. */
  key: string;
  /** Display title. */
  title: string;
  /** Field description/help text. */
  description: string;
  /** Optional group name for organizing fields. */
  group?: string;
}

/**
 * Base schema without callbacks, used for nested schemas.
 * Extends factory schema with common display options.
 */
export interface JsonBaseSchemaWithoutCallbacks<T extends string | string[] | number | number[] | boolean | boolean[] = any> extends JsonFactorySchema {
  /** Hide field from UI. */
  hidden?: boolean;
  /** Mark field as required. */
  required?: boolean;
  /** Make field read-only. */
  readonly?: boolean;
  /** Placeholder text for empty fields. */
  placeholder?: string;
  /** Default value when not set. */
  defaultValue?: T;
  /** Condition for conditional field visibility. Array = all must be true (AND). */
  condition?: SchemaCondition | SchemaCondition[];
}

/**
 * Base schema with callbacks, the full schema interface.
 * Adds storage and callback options for dynamic behavior.
 *
 * @example
 * ```typescript
 * // Persisted number with onSet hook for live re-config:
 * { type: 'number', key: 'pollSec', title: 'Poll (seconds)', description: '',
 *   defaultValue: 30, minimum: 5, maximum: 300, step: 5, store: true,
 *   onSet: async (newValue, oldValue) => this.reschedule(newValue) }
 *
 * // Action button (no value stored, just fires on click):
 * { type: 'button', key: 'reset', title: 'Reset to defaults', description: '',
 *   color: 'danger', onSet: async () => this.resetDefaults() }
 * ```
 */
export interface JsonBaseSchema<T extends string | string[] | number | number[] | boolean | boolean[] = any> extends JsonBaseSchemaWithoutCallbacks<T> {
  /** Whether to persist this field to storage. */
  store?: boolean;
  /** Callback after a write. `setValue` fires it whether or not the value changed; `setConfig` fires it only for keys that changed. */
  onSet?: (newValue: any, oldValue: any) => Promise<void>;
  /** Callback to get computed value. */
  onGet?: () => Promise<any>;
}

/**
 * String-specific schema options.
 *
 * Use `format` to render the value with a specialized UI control:
 * - `'date-time'`: ISO 8601 date+time picker.
 * - `'date'`: date-only picker.
 * - `'time'`: time-only picker.
 * - `'email'`: email input with format validation.
 * - `'uuid'`: UUID input with format validation.
 * - `'ipv4'`: IPv4 address input.
 * - `'ipv6'`: IPv6 address input.
 * - `'password'`: masked input that hides characters.
 * - `'textarea'`: multi-line text area for longer free text.
 * - `'qrCode'`: value is rendered as a QR code (read-only display).
 * - `'image'`: value is a data URL or path; rendered as a thumbnail.
 */
export interface JsonStringSchema {
  /** Schema type discriminator. */
  type: 'string';
  /** String format for validation/display. See type docs for behavior per format. */
  format?: 'date-time' | 'date' | 'time' | 'email' | 'uuid' | 'ipv4' | 'ipv6' | 'password' | 'textarea' | 'qrCode' | 'image';
  /** Minimum string length (inclusive). */
  minLength?: number;
  /** Maximum string length (inclusive). */
  maxLength?: number;
}

/** Number-specific schema options. */
export interface JsonNumberSchema {
  /** Schema type discriminator. */
  type: 'number';
  /** Minimum value. */
  minimum?: number;
  /** Maximum value. */
  maximum?: number;
  /** Step increment for number input. */
  step?: number;
}

/** Boolean-specific schema options. */
export interface JsonBooleanSchema {
  /** Schema type discriminator. */
  type: 'boolean';
}

/** Enum/select schema options. */
export interface JsonEnumSchema {
  /** Schema type discriminator. */
  type: 'string';
  /** Available options. */
  enum: string[];
  /** Display labels per enum value; values without a label show the raw value. */
  enumLabels?: Record<string, string>;
  /** Description per enum value, shown after `description` while that value is selected (single selection only). */
  enumDescriptions?: Record<string, string>;
  /** Allow multiple selection. */
  multiple?: boolean;
  /** Minimum number of selected values (multiple only). */
  minItems?: number;
}

/** Array schema options. */
export interface JsonArraySchema {
  /** Schema type discriminator. */
  type: 'array';
  /** Whether array items are expanded by default. */
  opened?: boolean;
  /** Minimum number of entries. */
  minItems?: number;
  /** Schema for array items. */
  items: Omit<JsonSchemaWithoutCallbacks, 'key'>;
}

/**
 * Object schema options.
 * The value is a plain object; each property is its own keyed sub-field.
 * As array items this yields structured lists, e.g. `[{ name, cameras }]`.
 */
export interface JsonObjectSchema {
  /** Schema type discriminator. */
  type: 'object';
  /** Sub-fields of the object value. */
  properties: JsonSchemaWithoutCallbacks[];
}

/** Complete string schema with callbacks. */
export interface JsonSchemaString extends JsonBaseSchema<string>, JsonStringSchema {
  type: 'string';
}

/** String schema without callbacks (for nested use). */
export interface JsonSchemaStringWithoutCallbacks extends JsonBaseSchemaWithoutCallbacks<string>, JsonStringSchema {
  type: 'string';
}

/** Complete number schema with callbacks. */
export interface JsonSchemaNumber extends JsonBaseSchema<number>, JsonNumberSchema {
  type: 'number';
}

/** Number schema without callbacks (for nested use). */
export interface JsonSchemaNumberWithoutCallbacks extends JsonBaseSchemaWithoutCallbacks<number>, JsonNumberSchema {
  type: 'number';
}

/** Complete boolean schema with callbacks. */
export interface JsonSchemaBoolean extends JsonBaseSchema<boolean>, JsonBooleanSchema {
  type: 'boolean';
}

/** Boolean schema without callbacks (for nested use). */
export interface JsonSchemaBooleanWithoutCallbacks extends JsonBaseSchemaWithoutCallbacks<boolean>, JsonBooleanSchema {
  type: 'boolean';
}

/** Complete enum schema with callbacks. */
export interface JsonSchemaEnum extends JsonBaseSchema<string | string[]>, JsonEnumSchema {
  type: 'string';
}

/** Enum schema without callbacks (for nested use). */
export interface JsonSchemaEnumWithoutCallbacks extends JsonBaseSchemaWithoutCallbacks<string | string[]>, JsonEnumSchema {
  type: 'string';
}

/** Complete array schema with callbacks. */
export interface JsonSchemaArray extends JsonBaseSchema<string[] | number[] | boolean[]>, JsonArraySchema {
  type: 'array';
}

/** Array schema without callbacks (for nested use). */
export interface JsonSchemaArrayWithoutCallbacks extends JsonBaseSchemaWithoutCallbacks<string[] | number[] | boolean[]>, JsonArraySchema {
  type: 'array';
}

/** Complete object schema with callbacks. */
export interface JsonSchemaObject extends JsonBaseSchema<any>, JsonObjectSchema {
  type: 'object';
}

/** Object schema without callbacks (for nested use). */
export interface JsonSchemaObjectWithoutCallbacks extends JsonBaseSchemaWithoutCallbacks<any>, JsonObjectSchema {
  type: 'object';
}

/** Button schema: triggers an action without storing a value. */
export interface JsonSchemaButton extends JsonFactorySchema {
  /** Schema type discriminator. */
  type: 'button';
  /** Button color variant. */
  color?: 'success' | 'info' | 'warn' | 'danger';
  /** Click handler. */
  onSet: () => Promise<void>;
}

/** Submit button schema: submits form data and can return an updated schema. */
export interface JsonSchemaSubmit extends JsonFactorySchema {
  /** Schema type discriminator. */
  type: 'submit';
  /** Button color variant. */
  color?: 'success' | 'info' | 'warn' | 'danger';
  /** Submit handler; receives form values, can return toast/schema updates. */
  onClick: (value: any) => Promise<FormSubmitResponse | void>;
}

/**
 * Link schema: opens a page and stores no value.
 *
 * An `http(s)` address opens in a new tab, a path such as
 * `/settings/recordings` opens that page of camera.ui. Other addresses are
 * not opened.
 *
 * @example
 * ```typescript
 * { type: 'link', key: 'account', title: 'Manage account', description: 'Opens the account page of the service',
 *   url: 'https://example.com/account' }
 * ```
 */
export interface JsonSchemaLink extends JsonFactorySchema {
  /** Schema type discriminator. */
  type: 'link';
  /** `http(s)` address, or a camera.ui path starting with `/`. */
  url: string;
}

/**
 * Union of every top-level schema type (with callbacks).
 *
 * Use this when defining the schemas you pass to `defineSchemas`,
 * `addSchema`, or `changeSchema`. Each entry describes one configurable
 * field rendered in the UI; the discriminator is the `type` property.
 */
export type JsonSchema =
  JsonSchemaString | JsonSchemaNumber | JsonSchemaBoolean | JsonSchemaEnum | JsonSchemaArray | JsonSchemaObject | JsonSchemaButton | JsonSchemaSubmit | JsonSchemaLink;

/**
 * Schema variant without the `key` field.
 * Used when the key is provided externally (e.g. as an object property).
 */
export type JsonSchemaWithoutKey = Omit<JsonSchema, 'key'>;

/**
 * Union type of schemas without callbacks.
 * Use this for nested schemas (e.g., array items).
 */
export type JsonSchemaWithoutCallbacks =
  | JsonSchemaStringWithoutCallbacks
  | JsonSchemaNumberWithoutCallbacks
  | JsonSchemaBooleanWithoutCallbacks
  | JsonSchemaEnumWithoutCallbacks
  | JsonSchemaArrayWithoutCallbacks
  | JsonSchemaObjectWithoutCallbacks;

/**
 * Toast notification message.
 *
 * Returned from a submit handler (`JsonSchemaSubmit.onClick`) inside a
 * `FormSubmitResponse` to surface a transient banner in the UI, for example
 * to confirm that a credential check succeeded or failed.
 */
export interface ToastMessage {
  /** Severity, controls the icon and color of the banner. */
  type: 'info' | 'success' | 'warning' | 'error';
  /** Human-readable message text. */
  message: string;
}

/** Form submit input data. */
export interface FormSubmitSchema {
  /** Form configuration values. */
  config: Record<string, any>;
}

/**
 * Form submit response, returned by `JsonSchemaSubmit.onClick`.
 *
 * Used to react to a user-triggered submit (e.g. "Test connection",
 * "Pair device") with optional UI feedback. Any field may be set:
 * - `toast` shows a transient banner.
 * - `schema` replaces the current form schema, useful for multi-step
 *   flows where the next step depends on the submitted values.
 * - `open` opens a page, for example a sign-in page the handler just built.
 */
export interface FormSubmitResponse {
  /** Optional toast banner to display after the submit completes. */
  toast?: ToastMessage;
  /** Optional updated schema definitions (full replacement of fields). */
  schema?: JsonSchemaWithoutCallbacks[];
  /** Optional page to open, an `http(s)` address or a camera.ui path, same rules as `JsonSchemaLink.url`. */
  open?: string;
}

/**
 * Schema configuration bundle.
 * Contains both schema definitions and current values.
 */
export interface SchemaConfig {
  /** Schema definitions. */
  schema: JsonSchema[];
  /** Current configuration values. */
  config: Record<string, any>;
}

/**
 * Device storage interface for plugin/camera configuration.
 *
 * Provides methods to read/write configuration values and manage schemas.
 * Each plugin and camera can have its own storage instance.
 *
 * @example
 * ```typescript
 * this.storage.defineSchemas([
 *   { type: 'string', key: 'username', title: 'Username', description: 'Account username', store: true },
 *   { type: 'string', key: 'password', title: 'Password', description: 'Account password', format: 'password', store: true },
 * ]);
 *
 * // Get a value with default
 * const threshold = await storage.getValue('motionThreshold', 50);
 *
 * // Set a value
 * await storage.setValue('motionThreshold', 75);
 * ```
 */
export interface DeviceStorage<T extends Record<string, any> = Record<string, any>> {
  /** Current schema definitions. */
  schemas: JsonSchema[];
  /** Current configuration values. */
  values: T;

  /**
   * Get a configuration value.
   *
   * If the schema declares an `onGet` callback, its result is returned as-is,
   * with no fallback. Otherwise resolves in order: the stored value, then the
   * schema default, then the provided default.
   *
   * @param key - Configuration key
   *
   * @returns Value or undefined
   */
  getValue<U = string>(key: string): Promise<U | undefined>;

  /**
   * Get a configuration value with default.
   *
   * @param key - Configuration key
   *
   * @param defaultValue - Default if not set
   *
   * @returns Value or default
   */
  getValue<U = string>(key: string, defaultValue: U): Promise<U>;

  /**
   * Set a configuration value.
   *
   * Takes effect only if a schema exists for the key. Passing `null` or
   * `undefined` deletes the key: it reads as never-set again and the schema
   * default applies. For a field whose schema opts into storage (`store: true`)
   * the value is durably persisted before the returned promise resolves; the
   * schema's `onSet` fires afterwards.
   *
   * @param key - Configuration key
   *
   * @param newValue - New value to set, or `null`/`undefined` to delete the key
   */
  setValue<U = string>(key: string, newValue: U): Promise<void>;

  /**
   * Submit a value (for submit-type schemas).
   *
   * @param key - Schema key
   *
   * @param newValue - Submitted value
   *
   * @returns Optional response with toast/schema updates
   */
  submitValue(key: string, newValue: any): Promise<FormSubmitResponse | void>;

  /**
   * Check if a configuration value exists.
   *
   * @param key - Configuration key
   */
  hasValue(key: string): boolean;

  /**
   * Get the schema definitions and the values they own.
   *
   * Internal values written with `setInternalValue` are left out, read them with `getValue`.
   *
   * @returns Schema definitions and their current values
   */
  getConfig(): Promise<SchemaConfig>;

  /**
   * Merge configuration values into the current config.
   *
   * Only keys present in `newConfig` are updated (not a full replace); arrays
   * are replaced, not merged. Keys without a schema are ignored. Values are
   * durably persisted before the returned promise resolves; `onSet` fires for
   * each key whose value actually changed.
   *
   * @param newConfig - Configuration values to merge in
   */
  setConfig(newConfig: T): Promise<void>;

  /**
   * Define all schemas for this storage.
   *
   * @param schemas - Array of schema definitions
   */
  defineSchemas(schemas: JsonSchema[]): void;

  /**
   * Add a new schema field.
   *
   * @param schema - Schema definition to add
   */
  addSchema(schema: JsonSchema): Promise<void>;

  /**
   * Remove a schema field.
   *
   * The field's stored value is deleted along with the schema; the removal
   * is durably persisted when the returned promise resolves.
   *
   * @param key - Schema key to remove
   */
  removeSchema(key: string): Promise<void>;

  /**
   * Replace an existing schema field with a full schema.
   *
   * The whole schema is replaced, individual fields are not merged. It is a
   * no-op when no schema with that key is registered (use {@link addSchema} to
   * add a new field). The passed key always wins.
   *
   * @param key - Schema key to replace
   *
   * @param newSchema - Full schema definition that replaces the current one
   */
  changeSchema(key: string, newSchema: JsonSchema): Promise<void>;

  /**
   * Get a schema definition by key.
   *
   * @param key - Schema key
   *
   * @returns Schema or undefined
   */
  getSchema(key: string): JsonSchema | undefined;

  /**
   * Check if a schema exists.
   *
   * @param key - Schema key
   */
  hasSchema(key: string): boolean;

  /**
   * Set an internal value without a schema and persist it.
   *
   * Internal values stay out of `getConfig` and can only be written by the plugin itself.
   * When the returned promise resolves, the value is durably persisted.
   * Passing `null` or `undefined` deletes the key; it reads as never-set again.
   *
   * @param key - Internal key (typically prefixed with '_')
   *
   * @param value - Value to set, or `null`/`undefined` to delete the key
   */
  setInternalValue(key: string, value: unknown): Promise<void>;

  /**
   * Set an internal value and write it to disk before returning.
   *
   * For callbacks that must not return before the value is safe, such as the
   * synchronous storage hook of a library. The write blocks the event loop, so
   * use `setInternalValue` everywhere else. Once the call returns, the value
   * survives a crash of the plugin. Passing `null` or `undefined` deletes the key.
   *
   * @param key - Internal key (typically prefixed with '_')
   *
   * @param value - Value to set, or `null`/`undefined` to delete the key
   */
  setInternalValueSync(key: string, value: unknown): void;

  /**
   * Persist all changes to storage.
   *
   * When the returned promise resolves, all values are durably persisted.
   */
  save(): Promise<void>;
}
