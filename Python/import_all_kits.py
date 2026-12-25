"""Imports the remaining Blender library kits (BuildingKits, InfrustructureKits, FoliageKits) into /Game/ColossusRising/Kits.

    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound

Environment variables:
  BLENDER_ASSETS   Root folder (default: C:\\Users\\pruss\\My Drive\\BlenderAssets)
  KIT_ONLY         Comma-separated kit names to import (e.g. "PipeKit,PowerGridKit,IndustrialKit"). Empty = all.
  KIT_SKIP         Comma-separated kit names to skip.
  TRANSPORT_SHARD  "i/N" to import every Nth mesh (requires materials already created, or run without it first).
  TRANSPORT_REFRESH=1  Re-import meshes that already exist.
  KIT_MATERIALS_ONLY=1 Only create material instances and exit.

Already imported by dedicated scripts (skipped by default unless named in KIT_ONLY):
  PortKit, NuclearKit, DamageKit (import_infrastructure_kits.py)
  TrainKit_v2, AirportKit, VehicleKit, MotorCycleKit, ATVKit (import_transport_kits.py)
"""

import glob
import json
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["KITS_AS_MODULE"] = "1"
import import_transport_kits as kits

BASE = os.environ.get("BLENDER_ASSETS", r"C:\Users\pruss\My Drive\BlenderAssets")
ONLY_KITS = {x.strip() for x in os.environ.get("KIT_ONLY", "").split(",") if x.strip()}
SKIP_KITS = {x.strip() for x in os.environ.get("KIT_SKIP", "").split(",") if x.strip()}
ALREADY_IMPORTED = {"PortKit", "NuclearKit", "DamageKit"}
SKIP_INTERIOR_CATEGORIES = {
    "Interior", "Interiors", "Furniture", "Seating", "Retail", "Office",
    "FractureChunks", "FieldProxies", "CollisionProxies", "Overlays", "SkeletalDamage",
}

