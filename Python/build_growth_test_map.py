"""Build /Game/Environment/Maps/GrowthTest: 512 m of voxel terrain, woodland for X < 0 and sandstone desert for X > 0,
with one PCG volume per growth graph and a Fluid Ninja simulation over the stream.

Needs the heightmaps from make_growth_terrain.py, the surfaces from build_voxel_ninja_surfaces.py and the graphs from
build_growth_biomes.py. This script only places the volumes: open the map and press Generate on both to grow it again.
"""

import json
import sys
from pathlib import Path

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_terrain_rvt as terrain_rvt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "SourceArt/Environment/GrowthTerrain"
MAP = "/Game/Environment/Maps/GrowthTest"
TERRAIN = "/Game/Environment/Maps/GrowthTestTerrain"
SURFACES = "/Game/Environment/TextureLibrary/VoxelSurfaces/"
GRAPHS = "/Game/Environment/PCG/Growth/"
STACK = "/Voxel/Default/DefaultStack"
HEIGHT_LAYER = "/Voxel/Default/DefaultHeightLayer"

assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
info = json.loads((SOURCE / "growth_terrain.json").read_text())


def import_heightmaps():
    tasks = []
    for key in info["surfaces"]:
        task = unreal.AssetImportTask()
        for name, value in (("filename", str(SOURCE / f"T_Growth_{key}.r16")), ("destination_path", TERRAIN), ("automated", True),
                            ("replace_existing", True), ("factory", unreal.VoxelHeightmapRawFactory())):
            task.set_editor_property(name, value)
        tasks.append(task)
    tools.import_asset_tasks(tasks)
    heightmaps = {}
    for key in info["surfaces"]:
        texture = unreal.load_asset(f"{TERRAIN}/T_Growth_{key}")
        if not texture:
            raise RuntimeError(f"heightmap texture was not imported: {key}")
        assets.save_loaded_asset(texture)
        path = f"{TERRAIN}/VHM_Growth_{key}"
        heightmap = unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(f"VHM_Growth_{key}", TERRAIN, unreal.VoxelHeightmap, None)
        heightmap.set_editor_property("scale_xy", info["scale_xy"])
        heightmap.set_editor_property("default_surface_type", unreal.load_asset(f"{SURFACES}SurfaceTypes/VST_Env_{key}"))
        height = unreal.load_object(None, f"{path}.VHM_Growth_{key}:Height")
        height.set_editor_property("ScaleZ", info["scale_z"])
        height.set_editor_property("OffsetZ", info["offset_z"])
        height.set_editor_property("Texture", texture)
        assets.save_loaded_asset(heightmap)
        heightmaps[key] = heightmap
    return heightmaps


def spawn(cls, label, location=(0, 0, 0), rotation=(0, 0, 0), folder="Terrain"):
    actor = actors.spawn_actor_from_class(cls, unreal.Vector(*location), unreal.Rotator(*rotation))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    return actor


def add_terrain(heightmaps):
    world = spawn(unreal.VoxelWorld, "GrowthVoxelWorld")
    world.set_editor_property("mega_material", unreal.load_asset(SURFACES + "VMM_ColossusEnv"))
    # At the default detail, distant hills flatten enough to leave the rocks on them hovering.
    detail = unreal.VoxelLODQuality()
    detail.import_text("(GameQuality=(Min=1.0,Max=2.5),EditorQuality=(Min=1.0,Max=2.5))")
    world.set_editor_property("lod_quality", detail)
    for priority, (key, heightmap) in enumerate(heightmaps.items()):
        stamp = unreal.VoxelHeightmapStamp_K2.make(
            heightmap=heightmap, default_surface_type=unreal.load_asset(f"{SURFACES}SurfaceTypes/VST_Env_{key}"),
            weightmap_surface_types=[], layer=unreal.load_asset(HEIGHT_LAYER), blend_mode=unreal.VoxelHeightBlendMode.MAX,
            additional_layers=[], transform=unreal.Transform(), priority=priority, smoothness=45.0,
            metadata_overrides=unreal.VoxelMetadataOverrides(), stamp_seed=unreal.VoxelExposedSeed(), disable_stamp_selection=False)
        actor = spawn(unreal.VoxelStampActor, f"Ground_{key}")
        actor.get_component_by_class(unreal.VoxelStampComponent).set_stamp(stamp)


def hidden_plane_material():
    path = "/Game/Environment/TextureLibrary/MasterMaterials/M_Env_NinjaPlaneHidden"
    if assets.does_asset_exist(path):
        return unreal.load_asset(path)
    material = tools.create_asset(path.rsplit("/", 1)[1], path.rsplit("/", 1)[0], unreal.Material, unreal.MaterialFactoryNew())
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    material.set_editor_property("used_with_niagara_mesh_particles", True)  # Ninja draws the plane with Niagara
    opacity = unreal.MaterialEditingLibrary.create_material_expression(material, unreal.MaterialExpressionConstant, -300, 0)
    opacity.set_editor_property("r", 0.0)
    unreal.MaterialEditingLibrary.connect_material_property(opacity, "", unreal.MaterialProperty.MP_OPACITY)
    unreal.MaterialEditingLibrary.recompile_material(material)
    if not assets.save_loaded_asset(material):
        raise RuntimeError("could not save " + path)
    return material


