"""Create the eight region-owned camp terrain data assets after SOR_Settlement is built."""

import unreal


REGIONS = [
    # map key, display name, DLC, height graph, mega material, params
    ("Eastborough", "Eastborough", False, "VHG_EastBorough", "VMM_EastBorough", (32000, 11000, 12, 700, 350, 650, .62, .28, .60, True, False, True)),
    ("KeaPoint", "Kea Point", True, "VHG_KeaPoint", "VMM_KeaPoint", (28000, 9500, 18, 850, 420, 700, .30, .32, .75, True, True, True)),
    ("MillHavenNorthRidge", "Mill Haven North Ridge", True, "VHG_MillHavenNorthRidge", "VMM_MillHavenNorthRidge", (36000, 10000, 10, 500, 320, 600, .72, .50, .45, True, False, True)),
    ("Northport", "Northport", False, "VHG_NorthPoint", "VMM_NorthPort", (33000, 10500, 14, 800, 400, 800, .44, .28, .72, True, True, True)),
    ("PortMercer", "Port Mercer", False, "VHG_PortMercer", "VMM_PortMercer", (34000, 10500, 8, 600, 360, 950, .20, .40, .52, True, True, False)),
    ("Redstone", "Redstone", False, "VHG_Redstone", "VMM_Restone", (35000, 11500, 16, 450, 380, 750, .10, .78, .42, False, False, True)),
    ("StAuden", "St. Auden", True, "VHG_StAudeb", "VMM_StAuden", (26000, 9000, 7, 600, 500, 1000, .16, .18, .65, True, True, False)),
    ("Westhaven", "Westhaven", False, "VHG_WestHaven", "VMM_WestHaven", (30000, 10000, 6, 950, 430, 720, .56, .36, .66, True, True, True)),
]

ROOT = "/Game/StateOfRuin/CampGeneration"
REGION_FOLDER = ROOT + "/Regions"
GRAPH_PATH = ROOT + "/PCG/PCG_Camp_Master"
REGION_CLASS_PATH = "/Script/SOR_Settlement.SORCampRegionDefinition"


def load_required(asset_path):
    asset = unreal.load_asset(asset_path)
    if not asset:
        raise RuntimeError("Required camp region source asset is missing: " + asset_path)
    return asset


def create_or_update_asset(asset_name, asset_class, factory):
    package = REGION_FOLDER
    existing = unreal.EditorAssetLibrary.load_asset(package + "/" + asset_name)
    if existing:
        return existing
    result = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        asset_name, package, asset_class, factory
    )
    if not result:
        raise RuntimeError("Could not create region data asset: " + asset_name)
    return result


def run():
    unreal.EditorAssetLibrary.make_directory(REGION_FOLDER)
    asset_class = unreal.load_class(None, REGION_CLASS_PATH)
    if not asset_class:
        raise RuntimeError("Build and enable SOR_Settlement before running this script.")

    factory = unreal.DataAssetFactory()
    factory.set_editor_property("data_asset_class", asset_class)
    graph = load_required(GRAPH_PATH)
    graph.set_editor_property("b_use_hierarchical_generation", True)
    unreal.EditorAssetLibrary.save_loaded_asset(graph)
    created = []

    for (key, display, is_dlc, height_name, material_name,
         (site, buildable, grade, creek, path, road, vegetation, rock,
          bridge, creek_ok, river_ok, steep_ok)) in REGIONS:
        map_asset = load_required("/Game/StateOfRuin/Maps/" + key)
        height_graph = load_required("/Game/StateOfRuin/Voxels/HeightGraphs/" + height_name)
        mega_material = load_required("/Game/StateOfRuin/Voxels/MegaMaterials/" + material_name)
        asset = create_or_update_asset("DA_CampRegion_" + key, asset_class, factory)

        terrain = unreal.SORCampTerrainParameters()
        for field, value in [
            ("site_radius_cm", site), ("buildable_radius_cm", buildable),
            ("max_build_grade_degrees", grade), ("creek_width_cm", creek),
            ("path_width_cm", path), ("road_width_cm", road),
            ("vegetation_density", vegetation), ("rock_density", rock),
            ("bridge_likelihood", bridge), ("b_creek_allowed", creek_ok),
            ("b_river_frontage_allowed", river_ok), ("b_steep_ground_allowed", steep_ok),
        ]:
            terrain.set_editor_property(field, value)

        for field, value in [
            ("region_id", unreal.Name(key)), ("display_name", unreal.Text(display)),
            ("b_is_dlc_region", is_dlc), ("region_map", map_asset),
            ("voxel_height_graph", height_graph), ("voxel_mega_material", mega_material),
            ("camp_graph", graph), ("terrain", terrain), ("max_seed_text_length", 64),
        ]:
            asset.set_editor_property(field, value)
        unreal.EditorAssetLibrary.save_loaded_asset(asset)
        created.append(asset.get_path_name())

    unreal.log("Created/updated camp region assets: " + ", ".join(created))


run()
