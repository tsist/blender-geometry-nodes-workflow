"""Cheap geometry contract discovery: no Blender or job is started."""
import hashlib
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from geometry_nodes_workflow_addon import bl_info, contract
from protocol import VERSION, Failure


def describe(operation=None, schema=False, section=None):
    schemas = {'run': contract.RUN_PARAMS_SCHEMA, 'inspect': contract.INSPECT_PARAMS_SCHEMA,
               'manifest': contract.MANIFEST_SCHEMA, 'report': contract.REPORT_SCHEMA}
    if section:
        if section not in contract.MANIFEST_SCHEMA.get('properties', {}):
            raise Failure('INVALID_REQUEST', 'Unknown geometry manifest section: ' + section)
        return {'operation': 'manifest', 'section': section,
                'schema': contract.MANIFEST_SCHEMA['properties'][section]}
    if schema:
        if operation not in schemas:
            raise Failure('INVALID_REQUEST', '--schema requires run, inspect, manifest or report')
        return {'operation': operation, 'schema': schemas[operation]}
    source = Path(contract.__file__)
    return {'cli_version': VERSION, 'plugin_version': '.'.join(map(str, bl_info['version'])),
            'geometry_schema_version': '1.0',
            'operations': ['geometry.run', 'geometry.inspect', 'geometry.session'],
            'contract': {'file': str(source), 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()},
            'recipes': ['spiral_stair', 'curve_fence', 'surface_scatter'],
            'state': 'SAVED_DISK_V1 for worker; explicit owned live-session capture/apply for GUI',
            'ownership': 'Stable user wrapper, replaceable managed core; isolated targets by default',
            'verification': 'Independent Blender reopen plus actual geometry/instances and parameter checks',
            'scope': {'included': ['native graph mechanisms', 'static geometry', 'Repeat', 'same-project targets'],
                      'later': ['Simulation', 'Bake', 'complete animation', 'cross-file batching']},
            'note': 'Discovered native nodes do not certify every effect. Read per-target and verification status.'}
