"""Builds /Game/ColossusRising/Titans/Maps/TitanProvingGround: flat ground, a ramp, sun and sky, with a titan as the player.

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
    component.set_material(0, unreal.load_asset("/Engine/EngineMaterials/WorldGridMaterial") if not ground or label != "Ground" else ground)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    return actor


block("Ground", (0, 0, -50), (400, 400, 1))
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
levels.save_current_level()
unreal.log("TITAN MAP saved")
