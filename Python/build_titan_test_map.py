"""Builds /Game/ColossusRising/Titans/Maps/TitanProvingGround: flat ground, a ramp, sun and sky, with a titan as the
player. Ahead of the start, to its left so that Colossus.Proof can still walk straight on, lies a 60 x 60 m plot of diggable voxel ground with a breakable five-storey tower on it.

Run with the editor closed:
    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound
Only actors tagged by an earlier run are replaced.
"""

import unreal

LEVEL = "/Game/ColossusRising/Titans/Maps/TitanProvingGround"
TAG = "CR_TitanProvingGround"

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    levels.load_level(LEVEL)
else:
    levels.new_level(LEVEL)
for actor in actors.get_all_level_actors():
    if TAG in [str(t) for t in actor.tags]:
        actors.destroy_actor(actor)


def spawn(cls, label, location=(0, 0, 0), rotation=(0, 0, 0)):
    actor = actors.spawn_actor_from_class(cls, unreal.Vector(*location), unreal.Rotator(roll=rotation[0], pitch=rotation[1], yaw=rotation[2]))
    actor.tags = [TAG]
    actor.set_actor_label(label)
    return actor


def block(label, location, scale, rotation=(0, 0, 0)):
    actor = spawn(unreal.StaticMeshActor, label, location, rotation)
    component = actor.static_mesh_component
    component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
    ground = unreal.load_asset("/Game/Environment/TextureLibrary/VoxelSurfaces/Materials/MI_Voxel_WastelandDirt")
    component.set_material(0, unreal.load_asset("/Engine/EngineMaterials/WorldGridMaterial") if not ground or not label.startswith("Ground") else ground)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    return actor


def slab(label, x0, x1, y0, y1):
    block(label, ((x0 + x1) / 2, (y0 + y1) / 2, -50), ((x1 - x0) / 100, (y1 - y0) / 100, 1))


# The solid ground leaves a gap for the plot.
PLOT = (2500, 8500, -8000, -2000)
slab("GroundWest", -20000, PLOT[0], -20000, 20000)
slab("GroundEast", PLOT[1], 20000, -20000, 20000)
slab("GroundSouth", PLOT[0], PLOT[1], -20000, PLOT[2])
slab("GroundNorth", PLOT[0], PLOT[1], PLOT[3], 20000)

center = ((PLOT[0] + PLOT[1]) / 2, (PLOT[2] + PLOT[3]) / 2)
size = (PLOT[1] - PLOT[0], PLOT[3] - PLOT[2])
SURFACES = "/Game/Environment/TextureLibrary/VoxelSurfaces/"
voxels = spawn(unreal.VoxelWorld, "PlotVoxelWorld")
voxels.set_editor_property("mega_material", unreal.load_asset(SURFACES + "VMM_ColossusEnv"))
# 20 m deep, twice the depth of bedrock. It reaches well under the slabs, just below their surface, because its own rim is rounded.
soil = spawn(unreal.VoxelStampActor, "PlotSoil", (*center, -1005))
unreal.ColossusTestCity.set_box_stamp(soil, unreal.Vector(size[0] + 600, size[1] + 600, 2000), unreal.load_asset(SURFACES + "SurfaceTypes/VST_Env_WastelandClay"))
craters = spawn(unreal.VoxelSculptVolume, "PlotCraters", (*center, 0))
terrain = spawn(unreal.ColossusSectorTerrain, "PlotTerrain", (*center, 0))
terrain.set_editor_property("sculpt_volume", craters)
# Craters must not open the edge of the plot: behind it there is no ground, only the slab's underside.
for label, side in (("West", (-1, 0)), ("East", (1, 0)), ("South", (0, -1)), ("North", (0, 1))):
    edge = spawn(unreal.ColossusProtectedArea, "PlotEdge" + label, (center[0] + side[0] * (size[0] / 2 + 500), center[1] + side[1] * (size[1] / 2 + 500), 0))
    edge.box.set_box_extent(unreal.Vector(500 if side[0] else size[0] / 2 + 1000, 500 if side[1] else size[1] / 2 + 1000, 3000))

CITY = "/Game/ColossusRising/City"
concrete = unreal.load_asset(CITY + "/M_TestConcrete") if unreal.EditorAssetLibrary.does_asset_exist(CITY + "/M_TestConcrete") else None
if not concrete:
    concrete = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_TestConcrete", CITY, unreal.Material, unreal.MaterialFactoryNew())
    edit = unreal.MaterialEditingLibrary
    color = edit.create_material_expression(concrete, unreal.MaterialExpressionConstant3Vector, -300, 0)
    color.set_editor_property("constant", unreal.LinearColor(0.32, 0.31, 0.29, 1.0))
    edit.connect_material_property(color, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = edit.create_material_expression(concrete, unreal.MaterialExpressionConstant, -300, 200)
    rough.set_editor_property("r", 0.85)
    edit.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    concrete.set_editor_property("used_with_geometry_collections", True)
    concrete.set_editor_property("used_with_nanite", True)
    edit.recompile_material(concrete)
    unreal.EditorAssetLibrary.save_loaded_asset(concrete)
tower_asset = unreal.ColossusTestCity.build_tower(CITY + "/GC_TestTower", concrete)
unreal.EditorAssetLibrary.save_loaded_asset(tower_asset, False)
tower = spawn(unreal.ColossusStructure, "TestTower", (6000, center[1] + 500, 0))
tower.get_component_by_class(unreal.GeometryCollectionComponent).set_editor_property("rest_collection", tower_asset)
tower.set_editor_property("foundation_half_extent_cm", unreal.Vector2D(800, 800))
tower.set_editor_property("high_point", True)
tower.stack_nodes_from_collection()
nodes = tower.get_editor_property("nodes")
if len(nodes) != 5:
    raise RuntimeError("The tower should have 5 storeys, not %d" % len(nodes))
block("Ramp", (6000, 3500, 200), (30, 15, 1), (0, 12, 0))
sun = spawn(unreal.DirectionalLight, "Sun", rotation=(0, -38, -125))
sun.light_component.set_editor_property("atmosphere_sun_light", True)
sun.light_component.set_intensity(8.0)
spawn(unreal.SkyAtmosphere, "Atmosphere")
sky = spawn(unreal.SkyLight, "SkyLight")
sky.light_component.set_editor_property("real_time_capture", True)
spawn(unreal.ExponentialHeightFog, "Fog")
spawn(unreal.PlayerStart, "PlayerStart", (0, 0, 420))
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", unreal.ColossusTitanTestGameMode)
if not levels.save_current_level():
    raise RuntimeError("Could not save " + LEVEL)
unreal.log("TITAN MAP saved")
