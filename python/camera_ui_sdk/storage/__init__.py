from __future__ import annotations

from collections.abc import Awaitable, Callable, Coroutine, Mapping
from typing import (
    Any,
    Generic,
    Literal,
    Protocol,
    Required,
    TypedDict,
    TypeVar,
    overload,
    runtime_checkable,
)

from typing_extensions import TypeVar as ExtTypeVar

PluginConfig = dict[str, Any]
"""Plugin configuration type."""

OnSetCallback = (
    Callable[[Any, Any], None | Any]
    | Callable[[Any, Any], Awaitable[None | Any]]
    | Callable[[Any, Any], Coroutine[Any, Any, None | Any]]
)
"""Callback type for onSet handlers."""

OnGetCallback = (
    Callable[[], None | Any]
    | Callable[[], Awaitable[None | Any]]
    | Callable[[], Coroutine[Any, Any, None | Any]]
)
"""Callback type for onGet handlers."""

JsonSchemaType = Literal["string", "number", "boolean", "array", "object", "button", "submit", "link"]
"""Available schema field types for configuration UI."""

StringFormat = Literal[
    "date-time", "date", "time", "email", "uuid", "ipv4", "ipv6", "password", "textarea", "qrCode", "image"
]
"""String format types for validation/display.

Used on string-typed schemas to render a specialized UI control:

- ``date-time``: ISO 8601 date+time picker.
- ``date``: date-only picker.
- ``time``: time-only picker.
- ``email``: email input with format validation.
- ``uuid``: UUID input with format validation.
- ``ipv4``: IPv4 address input.
- ``ipv6``: IPv6 address input.
- ``password``: masked input that hides characters.
- ``textarea``: multi-line text area for longer free text.
- ``qrCode``: value is rendered as a QR code (read-only display).
- ``image``: value is a data URL or path; rendered as a thumbnail.
"""

ButtonColor = Literal["success", "info", "warn", "danger"]
"""Button color variants."""

SchemaConditionOperator = Literal["eq", "neq", "gt", "lt", "in", "nin"]
"""Comparison operators for conditional field visibility."""


class SchemaCondition(TypedDict, total=False):
    """
    Condition that controls when a field is visible.
    The field is shown only when the condition evaluates to true against
    the current form values.

    Combine multiple conditions on a field via a list: all must pass
    (logical AND).

    Example:
        Show ``apiKey`` only when ``authMode`` equals ``token``::

            {
                "key": "apiKey",
                "type": "string",
                "title": "API Key",
                "description": "",
                "condition": {"key": "authMode", "value": "token"},
            }

        Show ``port`` only when ``protocol`` is one of the listed values::

            {"key": "protocol", "operator": "in", "value": ["http", "https"]}
    """

    key: Required[str]
    """Key of another field whose value drives visibility."""

    value: Required[Any]
    """Expected value: a single value, or a list for ``in`` / ``nin``."""

    operator: SchemaConditionOperator
    """Comparison operator (default: ``eq``)."""


T = TypeVar(
    "T",
    str,
    int,
    float,
    bool,
    list[str],
    list[int],
    list[float],
    list[bool],
    str | list[str],
)
"""Generic type variable for schema default values."""

V1 = ExtTypeVar("V1", default=str)
"""TypeVar for generic getValue return type."""

V2 = ExtTypeVar("V2", bound=Mapping[str, Any], default=dict[str, Any])
"""TypeVar for generic storage values type. Compatible with TypedDict."""


class JsonFactorySchema(TypedDict):
    """
    Base schema interface for all schema types.
    Contains common fields like type, key, title, description.
    """

    type: JsonSchemaType
    """Field type."""

    key: str
    """Unique field identifier."""

    title: str
    """Display title."""

    description: str
    """Field description/help text."""


class JsonBaseSchemaWithoutCallbacks(JsonFactorySchema, Generic[T], total=False):
    """
    Base schema without callbacks, used for nested schemas.
    Extends factory schema with common display options.
    """

    group: str
    """Optional group name for organizing fields."""

    hidden: bool
    """Hide field from UI."""

    required: bool
    """Mark field as required."""

    readonly: bool
    """Make field read-only."""

    placeholder: str
    """Placeholder text for empty fields."""

    defaultValue: T
    """Default value when not set."""

    condition: SchemaCondition | list[SchemaCondition]
    """Condition for conditional field visibility. List = all must be true (AND)."""


