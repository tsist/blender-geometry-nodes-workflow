# SPDX-License-Identifier: GPL-3.0-or-later
"""Build repeatable source/skill archives while preserving an existing extension ZIP."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tomllib
import zipfile
from verify_distribution import export_files, verify


def archive(path, entries):
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as output:
        for source, name in sorted(entries, key=lambda item: item[1]):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            output.writestr(info, source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--extension-zip', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    extension = args.extension_zip.resolve()
    verify(root, extension)
    with (root / 'tools/geometry_nodes_workflow_addon/blender_manifest.toml').open('rb') as handle:
        version = tomllib.load(handle)['version']
    output = root / 'dist'
    output.mkdir(exist_ok=True)
    target = output / f'geometry-nodes-workflow-{version}.zip'
    if target.resolve() != extension:
        if target.exists() and target.read_bytes() != extension.read_bytes():
            raise RuntimeError('Refusing to replace a different extension archive')
        if not target.exists():
            shutil.copyfile(extension, target)
    files = export_files(root)
    source = output / f'geometry-nodes-workflow-source-{version}.zip'
    archive(source, [(path, 'blender-geometry-nodes-workflow/' + path.relative_to(root).as_posix()) for path in files])
    skill = output / f'geometry-skills-{version}.zip'
    skill_entries = [(path, path.relative_to(root).as_posix()) for path in files if path.is_relative_to(root / 'skills')]
    skill_entries.extend([(root / 'scripts/install_skills.py', 'install_skills.py'), (root / 'LICENSE', 'LICENSE')])
    archive(skill, skill_entries)
    rows = [{'file': path.name, 'bytes': path.stat().st_size, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()} for path in (target, source, skill)]
    (output / 'SHA256SUMS.txt').write_text(''.join(row['sha256'] + '  ' + row['file'] + '\n' for row in rows), encoding='utf-8')
    (output / 'release-manifest.json').write_text(json.dumps({'release': f'v{version}', 'files': rows}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'ok': True, 'files': rows}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