# (dest_name, relative_dir_under_BASE, preferred_manifest_name_or_None)
KIT_SOURCES = (
    # BuildingKits
    ("ArtisticBuildings", "BuildingKits/ArtisticBuildingsKit/FBX", "ArtDistrictKit_manifest.json"),
    ("Cabins", "BuildingKits/CabinsKit/FBX", "CabinsKit_manifest_asbuilt.json"),
    ("ConstructionSite", "BuildingKits/ConstructionSite", "ConstructionSiteKit_manifest.json"),
    ("Farm", "BuildingKits/FarmKit/FBX", "FarmKit_manifest_asbuilt.json"),
    ("FinancialDistrict", "BuildingKits/FinancialDistrictKit/FBX", "FinancialDistrictKit_manifest.json"),
    ("Industrial", "BuildingKits/IndustrialKit/FBX", "IndustrialDistrictKit_manifest.json"),
    ("ParkingGarage", "BuildingKits/ParkingGarageKit", "ParkingGarageKit_manifest.json"),
    ("Suburban", "BuildingKits/SuburbanKit/FBX", "SuburbanKit_manifest.json"),
    ("Urban", "BuildingKits/UrbanKit/FBX", "UrbanKit_manifest.json"),
    ("Veyrion", "BuildingKits/VeyrionKit/FBX", "CorporationKit_manifest.json"),
    ("Period_Commercial", "BuildingKits/PeriodArchitecture_1848-1865/CommercialKit", "CommercialKit_manifest.json"),
    ("Period_Core", "BuildingKits/PeriodArchitecture_1848-1865/CoreConstructionKit/FBX", "CoreConstructionKit_manifest_asbuilt.json"),
    ("Period_Mine", "BuildingKits/PeriodArchitecture_1848-1865/MineKit/FBX", "MineKit_manifest_asbuilt.json"),
    ("Period_MiningCamp", "BuildingKits/PeriodArchitecture_1848-1865/MiningCampKit/FBX", "MiningCampKit_manifest_asbuilt.json"),
    ("Period_Residential", "BuildingKits/PeriodArchitecture_1848-1865/ResidentialKit", "ResidentialKit_manifest.json"),
    ("Period_Town", "BuildingKits/PeriodArchitecture_1848-1865/TownKit/FBX", "TownKit_manifest_asbuilt.json"),
    # InfrustructureKits
    ("Bridge_Foot", "InfrustructureKits/BridgesKit/FootBridgeKit/FBX", "FootBridgeKit_manifest.json"),
    ("Bridge_Large", "InfrustructureKits/BridgesKit/LargeBridgeKit/FBX", "LargeBridgeKit_manifest.json"),
    ("Bridge_Street", "InfrustructureKits/BridgesKit/StreetBridgeKit/FBX", "StreetBridgeKit_manifest.json"),
    ("City_FireStation", "InfrustructureKits/CityUtilitiesKit/FireStationKit/FBX", "FireStationKit_manifest.json"),
    ("City_Government", "InfrustructureKits/CityUtilitiesKit/GovernmentBuildingsKit/FBX", "GovernmentBuildingsKit_manifest.json"),
    ("City_Hospital", "InfrustructureKits/CityUtilitiesKit/HospitalKit/FBX", "HospitalKit_manifest.json"),
    ("City_Police", "InfrustructureKits/CityUtilitiesKit/PoliceStationKit/FBX", "PoliceStationKit_manifest.json"),
    ("Pipe", "InfrustructureKits/PipeKit/FBX", "PipeKit_asbuilt_manifest.json"),
    ("Dam", "InfrustructureKits/PowerKit/DamKit/FBX", "DamKit_manifest.json"),
    ("PowerGrid", "InfrustructureKits/PowerKit/PowerGridKit/FBX", "PowerGridKit_manifest.json"),
    ("Rope", "InfrustructureKits/RopeKit/FBX", "RopeKit_asbuilt_manifest.json"),
    ("Security", "InfrustructureKits/SecurityKit/FBX", "SecurityKit_asbuilt_manifest.json"),
    ("Sewer", "InfrustructureKits/SewerKit", "SewerKit_manifest.json"),
    # RoadKit sub-kits
    ("Road_Curb", "InfrustructureKits/RoadKit/CurbKit/FBX", "CurbKit_manifest.json"),
    ("Road_Elevated", "InfrustructureKits/RoadKit/ElevatedRoadKit/FBX", "ElevatedRoadKit_manifest.json"),
    ("Road_Highway", "InfrustructureKits/RoadKit/HighwayKit/FBX", "HighwayKit_manifest.json"),
    ("Road_Interchange", "InfrustructureKits/RoadKit/InterchangeKit/FBX", "InterchangeKit_manifest.json"),
    ("Road_Intersection", "InfrustructureKits/RoadKit/IntersectionKit/FBX", "IntersectionKit_manifest.json"),
    ("Road_Median", "InfrustructureKits/RoadKit/MedianKit/FBX", "MedianKit_manifest.json"),
    ("Road_Residential", "InfrustructureKits/RoadKit/ResidentialRoadKit/FBX", "ResidentialRoadKit_manifest.json"),
    ("Road_Barrier", "InfrustructureKits/RoadKit/RoadBarrierKit/FBX", "RoadBarrierKit_manifest.json"),
    ("Road_Detail", "InfrustructureKits/RoadKit/RoadDetailKit/FBX", "RoadDetailKit_manifest.json"),
    ("Road_Drainage", "InfrustructureKits/RoadKit/RoadDrainageKit/FBX", "RoadDrainageKit_manifest.json"),
    ("Road_Marking", "InfrustructureKits/RoadKit/RoadMarkingKit/FBX", "RoadMarkingKit_manifest.json"),
    ("Road_Signage", "InfrustructureKits/RoadKit/RoadSignageKit/FBX", "RoadSignageKit_manifest.json"),
    ("Road_Surface", "InfrustructureKits/RoadKit/RoadSurfaceKit/FBX", "RoadSurfaceKit_manifest.json"),
    ("Road_Transition", "InfrustructureKits/RoadKit/RoadTransitionKit/FBX", "RoadTransitionKit_manifest.json"),
    ("Road_Rural", "InfrustructureKits/RoadKit/RuralRoadKit/FBX", "RuralRoadKit_manifest.json"),
    ("Road_Sidewalk", "InfrustructureKits/RoadKit/SidewalkKit/FBX", "SidewalkKit_manifest.json"),
    ("Road_Tunnel", "InfrustructureKits/RoadKit/TunnelRoadKit/FBX", "TunnelRoadKit_manifest.json"),
    ("Road_UrbanStreet", "InfrustructureKits/RoadKit/UrbanStreetKit/FBX", "UrbanStreetKit_manifest.json"),
    # FoliageKits
    ("Foliage_Aquatic", "FoliageKits/AquaticPlantKit", "AquaticPlantKit_manifest.json"),
    ("Foliage_Bush", "FoliageKits/BushKit", "BushKit_manifest.json"),
    ("Foliage_FallenWood", "FoliageKits/FallenWoodKit", "FallenWoodKit_manifest.json"),
    ("Foliage_Fern", "FoliageKits/FernKit", "FernKit_manifest.json"),
    ("Foliage_Flower", "FoliageKits/FlowerKit", "FlowerKit_manifest.json"),
    ("Foliage_Grass", "FoliageKits/GrassKit", "GrassKit_manifest.json"),
    ("Foliage_GroundCover", "FoliageKits/GroundCoverKit", "GroundCoverKit_manifest.json"),
    ("Foliage_Debris", "FoliageKits/NatureDebrisKit", "DebrisNatureKit_manifest.json"),
    ("Foliage_Plants", "FoliageKits/PlantsKit", "PlantKit_manifest.json"),
    ("Foliage_Rock", "FoliageKits/RockKit", "RockKit_manifest.json"),
    ("Foliage_Shrub", "FoliageKits/ShrubKit", "ShrubKit_manifest.json"),
    ("Foliage_Tree", "FoliageKits/TreeKit", "TreeKit_manifest.json"),
    ("Foliage_Vine", "FoliageKits/VineKit", "VineKit_manifest.json"),
)

