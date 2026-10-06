"""Versioned JSON-only geometry workflow contract (no bpy import)."""
import copy
import json
import math
import re
from pathlib import Path


class WorkflowError(RuntimeError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def obj(properties, required=()):
    return {'type': 'object', 'properties': properties, 'required': list(required), 'additionalProperties': False}


TEXT = {'type': 'string', 'minLength': 1}
ID = {'type': 'string', 'pattern': r'^[A-Za-z0-9_.:/-]+$', 'minLength': 1}
SHA = {'type': 'string', 'pattern': '^[0-9a-f]{64}$'}
NUMBER = {'type': 'number'}
VALUE = {}  # JSON/finiteness checked separately; actual socket RNA validates values.
FILE = obj({'file': TEXT, 'expected_sha256': SHA}, ('file', 'expected_sha256'))
CONTEXT = obj({'scene': TEXT, 'view_layer': TEXT, 'frame': {'type': 'integer'}}, ('scene', 'view_layer', 'frame'))
SOCKET = obj({'key': ID, 'name': TEXT, 'direction': {'enum': ['INPUT', 'OUTPUT']},
              'type': TEXT, 'default': VALUE, 'min': NUMBER, 'max': NUMBER,
              'unit': {'type': 'string'}, 'semantic': {'type': 'string'}}, ('key', 'name', 'direction', 'type'))
RESOURCE = obj({'kind': {'enum': ['OBJECT', 'COLLECTION', 'MATERIAL', 'IMAGE', 'GROUP']}, 'name': TEXT}, ('kind', 'name'))
NODE = obj({'id': ID, 'type': TEXT, 'properties': {'type': 'object', 'additionalProperties': VALUE},
            'inputs': {'type': 'object', 'additionalProperties': VALUE},
            'resources': {'type': 'object', 'additionalProperties': RESOURCE},
            'location': {'type': 'array', 'items': NUMBER, 'minItems': 2, 'maxItems': 2},
            'label': {'type': 'string'}}, ('id', 'type'))
END = {'type': 'array', 'items': TEXT, 'minItems': 2, 'maxItems': 2}
LINK = obj({'from': END, 'to': END}, ('from', 'to'))
ZONE = obj({'input': ID, 'output': ID, 'items': {'type': 'array', 'items': obj({'name': TEXT, 'type': TEXT}, ('name', 'type'))}}, ('input', 'output', 'items'))
GRAPH_SCHEMA = obj({'id': ID, 'interface': {'type': 'array', 'items': SOCKET},
                    'nodes': {'type': 'array', 'items': NODE}, 'links': {'type': 'array', 'items': LINK},
                    'repeat_zones': {'type': 'array', 'items': ZONE},
                    'groups': {'type': 'array', 'items': {'$ref': '#/$defs/blueprint'}}}, ('id', 'interface', 'nodes', 'links'))
TARGET_SCHEMA = obj({'id': ID, 'object': TEXT, 'modifier': TEXT,
                     'action': {'enum': ['build', 'update', 'parameters', 'adopt']}, 'create': {'type': 'boolean'},
                     'recipe': {'enum': ['spiral_stair', 'curve_fence', 'surface_scatter']}, 'graph': GRAPH_SCHEMA,
                     'parameters': {'type': 'object', 'additionalProperties': VALUE}, 'source_group': TEXT,
                     'overwrite_core': {'type': 'boolean'}, 'expected_core_sha256': SHA, 'share_with': ID}, ('id', 'object', 'modifier', 'action'))
OBSERVATION_SCHEMA = obj({'id': ID, 'node': TEXT, 'socket': TEXT, 'component': TEXT, 'attribute': TEXT,
                          'domain': {'enum': ['POINT', 'EDGE', 'FACE', 'CORNER', 'CURVE', 'INSTANCE']},
                          'type': TEXT, 'geometry_socket': TEXT, 'geometry_node': TEXT,
                          'limit': {'type': 'integer', 'minimum': 1, 'maximum': 64}, 'object': TEXT,
                          'modifier': TEXT, 'group_path': {'type': 'array', 'items': TEXT},
                          'repeat_zone': TEXT, 'iteration': {'type': 'integer', 'minimum': 0}}, ())
PREVIEW = obj({'enabled': {'type': 'boolean'}, 'engine': {'enum': ['CYCLES', 'BLENDER_EEVEE']},
               'width': {'type': 'integer', 'minimum': 1, 'maximum': 2048},
               'height': {'type': 'integer', 'minimum': 1, 'maximum': 2048},
               'samples': {'type': 'integer', 'minimum': 1}}, ('enabled',))
MANIFEST_SCHEMA = obj({'schema_version': {'const': '1.0'}, 'initial_scene': TEXT, 'context': CONTEXT,
                       'targets': {'type': 'array', 'items': TARGET_SCHEMA, 'minItems': 1},
                       'observations': {'type': 'array', 'items': OBSERVATION_SCHEMA}, 'preview': PREVIEW}, ('schema_version', 'context', 'targets'))
MANIFEST_SCHEMA['$defs'] = {'blueprint': GRAPH_SCHEMA}
RUN_PARAMS_SCHEMA = obj({'file': TEXT, 'expected_sha256': SHA, 'resources': {'type': 'array', 'items': FILE},
                         'manifest': MANIFEST_SCHEMA, 'resume': FILE}, ('resources', 'manifest'))
RUN_PARAMS_SCHEMA['$defs'] = {'blueprint': GRAPH_SCHEMA}
INSPECT_PARAMS_SCHEMA = obj({'file': TEXT, 'expected_sha256': SHA, 'resources': {'type': 'array', 'items': FILE},
                             'context': CONTEXT, 'targets': {'type': 'array', 'items': obj({'object': TEXT, 'modifier': TEXT}, ('object',))},
                             'observations': {'type': 'array', 'items': OBSERVATION_SCHEMA}, 'discover': {'type': 'boolean'}}, ('file', 'expected_sha256', 'resources'))
REPORT_SCHEMA = {'type': 'object', 'required': ['report_version', 'status', 'targets', 'checks'],
                 'properties': {'report_version': {'const': '1.0'}, 'geometry_report_version': {'const': '1.0'}, 'status': {'enum': ['passed', 'partial', 'failed']},
                                'targets': {'type': 'array', 'items': {'type': 'object'}}, 'checks': {'type': 'object'}},
                 'additionalProperties': True}


def _validate(value, schema, path='request'):
    if '$ref' in schema:
        schema = GRAPH_SCHEMA
    if 'const' in schema and value != schema['const']:
        raise WorkflowError('INVALID_REQUEST', path + ': wrong constant')
    if 'enum' in schema and value not in schema['enum']:
        raise WorkflowError('INVALID_REQUEST', path + ': invalid enum')
    typ = schema.get('type')
    valid = {'object': isinstance(value, dict), 'array': isinstance(value, list),
             'string': isinstance(value, str), 'boolean': type(value) is bool,
             'integer': type(value) is int, 'number': type(value) in (int, float)}
    if typ and not valid.get(typ, False):
        raise WorkflowError('INVALID_REQUEST', path + ': expected ' + typ)
    if typ == 'object':
        missing = set(schema.get('required', ())) - set(value)
        if missing: raise WorkflowError('INVALID_REQUEST', path + ': missing ' + str(sorted(missing)))
        props = schema.get('properties', {})
        for key, child in value.items():
            if key not in props and schema.get('additionalProperties', True) is False:
                raise WorkflowError('INVALID_REQUEST', path + ': unknown field ' + key)
            _validate(child, props.get(key, schema.get('additionalProperties') or {}), path + '.' + key)
    if typ == 'array':
        if not schema.get('minItems', 0) <= len(value) <= schema.get('maxItems', math.inf):
            raise WorkflowError('INVALID_REQUEST', path + ': array length')
        for index, child in enumerate(value): _validate(child, schema.get('items', {}), path + '[' + str(index) + ']')
    if typ == 'string':
        if len(value) < schema.get('minLength', 0) or ('pattern' in schema and not re.fullmatch(schema['pattern'], value)):
            raise WorkflowError('INVALID_REQUEST', path + ': invalid string')
    if typ in ('number', 'integer'):
        if not math.isfinite(value) or not schema.get('minimum', -math.inf) <= value <= schema.get('maximum', math.inf):
            raise WorkflowError('INVALID_REQUEST', path + ': number outside range')
    return value


def _json(value):
    try: return json.loads(json.dumps(value, allow_nan=False))
    except (ValueError, TypeError, OverflowError) as exc: raise WorkflowError('INVALID_REQUEST', 'Finite JSON required') from exc


def normalize_blueprint(value):
    result = _validate(_json(value), GRAPH_SCHEMA, 'graph')
    keys = [s['key'] for s in result['interface']]
    if len(keys) != len(set(keys)): raise WorkflowError('INVALID_REQUEST', 'Duplicate interface key')
    ids = [n['id'] for n in result['nodes']]
    if len(ids) != len(set(ids)): raise WorkflowError('INVALID_REQUEST', 'Duplicate node id')
    for direction in ('INPUT', 'OUTPUT'):
        if len([s for s in result['interface'] if s['direction'] == direction and s['type'] == 'NodeSocketGeometry']) != 1:
            raise WorkflowError('INVALID_REQUEST', 'Each graph needs exactly one Geometry ' + direction)
    for link in result['links']:
        if link['from'][0] not in ids or link['to'][0] not in ids:
            raise WorkflowError('INVALID_REQUEST', 'Link references missing node')
    for zone in result.get('repeat_zones', []):
        if zone['input'] not in ids or zone['output'] not in ids:
            raise WorkflowError('INVALID_REQUEST', 'Repeat zone references missing node')
    for group in result.get('groups', []): normalize_blueprint(group)
    result.setdefault('groups', []); result.setdefault('repeat_zones', [])
    return result


def normalize_manifest(value):
    result = _validate(_json(value), MANIFEST_SCHEMA, 'manifest')
    seen = set(); bindings = set()
    for target in result['targets']:
        if target['id'] in seen: raise WorkflowError('INVALID_REQUEST', 'Duplicate target id')
        binding = (target['object'], target['modifier'])
        if binding in bindings: raise WorkflowError('INVALID_REQUEST', 'Duplicate physical target binding')
        bindings.add(binding)
        if target.get('share_with') and target['share_with'] not in seen:
            raise WorkflowError('INVALID_REQUEST', 'share_with must reference an earlier target')
        seen.add(target['id'])
        action = target['action']
        if action in ('build', 'update') and ('recipe' in target) == ('graph' in target):
            raise WorkflowError('INVALID_REQUEST', 'Build/update requires exactly one recipe or graph')
        if action == 'adopt' and not target.get('source_group'):
            raise WorkflowError('INVALID_REQUEST', 'adopt requires source_group')
        if action == 'parameters' and ('graph' in target or 'recipe' in target or 'source_group' in target):
            raise WorkflowError('INVALID_REQUEST', 'parameters cannot change graph/source')
        if target.get('overwrite_core') and not target.get('expected_core_sha256'):
            raise WorkflowError('INVALID_REQUEST', 'Core overwrite requires expected_core_sha256')
        if 'graph' in target: target['graph'] = normalize_blueprint(target['graph'])
        target.setdefault('parameters', {}); target.setdefault('overwrite_core', False)
    result.setdefault('observations', [])
    result.setdefault('preview', {'enabled': False})
    return result


def _absolute(path):
    value = Path(path).expanduser()
    if not value.is_absolute(): raise WorkflowError('INVALID_REQUEST', 'Absolute file path required: ' + path)
    return str(value.resolve())


def _resources(result):
    seen = set()
    for resource in result['resources']:
        resource['file'] = _absolute(resource['file'])
        if resource['file'].casefold() in seen: raise WorkflowError('INVALID_REQUEST', 'Duplicate resource path')
        seen.add(resource['file'].casefold())
    if 'resume' in result: result['resume']['file'] = _absolute(result['resume']['file'])
    return result


def normalize_params(value):
    result = _validate(_json(value), RUN_PARAMS_SCHEMA)
    if ('file' in result) != ('expected_sha256' in result): raise WorkflowError('INVALID_REQUEST', 'file/SHA must be paired')
    result['manifest'] = normalize_manifest(result['manifest'])
    if 'file' not in result and not result['manifest'].get('initial_scene'):
        raise WorkflowError('INVALID_REQUEST', 'No source requires explicit initial_scene')
    if 'file' in result:
        result['file'] = _absolute(result['file'])
        if Path(result['file']).suffix.lower() != '.blend': raise WorkflowError('INVALID_REQUEST', 'Expected .blend source')
    return _resources(result)


def normalize_inspect_params(value):
    result = _validate(_json(value), INSPECT_PARAMS_SCHEMA)
    result['file'] = _absolute(result['file'])
    if Path(result['file']).suffix.lower() != '.blend': raise WorkflowError('INVALID_REQUEST', 'Expected .blend source')
    result.setdefault('discover', False); result.setdefault('targets', []); result.setdefault('observations', [])
    return _resources(result)
