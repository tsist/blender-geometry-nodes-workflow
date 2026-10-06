# Companion skill installation and scope

See the [bundle instructions](../skills/README.md) and [manifest](../skills/manifest.json). Five sibling skill directories preserve cross-skill references: Geometry Nodes0.1.1, public methodology0.3.0, and unchanged previously public CLI/material/asset0.2.0.

Use the explicit installer destination and compare existing versions before any migration. The installer refuses existing directories before copying; no user skill is silently replaced. Source archives include the same skills, while the separate skill ZIP contains `skills/`, the installer and GPL license for convenient distribution. It does not include Blender or configure a CLI runtime, MCP bridge, image provider or persistent memory.

Configure the separately cloned source:

```powershell
$env:BLENDERCTL_ROOT = '<absolute-blender-geometry-nodes-workflow-checkout>'
$env:BLENDER_PATH = '<absolute-Blender-executable>'
python '<installed-skills>/blender-cli/scripts/discover.py' --root $env:BLENDERCTL_ROOT --command geometry.run --schema
```

For precise geometry discovery use the current checkout's `geometry describe` by operation/section. The generic helper describes source registration/classification; registration is not functional or visual certification. Actual geometry operation and session requirements are in the [contract](cli/几何节点工作流.md); original local scope and limitations are in [VALIDATION](VALIDATION.md).

Public adaptations remove personal absolute paths, fixed task identifiers and private Wiki/audit links. Local source skills and production rules are unchanged by export. The common three skill contents remain byte-identical to their prior public version; methodology only adds the geometry stage route. Six existing candidate methods are not promoted by publishing a new domain skill or by the three technical examples.