# Material keyword heuristics: (substring, (r,g,b), roughness, metallic, alpha, glow)
MAT_RULES = (
    ("Glass", (0.45, 0.62, 0.68), 0.06, 0.0, 0.35, 0.0),
    ("Neon", (0.1, 0.85, 1.0), 0.3, 0.0, 1.0, 6.0),
    ("Emissive", (1.0, 0.85, 0.55), 0.4, 0.0, 1.0, 5.0),
    ("Glow", (0.95, 0.65, 0.25), 0.4, 0.0, 1.0, 4.0),
    ("Light", (0.95, 0.90, 0.72), 0.4, 0.0, 1.0, 4.0),
    ("Concrete", (0.42, 0.41, 0.38), 0.9, 0.0, 1.0, 0.0),
    ("Asphalt", (0.14, 0.14, 0.15), 0.92, 0.0, 1.0, 0.0),
    ("Brick", (0.45, 0.26, 0.18), 0.88, 0.0, 1.0, 0.0),
    ("Stone", (0.46, 0.44, 0.40), 0.9, 0.0, 1.0, 0.0),
    ("Rock", (0.36, 0.34, 0.31), 0.95, 0.0, 1.0, 0.0),
    ("Rust", (0.30, 0.12, 0.05), 0.82, 0.4, 1.0, 0.0),
    ("Copper", (0.70, 0.36, 0.18), 0.35, 1.0, 1.0, 0.0),
    ("Iron", (0.20, 0.21, 0.23), 0.55, 0.85, 1.0, 0.0),
    ("Steel", (0.42, 0.44, 0.46), 0.38, 0.9, 1.0, 0.0),
    ("Metal", (0.48, 0.50, 0.52), 0.40, 0.85, 1.0, 0.0),
    ("Wood", (0.36, 0.24, 0.13), 0.82, 0.0, 1.0, 0.0),
    ("Bark", (0.22, 0.16, 0.11), 0.95, 0.0, 1.0, 0.0),
    ("Leaf", (0.16, 0.30, 0.12), 0.72, 0.0, 1.0, 0.0),
    ("Leaves", (0.16, 0.30, 0.12), 0.72, 0.0, 1.0, 0.0),
    ("Grass", (0.18, 0.30, 0.11), 0.85, 0.0, 1.0, 0.0),
    ("Moss", (0.14, 0.24, 0.10), 0.92, 0.0, 1.0, 0.0),
    ("Paint_Red", (0.55, 0.08, 0.06), 0.48, 0.1, 1.0, 0.0),
    ("Paint_Yellow", (0.85, 0.62, 0.06), 0.48, 0.1, 1.0, 0.0),
    ("Yellow", (0.85, 0.62, 0.06), 0.50, 0.0, 1.0, 0.0),
    ("Red", (0.52, 0.10, 0.08), 0.55, 0.0, 1.0, 0.0),
    ("Blue", (0.12, 0.24, 0.46), 0.55, 0.0, 1.0, 0.0),
    ("Green", (0.14, 0.30, 0.16), 0.65, 0.0, 1.0, 0.0),
    ("White", (0.78, 0.78, 0.75), 0.60, 0.0, 1.0, 0.0),
    ("Black", (0.04, 0.04, 0.045), 0.65, 0.1, 1.0, 0.0),
    ("Rubber", (0.02, 0.02, 0.02), 0.85, 0.0, 1.0, 0.0),
    ("Rope", (0.48, 0.38, 0.24), 0.92, 0.0, 1.0, 0.0),
    ("Pipe", (0.34, 0.36, 0.37), 0.48, 0.75, 1.0, 0.0),
    ("Tile", (0.52, 0.48, 0.42), 0.55, 0.0, 1.0, 0.0),
    ("Roof", (0.18, 0.17, 0.17), 0.82, 0.1, 1.0, 0.0),
    ("Wall", (0.55, 0.53, 0.48), 0.85, 0.0, 1.0, 0.0),
)


