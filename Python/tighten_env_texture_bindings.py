"""Clear ghost texture overrides and tighten every /Game/Environment/TextureLibrary
MaterialInstanceConstant to the exact exposed Fluid Ninja Live parameter slots.

Also enables real built-in Fluid Ninja Live static switches where supported:
  - TilingInWorldSpace = True (reduces repetition / world-aligned tiling)
  - ParallaxMapping = True (POM driven by Displacement -> TileMap1)
  - UseDedicatedTextureForRoughness = True (when RoughnessMap is bound)
  - 2ndLayerUseTexture = True (on EXAMPLE3 composite materials)

Writes verification summary to:
  dev-tools/env_texture_param_tighten_report.json
"""

import json
from pathlib import Path
import unreal

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = PROJECT_ROOT / "dev-tools" / "env_texture_library_manifest.json"
REPORT_PATH = PROJECT_ROOT / "dev-tools" / "env_texture_param_tighten_report.json"
LIB_ROOT = "/Game/Environment/TextureLibrary/MaterialInstances"


def build_manifest_lookup():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    lookup = {}
    for item in manifest["texture_sets"]:
        if item["category"] == "Billboard":
            continue
        import re
        name = re.sub(r"[^A-Za-z0-9_]", "_", item["target_mi_name"])
        lookup[name] = item["maps"]
    return lookup


def choose_slot_bindings(valid_tex_params, maps):
    """Map Megascans roles to exact exposed Fluid Ninja Live texture parameter names."""
    bindings = {}

    # Foliage base material: Albedo, Normal, Opacity
    if "Albedo" in valid_tex_params and "Albedo" in maps:
        bindings["Albedo"] = maps["Albedo"]
    if "Normal" in valid_tex_params and "Normal" in maps:
        bindings["Normal"] = maps["Normal"]
    if "Opacity" in valid_tex_params and "Opacity" in maps:
        bindings["Opacity"] = maps["Opacity"]

    # Composite Example 3 (MI_Mud_SwampLands): 2ndLayerAlbedo, 2ndLayerNormals
    if "2ndLayerAlbedo" in valid_tex_params and "Albedo" in maps:
        bindings["2ndLayerAlbedo"] = maps["Albedo"]
    if "2ndLayerNormals" in valid_tex_params and "Normal" in maps:
        bindings["2ndLayerNormals"] = maps["Normal"]

    # Composite Example 2 wetmapped (MI_Sand_Desert3Mountain_WetMapped_*): Texture
    if "Texture" in valid_tex_params and "Albedo" in maps:
        bindings["Texture"] = maps["Albedo"]

    # Surface/Composite height relief -> TileMap1 (and TileMap2 on wetmapped)
    height_tex = maps.get("Displacement") or maps.get("Albedo")
    if "TileMap1" in valid_tex_params and height_tex:
        bindings["TileMap1"] = height_tex
    if "TileMap2" in valid_tex_params and "Displacement" in maps and "Texture" in valid_tex_params:
        bindings["TileMap2"] = maps["Displacement"]

    # Dedicated roughness map
    if "RoughnessMap" in valid_tex_params and "Roughness" in maps:
        bindings["RoughnessMap"] = maps["Roughness"]

    return bindings


def choose_switches(valid_switches, bindings):
    desired = {}
    if "TilingInWorldSpace" in valid_switches:
        desired["TilingInWorldSpace"] = True
    if "ParallaxMapping" in valid_switches and "TileMap1" in bindings:
        desired["ParallaxMapping"] = True
    if "UseDedicatedTextureForRoughness" in valid_switches and "RoughnessMap" in bindings:
        desired["UseDedicatedTextureForRoughness"] = True
    if "2ndLayerUseTexture" in valid_switches and "2ndLayerAlbedo" in bindings:
        desired["2ndLayerUseTexture"] = True
    return desired


def run():
    lookup = build_manifest_lookup()
    mat_lib = unreal.MaterialEditingLibrary
    mi_paths = sorted(unreal.EditorAssetLibrary.list_assets(LIB_ROOT, recursive=True, include_folder=False))

    total_cleared = 0
    total_bound = 0
    total_switches = 0
    missing_from_manifest = []
    details = []

    for path in mi_paths:
        mi = unreal.load_asset(path)
        if not isinstance(mi, unreal.MaterialInstanceConstant):
            continue

        mi_name = mi.get_name()
        maps = lookup.get(mi_name)
        if not maps:
            missing_from_manifest.append(mi_name)
            continue

        parent = mi.get_editor_property("parent")
        if not parent:
            continue

        valid_tex = {str(p) for p in mat_lib.get_texture_parameter_names(parent)}
        valid_sw = {str(p) for p in mat_lib.get_static_switch_parameter_names(parent)}

        # Clear all old (including ghost) texture overrides
        prev_overrides = mi.get_editor_property("texture_parameter_values")
        cleared = len(prev_overrides)
        total_cleared += cleared
        mi.set_editor_property("texture_parameter_values", [])

        # Apply only real, verified bindings
        bindings = choose_slot_bindings(valid_tex, maps)
        applied_bindings = {}
        for param_name, tex_path in bindings.items():
            tex = unreal.load_asset(tex_path)
            if tex:
                mat_lib.set_material_instance_texture_parameter_value(mi, param_name, tex)
                applied_bindings[param_name] = tex_path
                total_bound += 1

        # Apply supported built-in Fluid Ninja Live static switches (POM, world-space tiling, roughness, 2nd layer)
        switches = choose_switches(valid_sw, applied_bindings)
        for sw_name, sw_val in switches.items():
            mat_lib.set_material_instance_static_switch_parameter_value(mi, sw_name, sw_val)
            total_switches += 1

        mat_lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)

        details.append({
            "asset": mi_name,
            "parent": parent.get_name(),
            "cleared_overrides": cleared,
            "bound_textures": applied_bindings,
            "enabled_switches": switches,
        })

    report = {
        "total_mi_processed": len(details),
        "total_ghost_and_old_overrides_cleared": total_cleared,
        "total_verified_texture_bindings": total_bound,
        "total_static_switches_enabled": total_switches,
        "missing_from_manifest": missing_from_manifest,
        "details": details,
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    unreal.log_warning(
        f"EnvTextureTighten: {len(details)} MIs updated | cleared={total_cleared} | "
        f"bound={total_bound} | switches={total_switches} | missing={len(missing_from_manifest)}"
    )


run()
