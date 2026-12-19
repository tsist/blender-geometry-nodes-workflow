# Geometry Nodes Workflow

[中文说明](README.zh-CN.md)

A Blender extension and companion agent skills for creating, updating and inspecting editable Geometry Nodes graphs through verified CLI work units.

**Extension 0.1.1 · compatible blenderctl snapshot 0.55.0 · Geometry Nodes skill 0.1.1 · GPL-3.0-or-later.** Compatibility was verified on Windows for Blender **5.3.0 (02f0899d78e3)** and **5.2.1 LTS (9e2066aef7ef)**. [Validation scope](docs/VALIDATION.md)

## What it does

- Native JSON graph blueprints, interfaces, links, nested groups, static geometry and Repeat zones.
- Stable user wrapper and replaceable managed core; compatible public parameters and external user nodes are preserved.
- Explicit adoption, recursive isolation and sharing; each target in a same-file batch succeeds or rolls back independently.
- Graph, parameter, dependency and evaluated geometry inspection, with bounded field/instance/Repeat observations.
- Saved-file candidates and a current-session `capture → background run → independent reopen → baseline check → apply` workflow, including unsaved edits and external-change rejection.
- Three recipes: spiral stairs, curve fencing and surface scattering.

Simulation, Bake, full animation and cross-file batches are later work. Discovering a native node does not prove its effect; see [validation and limits](docs/VALIDATION.md).

## Download and install

The [v0.1.1 release](https://github.com/tsist/blender-geometry-nodes-workflow/releases/tag/v0.1.1) contains the extension ZIP, source ZIP, skill ZIP and SHA-256 checksums.

1. Install `geometry-nodes-workflow-0.1.1.zip` through Blender **Preferences → Extensions → Install from Disk**. Use the extension ZIP for Blender and the source ZIP for the CLI.
2. Clone or unpack this repository for the compatible CLI runtime. Python **3.12+** and a separately installed Blender are required; neither is bundled.
3. In the Geometry Workflow sidebar, set **CLI directory** to this checkout's absolute `tools/blenderctl` directory, and **New queue** to a new absolute directory. Start CLI Session. The seven installed extension Python files must match the snapshot; an unrelated or older CLI checkout is rejected.
4. Install the companion skills using the [skill instructions](docs/SKILLS.md). Existing skill directories are never overwritten by the installer.

The bundled CLI uses the same tools directory layout and adds version discovery for the 0.1.1 extension. It includes a compatible CLI snapshot for the geometry workflow, not a promise that every other CLI domain is bundled or verified. Optional material, sculpt and other domain facilities retain their own dependencies and contracts. The separate [blenderctl repository](https://github.com/tsist/blenderctl) remains unchanged by this release.

## First background run

From this checkout in PowerShell, set the actual Blender executable:

```powershell
$env:BLENDERCTL_ROOT = (Get-Location).Path
$env:BLENDER_PATH = '<absolute-path-to-blender.exe>'
# Optional when Python discovery needs an explicit interpreter:
# $env:BLENDERCTL_PYTHON = '<absolute-path-to-python.exe>'
./blenderctl.ps1 --version
./blenderctl.ps1 geometry describe
./blenderctl.ps1 --blender $env:BLENDER_PATH --jobs-dir (Join-Path $env:BLENDERCTL_ROOT 'runtime/stairs-jobs') --timeout 180 request (Join-Path $env:BLENDERCTL_ROOT 'examples/spiral-stair.json')
```

Read the JSON envelope and final report, including per-target results, independent reopening and artifact hashes. File existence and `status=applied` alone do not prove success. Global options precede subcommands. Explicit `--blender` is required outside the original portable runtime layout.

The three example requests create separate scenes without external resources. For existing files, provide the real source SHA and declared resource hashes; use separate job directories. See the [complete geometry contract](docs/cli/几何节点工作流.md) and the live `geometry describe --operation run --schema` output.

## Repository contents

- `tools/geometry_nodes_workflow_addon`: original extension source.
- `tools/blenderctl`: original compatible runtime snapshot.
- `skills`: the geometry skill and four previously public companion skills, kept as siblings.
- `docs/cli/schemas`: geometry request, manifest and report schemas.
- `examples`: three portable recipe requests.
- `scripts`: release checks and explicit skill installation.

No Blender binaries, personal configuration, working-memory records, private Wiki, asset library or production audit directory are distributed. [Third-party notices](THIRD_PARTY_NOTICES.md) describe external runtimes and licensing.

### Linux: build and reopen the bundled static recipes

Run `python3 scripts/linux_recipe.py --blender /absolute/path/to/blender --recipe spiral-stair --output-dir new-stair`. Choose `spiral-stair`, `curve-fence`, or `surface-scatter`. The command requires a **new** directory, uses the add-on’s editable node/parameter implementation, then reopens the saved file in a second background Blender. It compares the managed core, parameters, evaluated geometry counts and bounds. Keep the resulting .blend and both JSON reports. Supply numeric controls with e.g. `--parameters '{"steps":24,"height":4.5}'`. Values are checked against native parameter limits, read back and compared after reopen.

This fixed-recipe CLI does not consume existing user scenes or offer interactive sessions, simulation or arbitrary requests. The historical vendored CLI uses Windows transactions; this Linux entry point does not enable them.