class JsonBaseSchema(JsonBaseSchemaWithoutCallbacks[T], Generic[T], total=False):
    """
    Base schema with callbacks, the full schema interface.
    Adds storage and callback options for dynamic behavior.
    """

    store: bool
    """Whether to persist this field to storage."""

    onSet: OnSetCallback
    """Called after ``setValue`` writes the key, changed or not. ``setConfig``
    calls it only for keys that changed. Receives (new_value, old_value)."""

    onGet: OnGetCallback
    """Callback to get computed value."""


class JsonStringSchema(TypedDict, total=False):
    """String-specific schema options."""

    type: Literal["string"]
    """Schema type discriminator."""

    format: StringFormat
    """String format for validation/display. See ``StringFormat`` for behavior per format."""

    minLength: int
    """Minimum string length (inclusive)."""

    maxLength: int
    """Maximum string length (inclusive)."""


class JsonNumberSchema(TypedDict, total=False):
    """Number-specific schema options."""

    type: Literal["number"]
    """Schema type discriminator."""

    minimum: int | float
    """Minimum value."""

    maximum: int | float
    """Maximum value."""

    step: int | float
    """Step increment for number input."""


class JsonBooleanSchema(TypedDict):
    """Boolean-specific schema options."""

    type: Literal["boolean"]
    """Schema type discriminator."""


class JsonEnumSchema(TypedDict, total=False):
    """Enum/select schema options."""

    type: Literal["string"]
    """Schema type discriminator."""

    enum: list[str]
    """Available options."""

    enumLabels: dict[str, str]
    """Display labels per enum value; values without a label show the raw value."""

    enumDescriptions: dict[str, str]
    """Description per enum value, shown after ``description`` while that value is selected (single selection only)."""

    multiple: bool
    """Allow multiple selection."""

    minItems: int
    """Minimum number of selected values (multiple only)."""


class JsonArraySchema(TypedDict, total=False):
    """Array schema options."""

    type: Literal["array"]
    """Schema type discriminator."""

    opened: bool
    """Whether array items are expanded by default."""

    minItems: int
    """Minimum number of entries."""

    items: JsonSchemaWithoutCallbacks
    """Schema for array items."""


class JsonObjectSchema(TypedDict, total=False):
    """Object schema options.

    The value is a plain dict; each property is its own keyed sub-field.
    As array items this yields structured lists, e.g. ``[{"name", "cameras"}]``.
    """

    type: Literal["object"]
    """Schema type discriminator."""

    properties: list[JsonSchemaWithoutCallbacks]
    """Sub-fields of the object value."""


class JsonSchemaString(JsonBaseSchema[str], total=False):
    """Complete string schema with callbacks."""

    type: Required[Literal["string"]]  # type: ignore[misc]

    format: StringFormat
    """String format for validation/display. See ``StringFormat`` for behavior per format."""

    minLength: int
    """Minimum string length (inclusive)."""

    maxLength: int
    """Maximum string length (inclusive)."""


class JsonSchemaStringWithoutCallbacks(JsonBaseSchemaWithoutCallbacks[str], total=False):
    """String schema without callbacks (for nested use)."""

    type: Required[Literal["string"]]  # type: ignore[misc]

    format: StringFormat

    minLength: int

    maxLength: int


class JsonSchemaNumber(JsonBaseSchema[int | float], total=False):
    """Complete number schema with callbacks."""

    type: Required[Literal["number"]]  # type: ignore[misc]

    minimum: int | float

    maximum: int | float

    step: int | float


class JsonSchemaNumberWithoutCallbacks(JsonBaseSchemaWithoutCallbacks[int | float], total=False):
    """Number schema without callbacks (for nested use)."""

    type: Required[Literal["number"]]  # type: ignore[misc]

    minimum: int | float

    maximum: int | float

    step: int | float


class JsonSchemaBoolean(JsonBaseSchema[bool], total=False):
    """Complete boolean schema with callbacks."""

    type: Required[Literal["boolean"]]  # type: ignore[misc]


class JsonSchemaBooleanWithoutCallbacks(JsonBaseSchemaWithoutCallbacks[bool], total=False):
    """Boolean schema without callbacks (for nested use)."""

    type: Required[Literal["boolean"]]  # type: ignore[misc]


class JsonSchemaEnum(JsonBaseSchema[str | list[str]], total=False):
    """Complete enum schema with callbacks."""

    type: Required[Literal["string"]]  # type: ignore[misc]

    enum: Required[list[str]]

    enumLabels: dict[str, str]

    enumDescriptions: dict[str, str]

    multiple: bool

    minItems: int


