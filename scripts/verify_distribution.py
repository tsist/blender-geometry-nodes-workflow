# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify portable export content; this does not evaluate Blender geometry."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export_files(root):
    """Only exact reviewed paths may enter a release; unlisted files are ignored."""
    manifest = json.loads((root / 'docs/export-files.json').read_text(encoding='utf-8-sig'))
    names = manifest['files']
    if not names or len(set(names)) != len(names):
        raise ValueError('Empty or duplicate export file list')
    allowed_roots = {'.gitattributes', '.gitignore', 'LICENSE', 'README.md', 'README.zh-CN.md', 'THIRD_PARTY_NOTICES.md', 'blenderctl.ps1'}
    allowed_directories = {'tools', 'docs', 'examples', 'scripts', 'skills', '.github'}
    forbidden_parts = {'.git', 'runtime', 'dist', '__pycache__', '.venv'}
    selected = []
    for name in names:
        if not isinstance(name, str) or '\\' in name or ':' in name:
            raise ValueError('Export paths must be relative POSIX strings')
        path = Path(name)
        if path.is_absolute() or '..' in path.parts or any(part in forbidden_parts for part in path.parts):
            raise ValueError('Unsafe export path: ' + name)
        if name not in allowed_roots and (len(path.parts) < 2 or path.parts[0] not in allowed_directories):
            raise ValueError('Export path outside publication scope: ' + name)
        if any(part.casefold().startswith(('.env', 'config.local')) or part.casefold() == 'secrets.json' for part in path.parts):
            raise ValueError('Local configuration cannot be exported: ' + name)
        source = root / path
        for item in (source, *source.parents):
            if item == root.parent:
                break
            if item.is_symlink() or item.is_junction():
                raise ValueError('Export cannot follow a symlink/junction')
        if not source.is_file() or not source.resolve().is_relative_to(root.resolve()):
            raise ValueError('Missing or escaped export file: ' + name)
        selected.append(source)
    return selected


def verify(root, extension_zip=None):
    publication_files = export_files(root)
    identity = json.loads((root / 'docs/runtime-identity.json').read_text(encoding='utf-8-sig'))
    rows = identity['runtime_documents']
    actual = sorted(p.relative_to(root).as_posix() for directory in ('tools/blenderctl', 'tools/geometry_nodes_workflow_addon') for p in (root / directory).glob('*.py'))
    if actual != sorted(row['file'] for row in rows):
        raise ValueError('Runtime Python inventory changed')
    for row in rows:
        if sha(root / row['file']) != row['sha256']:
            raise ValueError('Runtime byte mismatch: ' + row['file'])
    implementation_rows = [{'file': row['file'], 'expected_sha256': row['sha256']} for row in sorted(rows, key=lambda row: row['file'])]
    implementation = hashlib.sha256(json.dumps(implementation_rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    if implementation != identity['implementation_sha256']:
        raise ValueError('Implementation identity changed')
    extension = extension_zip or root / identity['extension_archive']['file']
    archive_status = 'not_run'
    if extension.is_file():
        if sha(extension) != identity['extension_archive']['sha256'] or extension.stat().st_size != identity['extension_archive']['bytes']:
            raise ValueError('Original extension archive identity changed')
        with zipfile.ZipFile(extension) as archive:
            for name in ['blender_manifest.toml', *sorted(p.name for p in (root / 'tools/geometry_nodes_workflow_addon').glob('*.py'))]:
                if archive.read(name) != (root / 'tools/geometry_nodes_workflow_addon' / name).read_bytes():
                    raise ValueError('Extension member mismatch: ' + name)
        archive_status = 'passed'
    manifest = json.loads((root / 'skills/manifest.json').read_text(encoding='utf-8-sig'))
    skill_names = [entry['name'] for entry in manifest['skills']]
    if len(skill_names) != 5 or len(set(skill_names)) != 5:
        raise ValueError('Expected five distinct sibling skill directories')
    for name in skill_names:
        if not (root / 'skills' / name / 'SKILL.md').is_file():
            raise ValueError('Missing skill: ' + name)
    broken = []
    private = []
    checked_links = 0
    sensitive_patterns = [r'[A-Z]:[\\/](?:Users|Blender AI|Blender Models)[\\/]', r'\.dsh[\\/]memory-lancedb-pro', r'ghp_[A-Za-z0-9]{20,}', r'github_pat_[A-Za-z0-9_]{20,}', r'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----']
    for path in publication_files:
        if path.suffix not in ('.py', '.md', '.json', '.toml', '.yaml', '.yml', '.ps1', '.txt'):
            continue
        text = path.read_text(encoding='utf-8-sig')
        # The scanner describes its own patterns, rather than containing user data.
        if path.name != 'verify_distribution.py' and any(re.search(pattern, text, re.I) for pattern in sensitive_patterns):
            private.append(path.relative_to(root).as_posix())
        if path.suffix == '.md':
            for raw in re.findall(r'!?\[[^\]]+\]\(([^)]+)\)', text):
                target = raw.strip('<>')
                if re.match(r'^[a-z]+://', target) or target.startswith('#'):
                    continue
                target = target.split('#', 1)[0]
                checked_links += 1
                if not (path.parent / target).exists():
                    broken.append({'file': path.relative_to(root).as_posix(), 'target': target})
    if broken or private:
        raise ValueError(json.dumps({'broken_local_links': broken, 'private_pattern_files': private}, ensure_ascii=False))
    return {'ok': True, 'export_files': len(publication_files), 'runtime_files': len(rows), 'implementation_sha256': implementation, 'extension_archive': archive_status, 'skills': skill_names, 'local_links_checked': checked_links, 'private_pattern_matches': 0, 'scope': 'Reviewed file allowlist and finite content checks; not a security audit or a Blender production test'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--extension-zip', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.root.resolve(), args.extension_zip), ensure_ascii=False, indent=2))
    except Exception as error:
        print(json.dumps({'ok': False, 'error': str(error)}, ensure_ascii=False, indent=2))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