def setup_ninja_actor(actor, size_m, height_m=16, resolution=1024):
    """Connect a NinjaLive actor to the ground material: it reads the simulation from this render target and its position
    and size from this parameter collection. Size goes in ExtentsXYZ, never in the actor's scale. Only objects inside the
    interaction volume stir the fluid, and that volume is 5 m wide unless it is set here as well. Pawns stir it with the
    bones of their skeletal mesh; a plain shape has to be a dynamic or physics object.

    By default Ninja draws its simulation plane as a red debug sheet in game. A transparent material hides it, and still
    counts as visible, so the simulation keeps pausing only when it is out of view."""
    actor.set_actor_scale3d(unreal.Vector(1, 1, 1))
    component = next(c for c in actor.get_components_by_class(unreal.ActorComponent) if "NinjaLiveComponent" in c.get_class().get_name())
    for name, value in (
        ("RT_VelocityDensity", unreal.load_asset("/Game/FluidNinjaLive/Textures/TempRenderTargets/RT_VelocityDensity")),
        ("EnableOutputVelocityDensity", True),
        ("SetInternalParamsToMaterialParamCollection", unreal.load_asset("/Game/FluidNinjaLive/OutputMaterials/MP_NinjaMaterialParamCollection01")),
        ("ExtentsXYZ", unreal.Vector(size_m, size_m, height_m)),
        ("PrimaryOutputMaterials", [hidden_plane_material()]),
        ("ResolutionX", resolution),
        ("ResolutionY", resolution),
    ):
        component.set_editor_property(name, value)
    moving = [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY3, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY4]
    actor.set_editor_property("InteractionVolumeSize", unreal.Vector(size_m, size_m, height_m))
    actor.set_editor_property("OverlapFilterInclusiveObjType", moving)  # dynamic objects, pawns, physics: not trees and rocks
    return component


def add_light():
    sun = spawn(unreal.DirectionalLight, "Sun", (0, 0, 5000), (0, -38, 35), "Lighting")
    light = sun.get_component_by_class(unreal.DirectionalLightComponent)
    light.set_editor_property("intensity", 9.0)
    light.set_editor_property("atmosphere_sun_light", True)
    spawn(unreal.SkyAtmosphere, "Atmosphere", folder="Lighting")
    sky = spawn(unreal.SkyLight, "SkyLight", (0, 0, 5000), folder="Lighting")
    ambient = sky.get_component_by_class(unreal.SkyLightComponent)
    ambient.set_editor_property("real_time_capture", True)
    ambient.set_editor_property("intensity", 1.6)
    fog = spawn(unreal.ExponentialHeightFog, "Fog", (0, 0, 0), folder="Lighting")
    fog.get_component_by_class(unreal.ExponentialHeightFogComponent).set_editor_property("fog_density", 0.004)
    post = spawn(unreal.PostProcessVolume, "Exposure", folder="Lighting")
    post.set_editor_property("unbound", True)
    # Keep the camera from brightening deep shade until it turns blue and the sunlit patches burn out.
    look = post.get_editor_property("settings")
    for name, value in (("auto_exposure_min_brightness", -2.2), ("auto_exposure_max_brightness", 3.0), ("white_temp", 7200.0)):
        look.set_editor_property("override_" + name, True)
        look.set_editor_property(name, value)
    post.set_editor_property("settings", look)


def add_growth(label, graph, x0, x1, y0, y1, seed):
    if not assets.does_asset_exist(GRAPHS + graph):
        unreal.log_warning(f"GrowthTest: {graph} is missing; run build_growth_biomes.py first")
        return
    volume = spawn(unreal.PCGVolume, label, ((x0 + x1) * 50, (y0 + y1) * 50, 200), folder="Growth")
    # A default volume is a 200 cm cube.
    volume.set_actor_scale3d(unreal.Vector((x1 - x0) / 2, (y1 - y0) / 2, 40))
    component = volume.get_component_by_class(unreal.PCGComponent)
    component.set_graph(unreal.load_asset(GRAPHS + graph))
    component.set_editor_property("seed", seed)


def run():
    heightmaps = import_heightmaps()
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if assets.does_asset_exist(MAP):
        levels.load_level(MAP)
        for actor in actors.get_all_level_actors():
            if not isinstance(actor, (unreal.WorldSettings, unreal.Brush)) or isinstance(actor, unreal.Volume):
                actors.destroy_actor(actor)
    else:
        levels.new_level(MAP)
    add_terrain(heightmaps)
    terrain_rvt.setup_level((0, 0, 1500), (51200, 51200, 10000))
    add_light()
    spawn(unreal.PlayerStart, "PlayerStart", (-9500, 0, 300))
    # A plain flying camera when you press Play, instead of the match flow.
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", unreal.GameModeBase)
    ninja = spawn(unreal.load_object(None, "/Game/FluidNinjaLive/NinjaLive.NinjaLive_C"), "StreamFluid", (-9500, 0, -150), folder="Fluid")
    setup_ninja_actor(ninja, 100.0)
    # The terrain tapers off 2 to 4 m inside its 256 m border, so growth stops short of it.
    add_growth("ForestGrowth", "PCG_Growth_BroadleafForest", -244, 12, -244, 244, 11)
    add_growth("DesertGrowth", "PCG_Growth_SandstoneDesert", -12, 244, -244, 244, 23)
    levels.save_current_level()
    unreal.log_warning(f"GrowthTest: saved {MAP} with {len(actors.get_all_level_actors())} actors")


if __name__ == "__main__":
    run()
