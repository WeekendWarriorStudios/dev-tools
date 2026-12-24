"""Build and catalog the Colossus Rising Environmental Texture Library.

Pairs Quixel Megascans PBR texture sets (Meadow Pack, Wasteland, and future
packs such as Iceland Vol. 2 and Sandstone Desert) with Fluid Ninja Live
interactive surface/foliage output material templates.

Dual-mode execution:
  1. Offline / CLI (plain Python 3):
       python dev-tools/Python/build_env_texture_library.py
     Scans Content/ and writes a structured catalog manifest JSON at:
       dev-tools/env_texture_library_manifest.json
     No Unreal Editor required.

  2. Inside Unreal Editor (Python script / commandlet):
       Creates /Game/Environment/TextureLibrary/ folder layout and generates
       non-destructive MaterialInstanceConstant assets for each cataloged set
       (skipping assets that already exist; never duplicates 4K source maps).

Set BUILD_IN_EDITOR = True (or pass --create-assets in UE) to author assets.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONTENT_ROOT = PROJECT_ROOT / "Content"
MANIFEST_OUTPUT = PROJECT_ROOT / "dev-tools" / "env_texture_library_manifest.json"

LIBRARY_ROOT_UE = "/Game/Environment/TextureLibrary"
LIBRARY_SUBFOLDERS_UE = [
    "Base_Megascans",
    "NinjaLive_FlowAndMasks",
    "MasterMaterials",
    "MaterialInstances/Meadow",
    "MaterialInstances/Wasteland",
    "MaterialInstances/Sandstone",
    "Presets",
]

# Known Megascans content roots and their logical biome buckets.
# Additional packs (Iceland Vol. 2, Sandstone Desert) are auto-detected.
PACK_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("Meadow", re.compile(r"meadow", re.IGNORECASE)),
    ("Iceland", re.compile(r"iceland", re.IGNORECASE)),
    ("Sandstone", re.compile(r"sandstone|desert", re.IGNORECASE)),
    ("LavaField", re.compile(r"lava", re.IGNORECASE)),
    ("Wasteland", re.compile(r"wasteland|megascans_[24]k", re.IGNORECASE)),
]

# Role matching for Megascans texture naming conventions (case-insensitive).
ROLE_SUFFIXES: List[Tuple[str, str]] = [
    ("Normal", r"(?:_normal(?:lod\d+)?|_nrm|_n)$"),
    ("Albedo", r"(?:_albedo|_base_?color|_diffuse|_diff|_bc|_d)$"),
    ("Roughness", r"(?:_roughness|_rough|_r)$"),
    ("Displacement", r"(?:_displacement|_disp|_height|_h)$"),
    ("AO", r"(?:_ao|_ambient_?occlusion)$"),
    ("Opacity", r"(?:_opacity|_alpha|_mask)$"),
    ("Translucency", r"(?:_translucency|_trans)$"),
    ("Specular", r"(?:_specular|_spec)$"),
]

# Fluid Ninja Live template mappings per (biome, category, keyword)
NINJA_TEMPLATES: Dict[str, str] = {
    "meadow_ground": "/Game/FluidNinjaLive/OutputMaterials/Surface_Various/MI_Mud1_WorldSpace",
    "meadow_foliage": "/Game/FluidNinjaLive/OutputMaterials/Surface_Various/MI_Grass7_Pale_InputDirectlyDefined_WindMasked",
    "wasteland_mud": "/Game/FluidNinjaLive/OutputMaterials/Surface_Various/MI_Mud1_WorldSpace",
    "wasteland_clay": "/Game/FluidNinjaLive/OutputMaterials/CompositeExamples_SURFACE/MI_Mud_SwampLands",
    "wasteland_dirt": "/Game/FluidNinjaLive/OutputMaterials/CompositeExamples_SURFACE/MI_Sand_Desert3Mountain_WetMapped_Ash",
    "wasteland_sand": "/Game/FluidNinjaLive/OutputMaterials/Surface_Various/MI_Sand_Desert3",
    "wasteland_rock": "/Game/FluidNinjaLive/OutputMaterials/CompositeExamples_SURFACE/MI_Sand_Desert3Mountain_WetMapped_Grainy",
    "iceland_default": "/Game/FluidNinjaLive/OutputMaterials/Surface_Various/MI_Sand_Wetlands1_CoastFlat",
    "sandstone_default": "/Game/FluidNinjaLive/OutputMaterials/CompositeExamples_SURFACE/MI_Sandy_SeaCoastMountain_Composite1_WetMapped_v2",
    "lava_default": "/Game/FluidNinjaLive/OutputMaterials/Surface_Various/MI_Lava5_dual_worldspace_spotted_sea_v1",
    "fallback_surface": "/Game/FluidNinjaLive/OutputMaterials/Base/M_NinjaOutput_BaseMaterial_SURFACE",
}

RES_RE = re.compile(r"_(1K|2K|4K|8K)_", re.IGNORECASE)
IGNORE_FOLDERS = {"Collections", "Developers", "FluidNinjaLive", "UltraDynamicSky", "Environment"}


def detect_biome(top_folder: str) -> Optional[str]:
    if top_folder in IGNORE_FOLDERS:
        return None
    for biome, pattern in PACK_PATTERNS:
        if pattern.search(top_folder):
            return biome
    if "megascans" in top_folder.lower():
        return "Unclassified"
    return None


def parse_texture_asset(stem: str) -> Tuple[Optional[str], Optional[str], str]:
    """Return (role, group_id, resolution) from a texture asset filename stem."""
    role: Optional[str] = None
    matched_end = len(stem)
    for role_name, regex in ROLE_SUFFIXES:
        m = re.search(regex, stem, re.IGNORECASE)
        if m:
            role = role_name
            matched_end = m.start()
            break
    if role is None:
        return None, None, "Unknown"

    res = "Unknown"
    res_match = RES_RE.search(stem)
    if res_match:
        res = res_match.group(1).upper()

    group_id = stem[:matched_end]
    group_id = re.sub(r"_(1K|2K|4K|8K)$", "", group_id, flags=re.IGNORECASE)
    return role, group_id, res


def classify_category(rel_parts: Tuple[str, ...]) -> str:
    joined = "/".join(rel_parts).lower()
    if "billboard" in joined:
        return "Billboard"
    if "scatter_3d" in joined:
        return "Scatter3D"
    if "3d_asset" in joined:
        return "3DAsset"
    if "ground_material" in joined or "/surface/" in f"/{joined}/":
        return "Surface"
    if "atlas" in joined:
        return "FoliageAtlas"
    return "Surface"


def select_ninja_template(biome: str, category: str, folder_name: str) -> str:
    name = folder_name.lower()
    if biome == "Meadow":
        if category in ("FoliageAtlas", "Billboard"):
            return NINJA_TEMPLATES["meadow_foliage"]
        return NINJA_TEMPLATES["meadow_ground"]
    if biome == "Wasteland":
        if category in ("3DAsset", "Scatter3D"):
            return NINJA_TEMPLATES["wasteland_rock"]
        if "mud" in name:
            return NINJA_TEMPLATES["wasteland_mud"]
        if "clay" in name:
            return NINJA_TEMPLATES["wasteland_clay"]
        if "sand" in name:
            return NINJA_TEMPLATES["wasteland_sand"]
        return NINJA_TEMPLATES["wasteland_dirt"]
    if biome == "Iceland":
        return NINJA_TEMPLATES["iceland_default"]
    if biome == "Sandstone":
        return NINJA_TEMPLATES["sandstone_default"]
    if biome == "LavaField":
        return NINJA_TEMPLATES["lava_default"]
    return NINJA_TEMPLATES["fallback_surface"]


def to_ue_object_path(uasset_path: Path) -> str:
    rel = uasset_path.relative_to(CONTENT_ROOT).with_suffix("")
    package = "/Game/" + "/".join(rel.parts)
    return f"{package}.{uasset_path.stem}"


def scan_content_packs() -> Dict:
    detected_packs: Dict[str, List[str]] = {}
    sets: Dict[str, Dict] = {}

    for entry in sorted(CONTENT_ROOT.iterdir()):
        if not entry.is_dir():
            continue
        biome = detect_biome(entry.name)
        if biome is None:
            continue
        detected_packs.setdefault(biome, []).append(entry.name)

        for uasset in entry.rglob("*.uasset"):
            rel_parts = uasset.relative_to(CONTENT_ROOT).parts
            if any(part.lower() == "master_materials" for part in rel_parts):
                continue
            role, group_id, res = parse_texture_asset(uasset.stem)
            if role is None or group_id is None:
                continue

            category = classify_category(rel_parts)
            # Parent folder usually carries the human-readable Megascans asset name.
            folder_name = uasset.parent.name
            if folder_name.lower() in ("atlas", "billboard", "textures"):
                folder_name = uasset.parent.parent.name if folder_name.lower() == "textures" else uasset.parent.parent.parent.name

            key = f"{biome}:{category}:{folder_name}:{group_id}:{res}"
            record = sets.setdefault(
                key,
                {
                    "id": group_id,
                    "name": folder_name,
                    "biome": biome,
                    "pack_folder": entry.name,
                    "category": category,
                    "resolution": res,
                    "ninja_template": select_ninja_template(biome, category, folder_name),
                    "target_mi_name": f"MI_Env_{biome}_{folder_name}_{res}",
                    "target_mi_folder": f"{LIBRARY_ROOT_UE}/MaterialInstances/{biome}",
                    "maps": {},
                },
            )
            record["maps"][role] = to_ue_object_path(uasset)

    # Sort deterministically and compute summary counts
    ordered_sets = sorted(sets.values(), key=lambda r: (r["biome"], r["category"], r["name"], r["resolution"]))

    summary: Dict[str, Dict[str, int]] = {}
    for s in ordered_sets:
        bucket = summary.setdefault(s["biome"], {"total_sets": 0, "4K": 0, "2K": 0, "other": 0})
        bucket["total_sets"] += 1
        if s["resolution"] == "4K":
            bucket["4K"] += 1
        elif s["resolution"] == "2K":
            bucket["2K"] += 1
        else:
            bucket["other"] += 1

    return {
        "schema_version": 1,
        "library_root_ue": LIBRARY_ROOT_UE,
        "detected_packs": detected_packs,
        "pending_packs": [],
        "summary": summary,
        "total_texture_sets": len(ordered_sets),
        "texture_sets": ordered_sets,
    }


def write_manifest(manifest: Dict, output_path: Path = MANIFEST_OUTPUT) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)


def ensure_ue_directories() -> None:
    import unreal  # type: ignore

    unreal.EditorAssetLibrary.make_directory(LIBRARY_ROOT_UE)
    for sub in LIBRARY_SUBFOLDERS_UE:
        unreal.EditorAssetLibrary.make_directory(f"{LIBRARY_ROOT_UE}/{sub}")


def create_ue_material_instances(manifest: Dict, skip_billboards: bool = True, prefer_4k: bool = True) -> None:
    """Create non-destructive MaterialInstanceConstant assets inside Unreal Editor."""
    import unreal  # type: ignore

    ensure_ue_directories()
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat_lib = unreal.MaterialEditingLibrary

    # Track highest resolution seen per (biome, category, name) if prefer_4k
    chosen: Dict[Tuple[str, str, str], Dict] = {}
    for item in manifest["texture_sets"]:
        if skip_billboards and item["category"] == "Billboard":
            continue
        k = (item["biome"], item["category"], item["name"])
        prev = chosen.get(k)
        if prev is None:
            chosen[k] = item
        elif prefer_4k and item["resolution"] == "4K" and prev["resolution"] != "4K":
            chosen[k] = item

    created = 0
    skipped = 0
    failed = 0
    inspected_templates = set()

    for item in chosen.values():
        folder = item["target_mi_folder"]
        name = re.sub(r"[^A-Za-z0-9_]", "_", item["target_mi_name"])
        asset_path = f"{folder}/{name}"

        if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
            skipped += 1
            continue

        parent = unreal.load_asset(item["ninja_template"])
        if parent is None:
            unreal.log_warning(f"EnvTextureLibrary: missing parent template {item['ninja_template']} for {name}")
            failed += 1
            continue

        if item["ninja_template"] not in inspected_templates:
            inspected_templates.add(item["ninja_template"])
            tex_params = [str(p) for p in mat_lib.get_texture_parameter_names(parent)]
            print(f"EnvTextureLibrary: template {item['ninja_template']} texture params = {tex_params}")

        unreal.EditorAssetLibrary.make_directory(folder)
        mi = asset_tools.create_asset(
            name,
            folder,
            unreal.MaterialInstanceConstant,
            unreal.MaterialInstanceConstantFactoryNew(),
        )
        if mi is None:
            unreal.log_error(f"EnvTextureLibrary: failed to create {asset_path}")
            failed += 1
            continue

        mi.set_editor_property("parent", parent)

        # Best-effort texture parameter binding for common Fluid Ninja / Megascans names
        param_aliases = {
            "Albedo": ("Albedo", "BaseColor", "BaseColorMap", "Diffuse", "DetailMap"),
            "Normal": ("Normal", "NormalMap", "DetailNormal"),
            "Roughness": ("Roughness", "RoughnessMap"),
            "Displacement": ("Displacement", "Height", "HeightMap"),
            "Opacity": ("Opacity", "OpacityMask"),
        }
        for role, tex_path in item["maps"].items():
            tex = unreal.load_asset(tex_path)
            if tex is None:
                continue
            for param_name in param_aliases.get(role, (role,)):
                if mat_lib.set_material_instance_texture_parameter_value(mi, param_name, tex):
                    break

        unreal.EditorAssetLibrary.save_loaded_asset(mi)
        created += 1

    unreal.log(f"EnvTextureLibrary: finished ({created} created, {skipped} skipped, {failed} failed)")


def main() -> None:
    manifest = scan_content_packs()
    write_manifest(manifest)

    print(f"Wrote manifest: {MANIFEST_OUTPUT}")
    print(f"Detected packs: {json.dumps(manifest['detected_packs'])}")
    print(f"Pending packs:  {manifest['pending_packs']}")
    print(f"Total texture sets: {manifest['total_texture_sets']}")
    for biome, stats in sorted(manifest["summary"].items()):
        print(f"  - {biome}: {stats['total_sets']} sets (4K={stats['4K']}, 2K={stats['2K']}, other={stats['other']})")

    in_unreal = False
    try:
        import unreal  # type: ignore  # noqa: F401
        in_unreal = True
    except ImportError:
        in_unreal = False

    if in_unreal and ("--create-assets" in sys.argv or os.environ.get("ENV_LIB_CREATE_ASSETS") == "1"):
        create_ue_material_instances(manifest)


if __name__ == "__main__":
    main()