class JsonSchemaEnumWithoutCallbacks(JsonBaseSchemaWithoutCallbacks[str | list[str]], total=False):
    """Enum schema without callbacks (for nested use)."""

    type: Required[Literal["string"]]  # type: ignore[misc]

    enum: Required[list[str]]

    enumLabels: dict[str, str]

    enumDescriptions: dict[str, str]

    multiple: bool

    minItems: int


class JsonSchemaArray(JsonBaseSchema[list[str] | list[int] | list[float] | list[bool]], total=False):  # pyright: ignore[reportInvalidTypeArguments]
    """Complete array schema with callbacks."""

    type: Required[Literal["array"]]  # type: ignore[misc]

    opened: bool

    minItems: int

    items: JsonSchemaWithoutCallbacks


class JsonSchemaArrayWithoutCallbacks(
    JsonBaseSchemaWithoutCallbacks[list[str] | list[int] | list[float] | list[bool]],  # pyright: ignore[reportInvalidTypeArguments]
    total=False,
):
    """Array schema without callbacks (for nested use)."""

    type: Required[Literal["array"]]  # type: ignore[misc]

    opened: bool

    minItems: int

    items: JsonSchemaWithoutCallbacks


class JsonSchemaObject(JsonBaseSchema[dict[str, Any]], total=False):  # pyright: ignore[reportInvalidTypeArguments]
    """Complete object schema with callbacks."""

    type: Required[Literal["object"]]  # type: ignore[misc]

    properties: Required[list[JsonSchemaWithoutCallbacks]]


class JsonSchemaObjectWithoutCallbacks(
    JsonBaseSchemaWithoutCallbacks[dict[str, Any]],  # pyright: ignore[reportInvalidTypeArguments]
    total=False,
):
    """Object schema without callbacks (for nested use)."""

    type: Required[Literal["object"]]  # type: ignore[misc]

    properties: Required[list[JsonSchemaWithoutCallbacks]]


class JsonSchemaButton(TypedDict, total=False):
    """Button schema: triggers an action without storing a value."""

    type: Required[Literal["button"]]
    """Schema type discriminator."""

    key: Required[str]
    """Unique field identifier."""

    title: Required[str]
    """Display title."""

    description: Required[str]
    """Field description/help text."""

    onSet: Callable[[], Awaitable[None]] | Callable[[], None]
    """Click handler."""

    group: str
    """Optional group name for organizing fields."""

    color: ButtonColor
    """Button color variant."""


class JsonSchemaSubmit(TypedDict, total=False):
    """Submit button schema: submits form data and can return an updated schema."""

    type: Required[Literal["submit"]]
    """Schema type discriminator."""

    key: Required[str]
    """Unique field identifier."""

    title: Required[str]
    """Display title."""

    description: Required[str]
    """Field description/help text."""

    onClick: Required[Callable[[Any], Awaitable[FormSubmitResponse | None]]]
    """Submit handler; receives form values, can return toast/schema updates."""

    group: str
    """Optional group name for organizing fields."""

    color: ButtonColor
    """Button color variant."""


class JsonSchemaLink(TypedDict, total=False):
    """
    Link schema: opens a page and stores no value.

    An ``http(s)`` address opens in a new tab, a path such as
    ``/settings/recordings`` opens that page of camera.ui. Other addresses are
    not opened.

    Example:
        ```python
        {
            "type": "link",
            "key": "account",
            "title": "Manage account",
            "description": "Opens the account page of the service",
            "url": "https://example.com/account",
        }
        ```
    """

    type: Required[Literal["link"]]
    """Schema type discriminator."""

    key: Required[str]
    """Unique field identifier."""

    title: Required[str]
    """Display title."""

    description: Required[str]
    """Field description/help text."""

    url: Required[str]
    """``http(s)`` address, or a camera.ui path starting with ``/``."""

    group: str
    """Optional group name for organizing fields."""


JsonSchema = (
    JsonSchemaString
    | JsonSchemaNumber
    | JsonSchemaBoolean
    | JsonSchemaEnum
    | JsonSchemaArray
    | JsonSchemaObject
    | JsonSchemaButton
    | JsonSchemaSubmit
    | JsonSchemaLink
)
"""Union of every top-level schema type (with callbacks).

Use this when defining the schemas you pass to ``defineSchemas``,
``addSchema``, or ``changeSchema``. Each entry describes one configurable
field rendered in the UI; the discriminator is the ``type`` property.
"""

JsonSchemaWithoutKey = (
    JsonSchemaString
    | JsonSchemaNumber
    | JsonSchemaBoolean
    | JsonSchemaEnum
    | JsonSchemaArray
    | JsonSchemaObject
    | JsonSchemaButton
    | JsonSchemaSubmit
    | JsonSchemaLink
)
"""Schema accepted where the key is supplied externally, e.g. as a dict property."""

