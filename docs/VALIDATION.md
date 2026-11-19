# Validation and release scope

## Blender 5.3 compatibility

Geometry Nodes Workflow 0.1.1 was installed into separate Windows profiles for Blender 5.3.0 (`02f0899d78e3`) and 5.2.1 LTS (`9e2066aef7ef`). Each profile enabled the extension after a separate launch. The bundled CLI's spiral stair, curve fence and surface scatter requests built and evaluated their editable geometry, saved new files and passed independent reopening on both versions. These checks cover the public static and Repeat workflow. The public snapshot continues to use manifest 1.0.

See the old release tag for the original 0.1.0 archive and runtime identity. The current archive and implementation fingerprints are in [the runtime ledger](runtime-identity.json).

## Original 0.1.0 release

The original local stage was accepted on 2026-10-06 with Blender **5.2.1 LTS / 9e2066aef7ef**, CLI **0.55.0** and Geometry Nodes Workflow **0.1.0**. Users reviewed the three technical examples and parameter comparisons. That acceptance is separate from machine validation and does not imply manual testing of every UI button or arbitrary parameters.

## Original bounded evidence

- 35 core checks covered interfaces, migration, wrappers/user regions, adoption, nested isolation, explicit sharing and actual evaluation.
- Both modifier input API paths worked; interface rename/move retained identifiers while deletion/recreation changed them.
- CLI tests covered partial batches, source/resource identity rejection, consumers, cancellation/lock release, checkpoints and resuming the same manifest.
- Current-session clean and dirty three-target chains completed capture, public background run, independent reopen and apply. Original external curve references and filepath/selection/active/dirty state were preserved; external user layout changes and installed-source drift were refused.
- Twelve new/existing dependency-reference cases passed without suffix-based name guessing.
- Twelve production generation/parameter jobs passed. Six editable technical scenes were independently reopened and rendered; geometry, parameters and three contrast views were observed.
- An independent non-recipe Repeat graph exercise checked creation, intermediate observations, parameter changes and incompatible migration rejection.

The original production audit, working-memory records and private Wiki remain local. This public summary reports their bounded results; the portable examples and release checks offer independently runnable starting points. Publishing unchanged source does not turn the local evidence into cross-platform validation.

## Important limits

- Discovering 360 createable native nodes proves registration/default creation, not every effect.
- Simulation, Bake, full animation, cross-file batches and other Blender/platform versions require separate work.
- Observations are bounded samples. A VIEWPORT dependency-graph report is distinct from an actual RENDER image. Synthetic instance PointCloud `position` RNA is unsupported on the tested version; actual origins use `instance_transform.value.translation`.
- Real external-library mapping and newly created Mesh material-slot mapping branches were not separately tested. The OBJ example had no MTL; static file declarations do not prove every sidecar closure or OS file sandbox.
- Start/Stop operators and the connected Stop panel were verified; a standalone Start-button visual check was not completed. Four old prototype processes were later absent, but closure receipts/new pre-exit snapshots were missing. No safe-close claim is inferred from that absence.
- Resource sampling was limited: observed job-tree RSS about451–455MiB, private memory about516–526MiB. It was neither a hard quota nor a full-lifecycle peak; GPU usage and overall development time were not measured. No general speedup claim is made.

## Reproduce from this checkout

Run `python scripts/verify_distribution.py --root .` for source identity, extension archive, local skill links and export-content checks. Then run the portable examples with an explicitly chosen Blender and independent job directories as documented in [README](../README.md). Inspect the JSON report and independent reopen results; parameter tests must compare actual outputs.

The original v0.1.0 CLI fingerprint was

`3c9b76dfe6425401882bebdeb3d45568cfee5076d7cf8d3f61f84edb84d10762`

The original v0.1.0 extension archive SHA-256 was

`eeb0143fd1657abf5f4e275ad152575015a37fb2a4998560d9b6bbaf7218b832`

Release export checks and a relocated-checkout smoke test are documented in [release verification](RELEASE_VERIFICATION.md), with relative evidence summaries rather than the private original audit.
