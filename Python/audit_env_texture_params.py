"""Audit exact exposed parameters on the Fluid Ninja Live parent templates
used by /Game/Environment/TextureLibrary/MaterialInstances/*.

Writes structured JSON output to:
  dev-tools/env_texture_param_audit.json

Run via UnrealEditor-Cmd:
  UnrealEditor-Cmd.exe ColossusRising.uproject -run=pythonscript -script=...
"""

import json
from pathlib import Path
import unreal

PROJECT_ROOT = Path(__file__).resolve().parents[2]
AUDIT_OUTPUT = PROJECT_ROOT / "dev-tools" / "env_texture_param_audit.json"
LIB_ROOT = "/Game/Environment/TextureLibrary/MaterialInstances"

TEMPLATES = [
    "/Game/FluidNinjaLive/OutputMaterials/Surface_Various/MI_Mud1_WorldSpace",
    "/Game/FluidNinjaLive/OutputMaterials/Surface_Various/MI_Grass7_Pale_InputDirectlyDefined_WindMasked",
    "/Game/FluidNinjaLive/OutputMaterials/CompositeExamples_SURFACE/MI_Mud_SwampLands",
    "/Game/FluidNinjaLive/OutputMaterials/CompositeExamples_SURFACE/MI_Sand_Desert3Mountain_WetMapped_Ash",
    "/Game/FluidNinjaLive/OutputMaterials/Surface_Various/MI_Sand_Desert3",
    "/Game/FluidNinjaLive/OutputMaterials/CompositeExamples_SURFACE/MI_Sand_Desert3Mountain_WetMapped_Grainy",
]


def get_parent_chain(asset):
    chain = []
    cur = asset
    seen = set()
    while cur and cur.get_path_name() not in seen:
        seen.add(cur.get_path_name())
        chain.append(f"{cur.get_class().get_name()}: {cur.get_path_name()}")
        if isinstance(cur, unreal.MaterialInstance):
            cur = cur.get_editor_property("parent")
        else:
            break
    return chain


def run():
    mat_lib = unreal.MaterialEditingLibrary
    template_reports = {}

    for tpl_path in TEMPLATES:
        asset = unreal.load_asset(tpl_path)
        if not asset:
            template_reports[tpl_path] = {"error": "failed to load"}
            continue

        tex_params = {}
        for p in mat_lib.get_texture_parameter_names(asset):
            name = str(p)
            val = mat_lib.get_material_instance_texture_parameter_value(asset, name) if isinstance(asset, unreal.MaterialInstance) else None
            tex_params[name] = val.get_path_name() if val else None

        scalar_params = [str(p) for p in mat_lib.get_scalar_parameter_names(asset)]
        vector_params = [str(p) for p in mat_lib.get_vector_parameter_names(asset)]
        switch_params = [str(p) for p in mat_lib.get_static_switch_parameter_names(asset)]

        template_reports[tpl_path] = {
            "class": asset.get_class().get_name(),
            "parent_chain": get_parent_chain(asset),
            "texture_parameters": tex_params,
            "scalar_parameters": sorted(scalar_params),
            "vector_parameters": sorted(vector_params),
            "static_switch_parameters": sorted(switch_params),
        }

    # Check every generated MI_* asset for actual overridden texture params
    mi_assets = unreal.EditorAssetLibrary.list_assets(LIB_ROOT, recursive=True, include_folder=False)
    mi_summary = {
        "total_mi_assets": len(mi_assets),
        "with_texture_overrides": 0,
        "without_texture_overrides": 0,
        "by_template": {},
    }

    for path in sorted(mi_assets):
        mi = unreal.load_asset(path)
        if not isinstance(mi, unreal.MaterialInstanceConstant):
            continue
        parent = mi.get_editor_property("parent")
        parent_path = parent.get_path_name().split(".")[0] if parent else "None"
        overrides = mi.get_editor_property("texture_parameter_values")
        bound = {}
        for ov in overrides:
            info = ov.get_editor_property("parameter_info")
            val = ov.get_editor_property("parameter_value")
            bound[str(info.get_editor_property("name"))] = val.get_path_name() if val else None

        if bound:
            mi_summary["with_texture_overrides"] += 1
        else:
            mi_summary["without_texture_overrides"] += 1

        bucket = mi_summary["by_template"].setdefault(parent_path, {"count": 0, "bound_keys": set(), "samples": []})
        bucket["count"] += 1
        for k in bound:
            bucket["bound_keys"].add(k)
        if len(bucket["samples"]) < 2:
            bucket["samples"].append({"asset": path, "bound": bound})

    # Convert sets to sorted lists for JSON
    for bucket in mi_summary["by_template"].values():
        bucket["bound_keys"] = sorted(bucket["bound_keys"])

    report = {
        "templates": template_reports,
        "generated_mi_audit": mi_summary,
    }
    AUDIT_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_OUTPUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    unreal.log_warning(f"EnvTextureParamAudit: wrote {AUDIT_OUTPUT} ({mi_summary['total_mi_assets']} MIs, {mi_summary['with_texture_overrides']} with overrides, {mi_summary['without_texture_overrides']} without)")


run()
