# SPDX-License-Identifier: GPL-3.0-or-later
"""Build one bundled static recipe in a new directory; verify it in a second Blender."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RECIPES = ("spiral-stair", "curve-fence", "surface-scatter")


def worker(stage, recipe, output, report, overrides):
    import bpy
    sys.path.insert(0, str(ROOT / "tools"))
    from geometry_nodes_workflow_addon import core, inspection
    if bpy.app.version[:2] != (5, 3):
        raise ValueError("This entry point qualifies Blender 5.3.x only")
    manifest = json.loads((ROOT / "examples" / (recipe + ".json")).read_text())["params"]["manifest"]
    target, = manifest["targets"]
    values = json.loads(overrides)
    from geometry_nodes_workflow_addon.recipes import recipe_defaults
    defaults = recipe_defaults(target["recipe"])
    for key, value in values.items():
        default = defaults.get(key)
        if (type(default) not in (float, int) or type(value) not in (float, int)
                or not math.isfinite(value) or (type(default) is int and type(value) is not int)):
            raise ValueError(f"Expected a numeric parameter declared by this recipe: {key}")
    target["parameters"] = values
    if stage == "build":
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.name = manifest["initial_scene"]
        core.apply_target(target)
    state = inspection.inspect_target(target["object"], target["modifier"])
    binding, geometry = state["binding"], state["evaluated"]
    for key, value in values.items():
        if not math.isclose(binding["parameters"][key], value, rel_tol=1e-6, abs_tol=1e-7):
            raise RuntimeError(f"Requested value not retained: {key}")
    if not binding["managed"] or binding["core_dirty"] or binding["target_id"] != target["id"]:
        raise RuntimeError("Expected the clean editable recipe binding")
    if geometry["attribute_health"]["status"] != "passed" or not geometry["bounds"]:
        raise RuntimeError("Expected finite evaluated geometry")
    if not (geometry["faces"] > 0 or geometry["instances"]["count"] > 0):
        raise RuntimeError("Empty evaluated recipe")
    result = {"recipe": recipe, "core": binding["core_sha256"], "parameters": binding["parameters"],
              "faces": geometry["faces"], "vertices": geometry["vertices"],
              "instances": geometry["instances"]["count"], "bounds": geometry["bounds"]}
    if stage == "build":
        if bpy.ops.wm.save_as_mainfile(filepath=output) != {"FINISHED"}:
            raise RuntimeError("Failed to save")
    Path(report).write_text(json.dumps(result, sort_keys=True), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--recipe", required=True, choices=RECIPES)
    parser.add_argument("--parameters", default="{}", help='JSON object of numeric recipe controls, e.g. {"steps":24}')
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    try:
        values = json.loads(args.parameters)
        if not isinstance(values, dict):
            raise ValueError("expected an object")
    except (ValueError, TypeError) as exc:
        parser.error(f"Invalid --parameters: {exc}")
    binary = args.blender.resolve(strict=True)
    dest = args.output_dir.resolve()
    dest.mkdir(mode=0o700, exist_ok=False)
    project = dest / (args.recipe + ".blend")
    with tempfile.TemporaryDirectory(prefix="gn-linux-") as temp:
        env = dict(os.environ, BLENDER_USER_RESOURCES=temp, PYTHONNOUSERSITE="1")
        for stage in ("build", "reopen"):
            report = dest / (stage + ".json")
            cmd = [str(binary), "--background", "--factory-startup", "--disable-autoexec", "-t", "2"]
            if stage == "reopen":
                cmd.append(str(project))
            subprocess.run(cmd + ["--python-exit-code", "1", "--python", __file__, "--",
                                  stage, args.recipe, str(project), str(report), json.dumps(values)], check=True, env=env)
    build, reopen = [json.loads((dest / (key + ".json")).read_text()) for key in ("build", "reopen")]
    if build != reopen:
        raise RuntimeError("Saved recipe changed on independent reopening")
    print(json.dumps({"verified": True, "sha256": hashlib.sha256(project.read_bytes()).hexdigest(), **reopen}))


if __name__ == "__main__":
    if "bpy" in sys.modules:
        worker(*sys.argv[sys.argv.index("--") + 1:])
    else:
        main()