JsonSchemaWithoutCallbacks = (
    JsonSchemaStringWithoutCallbacks
    | JsonSchemaNumberWithoutCallbacks
    | JsonSchemaBooleanWithoutCallbacks
    | JsonSchemaEnumWithoutCallbacks
    | JsonSchemaArrayWithoutCallbacks
    | JsonSchemaObjectWithoutCallbacks
)
"""Union type of schemas without callbacks. Use this for nested schemas (e.g., array items)."""


class ToastMessage(TypedDict):
    """
    Toast notification message.

    Returned from a submit handler (``JsonSchemaSubmit.onClick``) inside a
    ``FormSubmitResponse`` to surface a transient banner in the UI, for example
    to confirm that a credential check succeeded or failed.
    """

    type: Literal["info", "success", "warning", "error"]
    """Severity, controls the icon and color of the banner."""

    message: str
    """Human-readable message text."""


class FormSubmitSchema(TypedDict):
    """Form submit input data."""

    config: dict[str, Any]
    """Form configuration values."""


class FormSubmitResponse(TypedDict, total=False):
    """
    Form submit response, returned by ``JsonSchemaSubmit.onClick``.

    Used to react to a user-triggered submit (e.g. "Test connection",
    "Pair device") with optional UI feedback. Any field may be set:

    - ``toast`` shows a transient banner.
    - ``schema`` replaces the current form schema, useful for multi-step
      flows where the next step depends on the submitted values.
    - ``open`` opens a page, for example a sign-in page the handler just built.
    """

    toast: ToastMessage
    """Optional toast banner to display after the submit completes."""

    schema: list[JsonSchemaWithoutCallbacks]
    """Optional updated schema definitions (full replacement of fields)."""

    open: str
    """Optional page to open, an ``http(s)`` address or a camera.ui path, same rules as ``JsonSchemaLink.url``."""


class SchemaConfig(TypedDict):
    """
    Schema configuration bundle.
    Contains both schema definitions and current values.
    """

    schema: list[JsonSchema]
    """Schema definitions."""

    config: dict[str, Any]
    """Current configuration values."""


