import { readdirSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

import { EVENT_TRIGGER_TYPES } from '../camera/events.js';
import { ACCESS_AREAS, INTERFACE_METHODS } from '../internal/access-areas.js';
import { CAMERA_RIGHTS, SERVER_RIGHTS } from '../plugin/access.js';
import { PROTOCOL_LEVEL } from '../plugin/contract.js';
import { SensorCategory, SensorType } from './base.js';
import { BASE_AUDIO_LABELS } from './audio.js';
import { OBJECT_DETECTION_LABELS } from './detection.js';
import { SensorDomain } from './meta.js';
import { ObjectDetectorSensor } from './object.js';
import { SENSOR_META } from './registry.js';

import type { SensorMeta, SensorPropertySpec } from './meta.js';
import type { ObjectResult } from './object.js';
import type { ObjectModelSpec } from './spec.js';

const sdkRoot = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const read = (relative: string): string => readFileSync(resolve(sdkRoot, relative), 'utf8');

function block(source: string, pattern: RegExp): string {
  return source.match(pattern)?.[1] ?? '';
}

function values(source: string, pattern: RegExp): Set<string> {
  return new Set([...source.matchAll(pattern)].map((match) => match[1]));
}

function sources(dir: string, extension: string): string[] {
  return readdirSync(resolve(sdkRoot, dir))
    .filter((file) => file.endsWith(extension))
    .map((file) => read(`${dir}/${file}`));
}

function goSensorTypes(): Map<string, string> {
  return new Map([...read('go/sensor_base.go').matchAll(/(SensorType\w+)\s+SensorType\s*=\s*"([^"]+)"/g)].map((m) => [m[1], m[2]]));
}

describe('cross-SDK parity', () => {
  const nodeTypes = new Set<string>(Object.values(SensorType));
  const nodeAssignmentKeys = new Set<string>([...SENSOR_META.map((meta) => meta.assignmentKey), 'cameraController', 'hub']);

  it('SensorType enum values match across node, python and go', () => {
    const python = values(block(read('python/camera_ui_sdk/sensor/base.py'), /class SensorType\(StrEnum\):([\s\S]*?)(?=\nclass )/), /^\s+\w+ = "([^"]+)"/gm);
    const go = values(read('go/sensor_base.go'), /SensorType\w+\s+SensorType\s*=\s*"([^"]+)"/g);

    expect([...python].sort()).toEqual([...nodeTypes].sort());
    expect([...go].sort()).toEqual([...nodeTypes].sort());
  });

  it('OBJECT_DETECTION_LABELS match across node, python and go', () => {
    const python = values(block(read('python/camera_ui_sdk/sensor/detection.py'), /OBJECT_DETECTION_LABELS = \(([\s\S]*?)\)/), /"([^"]+)"/g);
    const go = values(block(read('go/sensor_detection.go'), /ObjectDetectionLabels = \[\]string\{([\s\S]*?)\}/), /"([^"]+)"/g);

    expect([...python].sort()).toEqual([...OBJECT_DETECTION_LABELS].sort());
    expect([...go].sort()).toEqual([...OBJECT_DETECTION_LABELS].sort());
  });

  it('BASE_AUDIO_LABELS match across node, python and go', () => {
    const pythonSource = read('python/camera_ui_sdk/sensor/audio.py');
    const python = values(block(pythonSource, /BASE_AUDIO_LABELS[^=]*= \(([\s\S]*?)\)/), /"([^"]+)"/g);
    const pythonLiteral = values(block(pythonSource, /BaseAudioLabel = Literal\[([\s\S]*?)\]/), /"([^"]+)"/g);
    const go = values(block(read('go/sensor_audio.go'), /BaseAudioLabels = \[\]string\{([\s\S]*?)\}/), /"([^"]+)"/g);

    expect([...python].sort()).toEqual([...BASE_AUDIO_LABELS].sort());
    expect([...pythonLiteral].sort()).toEqual([...BASE_AUDIO_LABELS].sort());
    expect([...go].sort()).toEqual([...BASE_AUDIO_LABELS].sort());
  });

  it('EVENT_TRIGGER_TYPES match across node, python and go', () => {
    const source = read('python/camera_ui_sdk/camera/enums.py');
    const python = values(block(source, /EVENT_TRIGGER_TYPES[^=]*= \(([\s\S]*?)\)/), /"([^"]+)"/g);
    const pythonLiteral = values(block(source, /EventTriggerType = Literal\[([\s\S]*?)\]/), /"([^"]+)"/g);
    const goSource = read('go/camera_enums.go');
    const goValues = values(block(goSource, /type EventTriggerType = string\s*const \(([\s\S]*?)\n\)/), /EventTriggerType = "([^"]+)"/g);
    const goList = values(block(goSource, /var EventTriggerTypes = \[\]EventTriggerType\{([\s\S]*?)\n\}/), /(EventTrigger\w+)/g);

    expect([...python].sort()).toEqual([...EVENT_TRIGGER_TYPES].sort());
    expect([...pythonLiteral].sort()).toEqual([...EVENT_TRIGGER_TYPES].sort());
    expect([...goValues].sort()).toEqual([...EVENT_TRIGGER_TYPES].sort());
    expect(goList.size).toBe(EVENT_TRIGGER_TYPES.length);
  });

  it.each([
    ['Camera', CAMERA_RIGHTS],
    ['Server', SERVER_RIGHTS],
  ])('%s rights match across node, python and go', (scope, rights) => {
    const python = values(block(read('python/camera_ui_sdk/plugin/access.py'), new RegExp(`${scope}Right = Literal\\[([\\s\\S]*?)\\n\\]`)), /"([^"]+)"/g);
    const goSource = read('go/plugin_access.go');
    const goNames = new Map([...goSource.matchAll(/^\t(AccessRight\w+)\s+AccessRight = "([^"]+)"$/gm)].map((match) => [match[1], match[2]]));
    const go = [...values(block(goSource, new RegExp(`var ${scope}Rights = \\[\\]AccessRight\\{([\\s\\S]*?)\\n\\}`)), /(AccessRight\w+)/g)].map((name) =>
      goNames.get(name),
    );

    expect([...python]).toEqual([...rights]);
    expect(go).toEqual([...rights]);
  });

  it('INTERFACE_METHODS match across node, python and go and exist on the interfaces', () => {
    const python = block(read('python/camera_ui_sdk/internal/interface_methods.py'), /INTERFACE_METHODS[^=]*= \{([\s\S]*?)\n\}/);
    const go = block(read('go/access_gate.go'), /var interfaceMethods = map\[string\]AccessRight\{([\s\S]*?)\n\}/);
    const goRights = new Map([...read('go/plugin_access.go').matchAll(/^\t(AccessRight\w+)\s+AccessRight = "([^"]+)"$/gm)].map((match) => [match[1], match[2]]));
    const declared = values(read('node/src/plugin/interfaces.ts') + read('node/src/plugin/oauth.ts'), /^\s{2}(\w+)\??\(/gm);

    expect(Object.fromEntries([...python.matchAll(/"([^"]+)": "([^"]+)"/g)].map((match) => [match[1], match[2]]))).toEqual(INTERFACE_METHODS);
    expect(Object.fromEntries([...go.matchAll(/"([^"]+)":\s+(\w+)/g)].map((match) => [match[1], goRights.get(match[2])]))).toEqual(INTERFACE_METHODS);
    expect(Object.keys(INTERFACE_METHODS).filter((method) => !declared.has(method))).toEqual([]);
  });

  it('every access area belongs to one scope and stands after the area it requires', () => {
    const areaOf = (right: string) => right.split(':')[0] as keyof typeof ACCESS_AREAS;
    const inBoth = CAMERA_RIGHTS.filter((right) => SERVER_RIGHTS.some((other) => areaOf(other) === areaOf(right)));
    const order = Object.keys(ACCESS_AREAS);
    const early = order.filter((area) => {
      const { requires } = ACCESS_AREAS[area as keyof typeof ACCESS_AREAS];
      return requires && order.indexOf(areaOf(requires)) >= order.indexOf(area);
    });

    expect(inBoth).toEqual([]);
    expect(early).toEqual([]);
  });

  it('PluginAssignments keys match across node, python and go', () => {
    const python = values(block(read('python/camera_ui_sdk/camera/config.py'), /class PluginAssignments\(TypedDict[^)]*\):([\s\S]*?)(?=\nclass )/), /^\s{4}(\w+):/gm);
    const go = values(block(read('go/camera_config.go'), /type PluginAssignments struct \{([\s\S]*?)\n\}/), /json:"(\w+)/g);

    expect([...python].sort()).toEqual([...nodeAssignmentKeys].sort());
    expect([...go].sort()).toEqual([...nodeAssignmentKeys].sort());
  });

  it('PROTOCOL_LEVEL matches across node, python and go', () => {
    const python = Number(/^PROTOCOL_LEVEL = (\d+)$/m.exec(read('python/camera_ui_sdk/plugin/contract.py'))?.[1]);
    const go = Number(/^const ProtocolLevel = (\d+)$/m.exec(read('go/plugin_contract.go'))?.[1]);

    expect(python).toBe(PROTOCOL_LEVEL);
    expect(go).toBe(PROTOCOL_LEVEL);
  });

  it('PluginInfo fields match across node, python and go', () => {
    const node = values(block(read('node/src/plugin/contract.ts'), /export interface PluginInfo \{([\s\S]*?)\n\}/), /^\s{2}(\w+)\??:/gm);
    const python = values(block(read('python/camera_ui_sdk/plugin/contract.py'), /class PluginInfo\(TypedDict\):([\s\S]*?)(?=\n\S|$)/), /^\s{4}(\w+):/gm);
    const go = values(block(read('go/plugin_contract.go'), /type PluginInfo struct \{([\s\S]*?)\n\}/), /json:"(\w+)/g);

    expect([...node].sort()).toEqual(['contract', 'id', 'name', 'running']);
    expect([...python].sort()).toEqual([...node].sort());
    expect([...go].sort()).toEqual([...node].sort());
  });

  it.each(['DeviceInfo', 'SensorDevice'])('%s fields match across node, python and go', (name) => {
    const node = values(block(read('node/src/sensor/device.ts'), new RegExp(`export interface ${name} \\{([\\s\\S]*?)\\n\\}`)), /^\s{2}(\w+)\??:/gm);
    const python = values(block(read('python/camera_ui_sdk/sensor/device.py'), new RegExp(`class ${name}\\(TypedDict\\):([\\s\\S]*?)(?=\\nclass |$)`)), /^\s{4}(\w+):/gm);
    const go = values(block(read('go/sensor_device.go'), new RegExp(`type ${name} struct \\{([\\s\\S]*?)\\n\\}`)), /json:"(\w+)/g);

    expect([...node].sort()).toEqual(['firmware', 'id', 'manufacturer', 'model', 'name', 'serialNumber']);
    expect([...python].sort()).toEqual([...node].sort());
    expect([...go].sort()).toEqual([...node].sort());
  });

  it.each(['SensorPropertySpec', 'PropertySpecOverride', 'SensorPropertyChoice'])('%s fields match across node, python and go', (name) => {
    const node = values(block(read('node/src/sensor/meta.ts'), new RegExp(`export interface ${name} \\{([\\s\\S]*?)\\n\\}`)), /^\s{2}(?:readonly )?(\w+)\??:/gm);
    const pythonSource = read('python/camera_ui_sdk/sensor/property_spec.py');
    const python = values(block(pythonSource, new RegExp(`class ${name}\\(TypedDict\\):([\\s\\S]*?)(?=\\nclass |$)`)), /^\s{4}(\w+):/gm);
    const go = values(block(read('go/sensor_property_spec.go'), new RegExp(`type ${name} struct \\{([\\s\\S]*?)\\n\\}`)), /json:"(\w+)/g);

    expect(node.size).toBeGreaterThan(1);
    expect([...python].sort()).toEqual([...node].sort());
    expect([...go].sort()).toEqual([...node].sort());
  });

  it('DiscoveredSensor fields match across node, python and go', () => {
    const node = values(block(read('node/src/manager/index.ts'), /export interface DiscoveredSensor \{([\s\S]*?)\n\}/), /^\s{2}(\w+)\??:/gm);
    const python = values(block(read('python/camera_ui_sdk/manager/__init__.py'), /class DiscoveredSensor\(TypedDict\):([\s\S]*?)(?=\nclass )/), /^\s{4}(\w+):/gm);
    const go = values(block(read('go/manager_sensor.go'), /type DiscoveredSensor struct \{([\s\S]*?)\n\}/), /json:"(\w+)/g);

    expect(node.has('device') && node.has('primary')).toBe(true);
    expect([...python].sort()).toEqual([...node].sort());
    expect([...go].sort()).toEqual([...node].sort());
  });

  it('object detector call concurrency matches across node, python and go', () => {
    class Detector extends ObjectDetectorSensor {
      get modelSpec(): ObjectModelSpec {
        return {} as ObjectModelSpec;
      }

      async detectObjects(): Promise<ObjectResult> {
        return { detected: false, detections: [] };
      }
    }
    const limits = (source: string): Record<string, number> => Object.fromEntries([...source.matchAll(/"(\w+)":\s*(\d+)/g)].map((m) => [m[1], Number(m[2])]));
    const python = limits(block(read('python/camera_ui_sdk/sensor/object.py'), /_rpc_concurrency[^=]*= MappingProxyType\((\{[^}]*\})\)/));
    const go = limits(block(read('go/sensor_object.go'), /func \(s \*ObjectDetectorSensor\) RPCConcurrency\(\) map\[string\]int \{([\s\S]*?)\n\}/));

    expect(new Detector()._rpcConcurrency).toEqual({ detectObjects: 3 });
    expect(python).toEqual(new Detector()._rpcConcurrency);
    expect(go).toEqual(new Detector()._rpcConcurrency);
  });

  it('PluginCallOptions match across node, python and go', () => {
    const nodeSource = read('node/src/manager/index.ts');
    const pythonSource = read('python/camera_ui_sdk/manager/__init__.py');
    const goSource = read('go/manager_core.go');
    const node = values(block(nodeSource, /export interface PluginCallOptions \{([\s\S]*?)\n\}/), /^\s{2}(\w+)\??:/gm);
    const python = values(block(pythonSource, /class PluginCallOptions\(TypedDict\):([\s\S]*?)(?=\n\S|$)/), /^\s{4}(\w+):/gm);
    const goBlock = block(goSource, /type PluginCallOptions struct \{([\s\S]*?)\n\}/);
    // go carries the unit in time.Duration
    const go = [...values(goBlock, /^\t([A-Z]\w*)\s/gm)].map((name) => (name === 'Timeout' ? 'timeoutMs' : name[0].toLowerCase() + name.slice(1)));

    expect(goBlock).toMatch(/^\tTimeout time\.Duration$/m);
    expect([...node].sort()).toEqual(['noRetry', 'timeoutMs']);
    expect([...python].sort()).toEqual([...node].sort());
    expect(go.sort()).toEqual([...node].sort());
    expect(nodeSource).toMatch(/connectToPlugin\(pluginName: string, options\?: PluginCallOptions\)/);
    expect(pythonSource).toMatch(/def connectToPlugin\(\s*self, pluginName: str, options: PluginCallOptions \| None = None\s*\)/);
    expect(goSource).toMatch(/func \(pp \*pluginProxy\) WithOptions\(opts PluginCallOptions\) \*pluginProxy/);
  });

  it('go detection-sensor list matches the metadata', () => {
    const source = read('go/sensor_base.go');
    const constByName = new Map([...source.matchAll(/(SensorType\w+)\s+SensorType\s*=\s*"([^"]+)"/g)].map((m) => [m[1], m[2]]));
    const listed = new Set(
      [...block(source, /func isDetectionSensorType\(t SensorType\) bool \{([\s\S]*?)\n\}/).matchAll(/SensorType\w+/g)].map((m) => constByName.get(m[0])),
    );
    const detectionTypes = SENSOR_META.filter((meta) => meta.isDetectionType).map((meta) => meta.type as string);

    expect([...listed].sort()).toEqual([...detectionTypes].sort());
  });

  it('SensorPropertyType lists every property enum in node and python', () => {
    const nodeEnums = values(sources('node/src/sensor', '.ts').join('\n'), /^export enum (\w+Property) /gm);
    const pythonEnums = values(sources('python/camera_ui_sdk/sensor', '.py').join('\n'), /^class (\w+Property)\(StrEnum\):/gm);
    const nodeUnion = values(block(read('node/src/sensor/base.ts'), /export type SensorPropertyType =([\s\S]*?);/), /\| (\w+)/g);
    const pythonUnion = values(block(read('python/camera_ui_sdk/internal/sensor_rpc.py'), /SensorPropertyType: TypeAlias = \(([\s\S]*?)\n {4}\)/), /(\w+Property)\b/g);

    expect([...nodeUnion].sort()).toEqual([...nodeEnums].sort());
    expect([...pythonEnums].sort()).toEqual([...nodeEnums].sort());
    expect([...pythonUnion].sort()).toEqual([...nodeEnums].sort());
  });

  it('binary and measurement sensors build on the same base in node, python and go', () => {
    const sensorTypeByName = new Map<string, string>(Object.entries(SensorType));
    const goConsts = goSensorTypes();
    const typesOn = (files: string[], base: RegExp, type: RegExp, toValue: (name: string) => string | undefined): string[] =>
      files
        .filter((source) => base.test(source))
        .map((source) => toValue(type.exec(source)?.[1] ?? '') ?? '')
        .sort();

    for (const base of ['BinarySensor', 'MeasurementInfo']) {
      const node = typesOn(sources('node/src/sensor', '.ts'), new RegExp(`extends ${base}<`), /readonly type = SensorType\.(\w+);/, (name) => sensorTypeByName.get(name));
      const python = typesOn(sources('python/camera_ui_sdk/sensor', '.py'), new RegExp(`\\(${base}\\[`), /return SensorType\.(\w+)\n/, (name) =>
        sensorTypeByName.get(name),
      );
      const go = typesOn(sources('go', '.go'), new RegExp(`struct\\{ ${base} \\}`), /\.init(?:Binary|Measurement)\((SensorType\w+),/, (name) => goConsts.get(name));

      expect(node.length).toBeGreaterThan(0);
      expect(python).toEqual(node);
      expect(go).toEqual(node);
    }
  });

  it('measurement start values and ranges match the metadata in python and go', () => {
    const measurements = (SENSOR_META as readonly SensorMeta[]).filter(
      (meta) => meta.semantics?.domain === SensorDomain.Measurement && meta.category === SensorCategory.Info && 'current' in meta.properties,
    );
    const goConsts = new Map([...goSensorTypes()].map(([name, value]) => [value, name]));
    const pythonSources = sources('python/camera_ui_sdk/sensor', '.py');
    const goSources = sources('go', '.go');
    const goNumber = (raw: string): number => (raw === 'math.Inf(1)' ? Infinity : raw === 'math.Inf(-1)' ? -Infinity : Number(raw));

    expect(measurements.length).toBeGreaterThan(0);
    for (const meta of measurements) {
      const spec = meta.properties.current;
      const expected = { initial: meta.virtual?.properties.current, min: spec.min ?? -Infinity, max: spec.max ?? Infinity };
      const typeName = Object.entries(SensorType).find(([, value]) => value === meta.type)?.[0];
      const python = pythonSources.find((source) => source.includes(`return SensorType.${typeName}\n`) && source.includes('(MeasurementInfo['));
      const goRange = new RegExp(`initMeasurement\\(${goConsts.get(meta.type)}, measurementRange\\{initial: ([^,]+), min: ([^,]+), max: ([^}]+)\\}`);
      const go = goSources.map((source) => goRange.exec(source)).find(Boolean);

      expect(python, meta.type).toBeDefined();
      expect(go, meta.type).toBeTruthy();
      expect(
        {
          initial: Number(/^\s+_initial = (\S+)$/m.exec(python!)?.[1]),
          min: Number(/^\s+_min = (\S+)$/m.exec(python!)?.[1] ?? -Infinity),
          max: Number(/^\s+_max = (\S+)$/m.exec(python!)?.[1] ?? Infinity),
        },
        meta.type,
      ).toEqual(expected);
      expect({ initial: goNumber(go![1]), min: goNumber(go![2]), max: goNumber(go![3]) }, meta.type).toEqual(expected);
    }
  });

  it('go coerces every sensor property the metadata declares', () => {
    const goConsts = goSensorTypes();
    const registry = block(read('go/sensor_coerce.go'), /var propertyTypeRegistry = map\[SensorType\]map\[string\]coerceFunc\{([\s\S]*?)\n\}/);
    const coerced = new Map(
      [...registry.matchAll(/\t(SensorType\w+): \{([\s\S]*?)\n\t\}/g)].map((m) => [
        goConsts.get(m[1]),
        new Map([...m[2].matchAll(/"(\w+)":\s+(\w+)/g)].map((p) => [p[1], p[2]])),
      ]),
    );
    const accepted: Record<string, string[]> = {
      boolean: ['coerceBool'],
      number: ['coerceFloat64', 'coerceInt', 'coerceInt64'],
      string: ['coerceString'],
      object: ['coerceSlice', 'coerceStringSlice', 'coerceViaRoundTrip'],
    };

    for (const meta of SENSOR_META) {
      const declared = Object.entries(meta.properties as Record<string, SensorPropertySpec>);
      const go = coerced.get(meta.type) ?? new Map<string, string>();

      expect([...go.keys()].sort(), meta.type).toEqual(declared.map(([property]) => property).sort());
      for (const [property, spec] of declared) {
        const numericEnum = Object.values(spec.values ?? {}).every((value) => typeof value === 'number');
        const kind = spec.type === 'enum' ? (numericEnum ? 'number' : 'string') : spec.type;

        expect(accepted[kind], `${meta.type}.${property}`).toContain(go.get(property));
      }
    }
  });

  it('go proxies give every sensor type the category of its metadata', () => {
    const goConsts = goSensorTypes();
    const categoryConsts: Record<string, SensorCategory> = {
      SensorCategoryControl: SensorCategory.Control,
      SensorCategoryTrigger: SensorCategory.Trigger,
      SensorCategoryInfo: SensorCategory.Info,
    };
    const listed = new Map<string, SensorCategory>();
    const body = block(read('go/sensor_proxy.go'), /func categoryForSensorType\(st SensorType\) SensorCategory \{([\s\S]*?)\n\}/);
    for (const [, types, category] of body.matchAll(/case ([\s\S]*?):\s+return (SensorCategory\w+)/g)) {
      for (const [name] of types.matchAll(/SensorType\w+/g)) listed.set(goConsts.get(name)!, categoryConsts[category]);
    }

    for (const meta of SENSOR_META) expect(listed.get(meta.type) ?? SensorCategory.Sensor, meta.type).toBe(meta.category);
  });

  it('unit conversions match across node, python and go', () => {
    const factor = (raw: string): number => raw.split('/').reduce((value, part, index) => (index === 0 ? Number(part) : value / Number(part)), 0);
    const rows = (source: string, pattern: RegExp): string[] => [...source.matchAll(pattern)].map((m) => `${m[1]}>${m[2]}*${factor(m[3])}+${Number(m[4] ?? 0)}`).sort();
    const node = rows(
      block(read('node/src/manager/units.ts'), /const TO_IMPERIAL[^=]*= \{([\s\S]*?)\n\};/),
      /^\s+'?([^':]+)'?: \{ to: '([^']+)', factor: ([\d./ ]+?)(?:, offset: (\d+))? \},$/gm,
    );
    const python = rows(
      block(read('python/camera_ui_sdk/manager/units.py'), /_TO_IMPERIAL[^=]*= \{([\s\S]*?)\n\}/),
      /^\s+"([^"]+)": _Conversion\("([^"]+)", ([\d./ ]+?)(?:, (\d+))?\),$/gm,
    );
    const go = rows(block(read('go/units.go'), /var toImperial = \[\]unitConversion\{([\s\S]*?)\n\}/), /^\s+\{"([^"]+)", "([^"]+)", ([\d./ ]+?), (\d+)\},$/gm);

    expect(node.length).toBeGreaterThan(10);
    expect(python).toEqual(node);
    expect(go).toEqual(node);
  });

  it('command properties match across node, python and go', () => {
    const node = new Set(
      SENSOR_META.flatMap((meta: SensorMeta) =>
        Object.entries(meta.properties)
          .filter(([, spec]) => spec.command)
          .map(([property]) => `${meta.type.toLowerCase()}.${property}`),
      ),
    );
    const python = new Set(
      sources('python/camera_ui_sdk/sensor', '.py').flatMap((source) =>
        [...block(source, /def _is_command\(self, property: str\) -> bool:\s+return (.+)/).matchAll(/(\w+)Property\.(\w+)\.value/g)].map(
          ([, prefix, member]) => `${prefix.toLowerCase()}.${block(source, new RegExp(`\\n    ${member} = "([^"]+)"`))}`,
        ),
      ),
    );
    const go = new Set(
      sources('go', '.go').flatMap((source) =>
        [...block(source, /\) isCommand\(property string\) bool \{\s+return (.+)/).matchAll(/property == (\w+)/g)].map(([, constant]) => {
          const [, prefix, value] = new RegExp(`${constant}\\s+(\\w+)Property\\s*=\\s*"([^"]+)"`).exec(source) ?? [];
          return `${prefix.toLowerCase()}.${value}`;
        }),
      ),
    );

    expect(node.size).toBeGreaterThan(0);
    expect([...python].sort()).toEqual([...node].sort());
    expect([...go].sort()).toEqual([...node].sort());
  });

  it('go contract-validation sensor list covers every SensorType', () => {
    const constByName = new Map([...read('go/sensor_base.go').matchAll(/(SensorType\w+)\s+SensorType\s*=\s*"([^"]+)"/g)].map((m) => [m[1], m[2]]));
    const listed = new Set(
      [...block(read('go/plugin_helper.go'), /validSensorTypes = \[\]SensorType\{([\s\S]*?)\}/).matchAll(/SensorType\w+/g)].map((m) => constByName.get(m[0])),
    );

    expect([...listed].sort()).toEqual([...nodeTypes].sort());
  });
});
