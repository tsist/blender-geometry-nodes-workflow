# Export verification, 2026-10-07

This is a repository-management and distribution release. Extension **0.1.0** and the compatible CLI snapshot **0.55.0** keep their original running code, directory relationships and implementation identity. No submodule, runtime refactor, binary installation or global preference change is introduced.

## Relocated checkout execution

On Windows with Blender5.2.1 LTS / 9e2066aef7ef, the public checkout paths were used to run all three bundled JSON examples with independent jobs:

| Example | Background result | Independent reopen | Job ID |
| --- | --- | --- | --- |
| spiral-stair.json | passed | passed | b1f0a7496be3443b92e539db17951846 |
| curve-fence.json | passed | passed | e0f29432bfcf4ebc9b0d06a8f85183be |
| surface-scatter.json | passed | passed | 39da44212d594d7db03010f3ac6cf909 |

Each reported the original implementation SHA `3c9b76dfe6425401882bebdeb3d45568cfee5076d7cf8d3f61f84edb84d10762`. These checks validate the relocated source layout and portable requests; no new GUI installation or visual-quality guarantee is inferred. The original technical-scene/GUI evidence remains bounded as described in [VALIDATION.md](VALIDATION.md).

The public PowerShell launcher reported0.55.0 using an explicit existing Python; `geometry describe` and the common skill discovery helper found the actual standalone `geometry.run` contract without starting Blender. Runtime source inventory is 144 Python files. Geometry schemas are included along with the compatible generic schemas needed by the common discovery helper; other domain adapters retain their own dependencies.

## Distribution checks

The release builder uses [an explicit export file list](export-files.json), refuses local configuration names/escaping paths and does not enumerate arbitrary new files into the archives. A fixture reproduced the previous unrestricted-selector issue; the corrected selection excluded unlisted `.env`, `secrets.json` and private documentation, and rejected secret-name/parent-path/drive-path entries. No actual credential was used in this test.

Finite source/private-path checks and local Markdown references are checked by `scripts/verify_distribution.py`. This is not a complete security audit or OS file-access sandbox. The original extension ZIP and its seven runtime Python members are checked against the published relative identity ledger. Companion skill structure and installer collision behavior are verified separately before publication.

Source and skill ZIPs use sorted names, fixed archive metadata and the reviewed export list. Their SHA-256 values are in the release checksum file; the extension ZIP remains the original validated bytes. CI performs portable source/discovery checks only, and does not claim Linux Blender production verification.

Private audit logs, absolute machine paths, working memory, Wiki, personal configuration and production scenes are retained locally rather than placed in this repository or its release archives.