@runtime_checkable
class DeviceStorage(Protocol, Generic[V2]):
    """
    Device storage interface for plugin/camera configuration.

    Provides methods to read/write configuration values and manage schemas.
    Each plugin and camera can have its own storage instance.

    Example:
        ```python
        # Get a value with default
        threshold = await storage.getValue("motionThreshold", 50)

        # Set a value
        await storage.setValue("motionThreshold", 75)

        # Add a new schema field
        await storage.addSchema(
            {
                "type": "number",
                "key": "sensitivity",
                "title": "Sensitivity",
                "description": "Detection sensitivity (0-100)",
                "minimum": 0,
                "maximum": 100,
                "defaultValue": 50,
            }
        )
        ```
    """

    schemas: list[JsonSchema]
    """Current schema definitions."""

    values: V2
    """Current configuration values."""

    @overload
    async def getValue(self, key: str) -> V1 | None: ...
    @overload
    async def getValue(self, key: str, default_value: V1) -> V1: ...
    async def getValue(self, key: str, default_value: V1 | None = None) -> V1 | None:
        """
        Get a configuration value.

        If the schema declares an ``onGet`` callback, its result is returned
        as-is, with no fallback. Otherwise resolves in order: the stored value,
        then the schema default, then the provided default.

        Args:
            key: Configuration key
            default_value: Default value if key doesn't exist

        Returns:
            The configuration value or default
        """
        ...

    async def setValue(self, key: str, new_value: Any) -> None:
        """
        Set a configuration value.

        Takes effect only if a schema exists for the key. Passing ``None``
        deletes the key: it reads as never-set again and the schema default
        applies. For a field whose schema opts into storage (``store: True``)
        the value is durably persisted before the coroutine completes; the
        schema's ``onSet`` fires afterwards.

        Args:
            key: Configuration key
            new_value: New value to set, or ``None`` to delete the key
        """
        ...

    async def submitValue(self, key: str, new_value: Any) -> FormSubmitResponse | None:
        """
        Submit a value (for submit-type schemas).

        Args:
            key: Schema key
            new_value: Submitted value

        Returns:
            Optional response with toast/schema updates
        """
        ...

    def hasValue(self, key: str) -> bool:
        """
        Check if a configuration value exists.

        Args:
            key: Configuration key
        """
        ...

    async def getConfig(self) -> SchemaConfig:
        """
        Get the schema definitions and the values they own.

        Internal values written with ``setInternalValue`` are left out, read them
        with ``getValue``.

        Returns:
            Schema definitions and their current values
        """
        ...

    async def setConfig(self, new_config: V2) -> None:
        """
        Merge configuration values into the current config.

        Only keys present in ``new_config`` are updated (not a full replace);
        arrays are replaced, not merged. Keys without a schema are ignored.
        Values are durably persisted before the coroutine completes; ``onSet``
        fires for each key whose value changed.

        Args:
            new_config: Configuration values to merge in
        """
        ...

    def defineSchemas(self, schemas: list[JsonSchema]) -> None:
        """
        Define all schemas for this storage.

        Args:
            schemas: Array of schema definitions
        """
        ...

    async def addSchema(self, schema: JsonSchema) -> None:
        """
        Add a new schema field.

        Args:
            schema: Schema definition to add
        """
        ...

    async def removeSchema(self, key: str) -> None:
        """
        Remove a schema field.

        The field's stored value is deleted along with the schema; the
        removal is durably persisted when the coroutine completes.

        Args:
            key: Schema key to remove
        """
        ...

    async def changeSchema(self, key: str, new_schema: dict[str, Any]) -> None:
        """
        Replace an existing schema field with a full schema.

        The whole schema is replaced, individual fields are not merged. It is
        a no-op when no schema with that key is registered (use ``addSchema`` to
        add a new field). The passed key always wins.

        Args:
            key: Schema key to replace
            new_schema: Full schema definition that replaces the current one
        """
        ...

    def getSchema(self, key: str) -> JsonSchema | None:
        """
        Get a schema definition by key.

        Args:
            key: Schema key

        Returns:
            Schema or None
        """
        ...

    def hasSchema(self, key: str) -> bool:
        """
        Check if a schema exists.

        Args:
            key: Schema key
        """
        ...

    async def setInternalValue(self, key: str, value: Any) -> None:
        """
        Set an internal value without a schema and persist it.

        Internal values stay out of ``getConfig`` and can only be written by the
        plugin itself. When the coroutine completes, the value is durably persisted.
        Passing ``None`` deletes the key; it reads as never-set again.

        Args:
            key: Internal key (typically prefixed with '_')
            value: Value to set, or ``None`` to delete the key
        """
        ...

    def setInternalValueSync(self, key: str, value: Any) -> None:
        """
        Set an internal value and write it to disk before returning.

        For callbacks that must not return before the value is safe, such as the
        synchronous storage hook of a library. The write blocks the event loop, so
        use ``setInternalValue`` everywhere else. Once the call returns, the value
        survives a crash of the plugin. Passing ``None`` deletes the key.

        Args:
            key: Internal key (typically prefixed with '_')
            value: Value to set, or ``None`` to delete the key
        """
        ...

    async def save(self) -> None:
        """Persist all changes to storage.

        When the coroutine completes, all values are durably persisted.
        """
        ...


__all__ = [
    "PluginConfig",
    # Callback types
    "OnSetCallback",
    "OnGetCallback",
    # Schema type literals
    "JsonSchemaType",
    "SchemaConditionOperator",
    "SchemaCondition",
    "StringFormat",
    "ButtonColor",
    # Type variables
    "V1",
    "V2",
    # Base schemas
    "JsonFactorySchema",
    "JsonBaseSchemaWithoutCallbacks",
    "JsonBaseSchema",
    # Type-specific schemas
    "JsonStringSchema",
    "JsonNumberSchema",
    "JsonBooleanSchema",
    "JsonEnumSchema",
    "JsonArraySchema",
    # Combined schema types (with callbacks)
    "JsonSchemaString",
    "JsonSchemaNumber",
    "JsonSchemaBoolean",
    "JsonSchemaEnum",
    "JsonSchemaArray",
    "JsonSchemaButton",
    "JsonSchemaSubmit",
    "JsonSchemaLink",
    # Combined schema types (without callbacks)
    "JsonSchemaStringWithoutCallbacks",
    "JsonSchemaNumberWithoutCallbacks",
    "JsonSchemaBooleanWithoutCallbacks",
    "JsonSchemaEnumWithoutCallbacks",
    "JsonSchemaArrayWithoutCallbacks",
    # Union types
    "JsonSchema",
    "JsonSchemaWithoutKey",
    "JsonSchemaWithoutCallbacks",
    # Response types
    "ToastMessage",
    "FormSubmitSchema",
    "FormSubmitResponse",
    "SchemaConfig",
    # Storage interfaces
    "DeviceStorage",
]