def pick_look(slot):
    for key, col, rough, metal, alpha, glow in MAT_RULES:
        if key.lower() in slot.lower():
            return col, rough, metal, alpha, glow
    return (0.42, 0.42, 0.40), 0.70, 0.0, 1.0, 0.0


def ensure_materials(slots):
    mel, assets, root = kits.mel, kits.assets, kits.ROOT + "/Materials"
    plain = unreal.load_asset(root + "/M_Kit")
    glass = unreal.load_asset(root + "/M_KitGlass")
    if not plain or not glass:
        plain = kits.master("M_Kit")
        glass = kits.master("M_KitGlass", glass=True)
    out = {}
    for slot in sorted(slots):
        if not slot:
            continue
        mi_name = "MI_" + (slot[2:] if slot.startswith("M_") else slot).replace(".", "_")
        mi_path = root + "/" + mi_name
        if assets.does_asset_exist(mi_path):
            inst = unreal.load_asset(mi_path)
            col, rough, metal, alpha, glow = pick_look(slot)
            out[slot] = (inst, alpha < 0.9)
            continue
        inst = kits.make(mi_name, root, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        col, rough, metal, alpha, glow = pick_look(slot)
        clear = alpha < 0.9
        mel.set_material_instance_parent(inst, glass if clear else plain)
        mel.set_material_instance_vector_parameter_value(inst, "Color", unreal.LinearColor(col[0], col[1], col[2], 1.0))
        for param, val in (("Metallic", metal), ("Roughness", rough), ("Glow", glow)):
            mel.set_material_instance_scalar_parameter_value(inst, param, val)
        if clear:
            mel.set_material_instance_scalar_parameter_value(inst, "Opacity", max(0.3, alpha))
        mel.update_material_instance(inst)
        assets.save_loaded_asset(inst)
        out[slot] = (inst, clear)
    return out


def main():
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    jobs, slots = [], set()
    for dest, rel_dir, manifest_name in KIT_SOURCES:
        if ONLY_KITS and dest not in ONLY_KITS:
            continue
        if dest in SKIP_KITS or (not ONLY_KITS and dest in ALREADY_IMPORTED):
            continue
        root = os.path.join(BASE, *rel_dir.split("/"))
        if not os.path.isdir(root):
            unreal.log_warning("ALLKITS missing folder: %s" % root)
            continue
        fbx_files = {
            os.path.splitext(os.path.basename(f))[0]: f
            for f in glob.glob(os.path.join(glob.escape(root), "**", "*.fbx"), recursive=True)
        }
        manifest_path = os.path.join(root, manifest_name) if manifest_name else None
        if not manifest_path or not os.path.isfile(manifest_path):
            # Try parent folder manifest
            parent_manifest = os.path.join(os.path.dirname(root), manifest_name) if manifest_name else None
            if parent_manifest and os.path.isfile(parent_manifest):
                manifest_path = parent_manifest
            else:
                manifest_path = None

        if manifest_path:
            with open(manifest_path, encoding="utf-8") as handle:
                data = json.load(handle)
            pieces = data.get("pieces") or []
            matched = 0
            for piece in pieces:
                if not isinstance(piece, dict):
                    continue
                name = piece.get("name") or ""
                if not name:
                    asset_ref = piece.get("asset") or ""
                    if asset_ref:
                        name = asset_ref.rsplit("/", 1)[-1].split(".")[0]
                if not name.startswith("SM_"):
                    continue
                cat = piece.get("category") or "Misc"
                if cat in SKIP_INTERIOR_CATEGORIES:
                    continue
                if name not in fbx_files:
                    continue
                mats = piece.get("materials") or []
                slots.update(mats)
                jobs.append((fbx_files[name], "%s/%s/%s" % (kits.ROOT, dest, cat), name.replace(".", "_"), False, mats))
                matched += 1
            unreal.log("ALLKITS %s: %d manifest meshes matched (%d FBX on disk)" % (dest, matched, len(fbx_files)))
        else:
            count = 0
            for name, fbx in sorted(fbx_files.items()):
                if not name.startswith("SM_"):
                    continue
                jobs.append((fbx, "%s/%s/Misc" % (kits.ROOT, dest), name.replace(".", "_"), False, []))
                count += 1
            unreal.log("ALLKITS %s: %d raw FBX meshes queued" % (dest, count))

    if kits.SHARD:
        first, step = (int(x) for x in kits.SHARD.split("/"))
        materials = ensure_materials(slots)
        jobs = jobs[first::step]
    else:
        materials = ensure_materials(slots)
        if os.environ.get("KIT_MATERIALS_ONLY") == "1":
            unreal.log("ALLKITS done: %d materials ensured" % len(materials))
            return

    unreal.log("ALLKITS %d materials, %d meshes queued" % (len(materials), len(jobs)))
    bad = 0
    for idx, (source, folder, name, skeletal, mats) in enumerate(jobs):
        problem = kits.import_mesh(source, folder, name, skeletal, materials, mats)
        if problem:
            bad += 1
            unreal.log_error("ALLKITS %s: %s" % (name, problem))
        if idx % 50 == 49:
            unreal.log("ALLKITS progress: %d / %d (bad=%d)" % (idx + 1, len(jobs), bad))
            unreal.SystemLibrary.collect_garbage()
    unreal.log("ALLKITS done: %d meshes processed, %d errors" % (len(jobs), bad))


main()
