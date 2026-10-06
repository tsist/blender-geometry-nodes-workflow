# Licensing and external runtimes

This repository's Geometry Nodes extension, compatible CLI snapshot, companion skills, schemas, examples and release tooling are distributed under **GPL-3.0-or-later**. See [LICENSE](LICENSE). Copyright 2026 Blender workflow contributors. The extension retains its original SPDX license declaration. The CLI snapshot and four common companion skills originate from the same project's publicly licensed blenderctl distribution; this repository changes neither their ownership nor optional runtime requirements.

External facilities are not bundled:

| Dependency | Purpose | Source / licensing |
| --- | --- | --- |
| Python 3.12+ | Host CLI and packaging tools | Python Software Foundation license; python.org |
| Blender, bpy, bmesh, mathutils and bpy_extras | Extension and background evaluation | Consult the exact Blender distribution and its GPL/component notices; blender.org |
| NumPy, native import/export modules, OpenUSD/pxr | Optional CLI domain facilities | Consult the installed Blender/distribution and component licenses |
| Pillow | Optional companion material skill image decoding | Consult the installed Pillow distribution |
| Blender MCP, native image tools and memory/Wiki | Optional host capabilities | Supplied and authorized separately by the user's agent host |

No third-party library implementation, Blender binary, user texture or asset library is vendored here. Optional domain modules in the complete runtime identity snapshot do not imply their external dependencies are installed or their operations are part of this geometry release's verified scope. Companion skills do not inherit private account permissions or configure external services.
