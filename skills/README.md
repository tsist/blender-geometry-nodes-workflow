# Geometry workflow companion skills

This repository's first skill bundle is **0.1.0**, GPL-3.0-or-later. It contains Geometry Nodes **0.1.1**, public methodology **0.3.0**, and the previously public CLI/material/asset companion guides **0.2.0**. The latter three are unchanged; methodology adds the geometry routing corresponding to local guidance0.31.0. Keep all five directories as siblings so their references remain resolvable.

From the repository root:

```powershell
python scripts/install_skills.py --list
python scripts/install_skills.py --destination '<absolute-Codex-skill-directory>'
```

From an extracted `geometry-skills-0.1.0.zip` root:

```powershell
python install_skills.py --destination '<absolute-Codex-skill-directory>'
```

The installer refuses the entire copy when any same-named destination exists; compare versions and handle migration explicitly. It does not replace personal skills, download dependencies, configure accounts or install Blender/the CLI. Codex commonly uses `~/.codex/skills` when CODEX_HOME is unset; choose the actual absolute destination for the current host.

Set `BLENDERCTL_ROOT` to this software checkout, and `BLENDER_PATH` to the installed Blender executable. The Geometry skill reads current contracts from that checkout rather than a private machine path. Host WM/Wiki/MCP and image-generation tools are optional external capabilities, not bundled or assumed authorized. Other companion material/asset workflows keep their own plugins, optional Pillow and source/licensing rules; their presence in a skill package does not prove the geometry checkout bundles every optional runtime.

详见[公开技能说明](https://github.com/tsist/blender-geometry-nodes-workflow/blob/main/docs/SKILLS.md)。同级安装五个目录；已有同名目录拒绝复制，个人安装不自动覆盖。源码checkout与技能安装是两件事，BLENDERCTL_ROOT指本仓软件根，不指技能目录；独立技能ZIP不包含源码checkout的docs目录。
