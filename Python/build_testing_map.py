"""Builds /Game/StateOfRuin/Maps/Testing, the range where every State of Ruin mechanic gets tested.

Run headless after building the editor target:
    UnrealEditor-Cmd.exe "<absolute path to StateofRuin.uproject>" -run=pythonscript
        -script="<absolute path to dev-tools/Python/build_testing_map.py>" -unattended -nullrhi -nosplash -nosound

The map runs ASORTestingGameMode, which reads the time of day and weather chosen in the planning tent from the travel URL.
It holds:
  - ASORObstacleCourse at the origin, running along +X (all of its geometry is built in C++, so move or rotate the actor
    as one piece);
  - a PlayerStart on the course's start pad;
  - Ultra Dynamic Sky and Weather, and an ASORStormWeatherDriver that applies the chosen weather at once and holds clear
    skies when no storm was chosen;
  - a large ground plane around the course.

The script is idempotent: it reopens the level if it exists, removes the actors it tagged on the last run, and rebuilds
them. Actors without the tag (stations added by hand later) are left alone.
"""

import unreal

LEVEL_PATH = "/Game/StateOfRuin/Maps/Testing"
GAME_MODE_CLASS = "/Script/SOR_Deployment.SORTestingGameMode"
COURSE_CLASS = "/Script/SOR_Deployment.SORObstacleCourse"
DRIVER_CLASS = "/Script/SOR_Storms.SORStormWeatherDriver"
SKY_CLASS = "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C"
WEATHER_CLASS = "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather.Ultra_Dynamic_Weather_C"
TAG = "SOR_Testing"
CUBE = "/Engine/BasicShapes/Cube.Cube"
GRID_MATERIAL = "/Engine/EngineMaterials/WorldGridMaterial.WorldGridMaterial"

level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def required_class(path):
    cls = unreal.load_class(None, path)
    if not cls:
        raise RuntimeError("Missing class " + path + "; build the StateofRuinEditor target first.")
    return cls


def tag(actor, label, folder="Testing"):
    actor.tags = [TAG]
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    return actor


def open_level():
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL_PATH):
        if not level_editor.load_level(LEVEL_PATH):
            raise RuntimeError("Could not open " + LEVEL_PATH)
        removed = 0
        for actor in actors.get_all_level_actors():
            if TAG in [str(t) for t in actor.tags]:
                actors.destroy_actor(actor)
                removed += 1
        unreal.log("Removed %d tagged actors from the previous build." % removed)
    elif not level_editor.new_level(LEVEL_PATH, False):
        raise RuntimeError("Could not create " + LEVEL_PATH)


def build_environment():
    tag(actors.spawn_actor_from_class(required_class(SKY_CLASS), unreal.Vector(0, 0, 0), unreal.Rotator()), "Ultra_Dynamic_Sky", "Testing/Sky")
    tag(actors.spawn_actor_from_class(required_class(WEATHER_CLASS), unreal.Vector(0, 0, 0), unreal.Rotator()), "Ultra_Dynamic_Weather", "Testing/Sky")

    driver = actors.spawn_actor_from_class(required_class(DRIVER_CLASS), unreal.Vector(0, 0, 500), unreal.Rotator())
    driver.set_editor_property("map_id", unreal.SORMapId.TESTING)
    driver.set_editor_property("apply_instantly", True)
    driver.set_editor_property("clear_skies_when_calm", True)
    tag(driver, "StormWeatherDriver", "Testing/Sky")

    # Ground around the course: top surface 1 cm under the course floor.
    ground = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(6000.0, 0.0, -51.0), unreal.Rotator())
    component = ground.static_mesh_component
    component.set_static_mesh(unreal.load_asset(CUBE))
    component.set_material(0, unreal.load_asset(GRID_MATERIAL))
    component.set_collision_profile_name("BlockAll")
    ground.set_actor_scale3d(unreal.Vector(400.0, 400.0, 1.0))
    component.set_mobility(unreal.ComponentMobility.STATIC)
    tag(ground, "Ground")


def build_course():
    course = actors.spawn_actor_from_class(required_class(COURSE_CLASS), unreal.Vector(0, 0, 0), unreal.Rotator())
    tag(course, "ObstacleCourse", "Testing/ObstacleCourse")
    # On the start pad, facing down the lane. The operator's capsule half-height is about 96 cm.
    start = actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(200.0, 0.0, 110.0), unreal.Rotator())
    tag(start, "PlayerStart", "Testing/ObstacleCourse")


def configure_world():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property("default_game_mode", required_class(GAME_MODE_CLASS))


def main():
    open_level()
    configure_world()
    build_environment()
    build_course()
    if not level_editor.save_current_level():
        raise RuntimeError("Could not save " + LEVEL_PATH)
    count = len([a for a in actors.get_all_level_actors() if TAG in [str(t) for t in a.tags]])
    unreal.log("TESTING_MAP OK %s actors=%d" % (LEVEL_PATH, count))


main()
