"""Create /Game/Environment/Maps/MainMenu with ColossusMainMenuGameMode and Ultra Dynamic Sky."""

import unreal

LEVEL_PATH = "/Game/Environment/Maps/MainMenu"
SKY_CLASS = "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C"
WEATHER_CLASS = "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather.Ultra_Dynamic_Weather_C"
MENU_GM_CLASS = "/Script/ColossusRising.ColossusMainMenuGameMode"

level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def main():
    unreal.EditorAssetLibrary.make_directory("/Game/Environment/Maps")
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL_PATH):
        if not level_editor.load_level(LEVEL_PATH):
            raise RuntimeError(f"Could not load {LEVEL_PATH}")
    elif not level_editor.new_level(LEVEL_PATH, False):
        raise RuntimeError(f"Could not create {LEVEL_PATH}")

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    gm_cls = unreal.load_class(None, MENU_GM_CLASS)
    if gm_cls:
        world.get_world_settings().set_editor_property("default_game_mode", gm_cls)

    existing_labels = {a.get_actor_label() for a in actors_sub.get_all_level_actors()}
    for path, label in ((SKY_CLASS, "Ultra_Dynamic_Sky"), (WEATHER_CLASS, "Ultra_Dynamic_Weather")):
        if label not in existing_labels:
            cls = unreal.load_class(None, path)
            if cls:
                a = actors_sub.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0), unreal.Rotator())
                if a:
                    a.set_actor_label(label)
                    a.set_folder_path("MainMenu/Atmosphere")

    if "MainMenu_Camera" not in existing_labels:
        cam = actors_sub.spawn_actor_from_class(
            unreal.CameraActor,
            unreal.Vector(-1800.0, 0.0, 450.0),
            unreal.Rotator(-5.0, 0.0, 0.0),
        )
        if cam:
            cam.set_actor_label("MainMenu_Camera")

    if not level_editor.save_current_level():
        raise RuntimeError(f"Failed to save {LEVEL_PATH}")

    unreal.log_warning(f"MainMenu OK: {LEVEL_PATH} (GameMode={MENU_GM_CLASS})")


main()
