"""Builds the camera test setup: a default male MetaHuman, an operator Blueprint, a game mode and a test map.

Build StateofRuinEditor first, then run in the editor's Output Log (Cmd mode):
    py "<project>/dev-tools/Python/setup_sor_camera_test.py"

The map and Blueprints are made first, so the cameras can be tested even if the MetaHuman steps fail (rigging
and texture download use Epic's cloud service and need a signed-in editor). Safe to run again.
"""

import unreal

ROOT = "/Game/StateOfRuin/Characters"
MHC_FOLDER = ROOT + "/MetaHumans"
MHC_NAME = "MHC_SOR_DefaultMale"
BUILD_FOLDER = MHC_FOLDER + "/Built"
LEVEL_PATH = "/Game/StateOfRuin/Maps/Test/L_SOR_CameraTest"
WARDROBE = "/MetaHumanCharacter/Optional"
TAG = "SOR_CameraTest"

assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(message):
    unreal.log("[SOR camera test] " + message)


def warn(message):
    unreal.log_warning("[SOR camera test] " + message)


def blueprint(folder, name, parent_path):
    path = folder + "/" + name
    if assets.does_asset_exist(path):
        return assets.load_asset(path)
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", unreal.load_class(None, parent_path))
    return tools.create_asset(name, folder, unreal.Blueprint, factory)


def compile_and_save(bp):
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    assets.save_loaded_asset(bp)


def make_blueprints():
    operator = blueprint(ROOT, "BP_SOR_Operator_Male", "/Script/SOR_Player.SOROperatorCharacter")
    compile_and_save(operator)
    mode = blueprint(ROOT, "BP_SOR_CameraTestGameMode", "/Script/SOR_Settlement.SORCampGameMode")
    unreal.get_default_object(mode.generated_class()).set_editor_property("default_pawn_class", operator.generated_class())
    compile_and_save(mode)
    return operator, mode


def make_level(game_mode):
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if assets.does_asset_exist(LEVEL_PATH):
        log("Level already exists, left as it is: " + LEVEL_PATH)
        return
    if not levels.new_level(LEVEL_PATH):
        raise RuntimeError("Could not create " + LEVEL_PATH)

    cube = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
    grid = unreal.load_asset("/Engine/EngineMaterials/WorldGridMaterial.WorldGridMaterial")

    def spawn(cls, label, location, rotation=(0.0, 0.0, 0.0)):
        actor = actors.spawn_actor_from_class(cls, unreal.Vector(*location), unreal.Rotator(*rotation))
        actor.set_actor_label(label)
        actor.tags = [TAG]
        return actor

    def box(label, center, size):
        actor = spawn(unreal.StaticMeshActor, label, center)
        mesh = actor.static_mesh_component
        mesh.set_static_mesh(cube)
        mesh.set_material(0, grid)
        mesh.set_collision_profile_name("BlockAll")
        actor.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))

    box("Floor", (0, 0, -10), (6000, 6000, 20))
    # Free standing L corner: no peeking through, camera retraction when pressed against it.
    box("Corner_A", (600, -500, 150), (400, 20, 300))
    box("Corner_B", (800, -690, 150), (20, 400, 300))
    # Crouch beam, underside at 140 cm.
    box("CrouchBeam", (600, 0, 150), (100, 300, 20))
    # Roofed unlit room with one doorway facing the start: bright to dark readability.
    box("Room_Back", (1100, 700, 150), (20, 800, 300))
    box("Room_Left", (700, 290, 150), (800, 20, 300))
    box("Room_Right", (700, 1110, 150), (800, 20, 300))
    box("Room_FrontA", (300, 450, 150), (20, 300, 300))
    box("Room_FrontB", (300, 950, 150), (20, 300, 300))
    box("Room_Lintel", (300, 700, 260), (20, 200, 80))
    box("Room_Roof", (700, 700, 310), (820, 840, 20))
    # Distance markers for judging field of view and aim.
    for index in range(1, 5):
        box("Marker_%dm" % (index * 5), (index * 500, -1200, 90), (20, 60, 180))

    sun = spawn(unreal.DirectionalLight, "Sun", (0, 0, 800), (0.0, -45.0, 30.0))
    sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    spawn(unreal.SkyAtmosphere, "Atmosphere", (0, 0, 0))
    sky = spawn(unreal.SkyLight, "SkyLight", (0, 0, 500))
    sky.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture", True)

    spawn(unreal.PlayerStart, "PlayerStart", (0, 0, 100))
    camp = spawn(unreal.load_class(None, "/Script/SOR_Settlement.SORCampArea"), "CampArea", (0, 0, 0))
    camp.set_editor_property("open_to_all_players", True)

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property("default_game_mode", game_mode.generated_class())
    levels.save_current_level()
    log("Level built: " + LEVEL_PATH)


def make_character():
    path = MHC_FOLDER + "/" + MHC_NAME
    if assets.does_asset_exist(path):
        character = assets.load_asset(path)
    else:
        character = tools.create_asset(MHC_NAME, MHC_FOLDER, unreal.MetaHumanCharacter,
                                       unreal.new_object(type=unreal.MetaHumanCharacterFactoryNew))
    if not character:
        raise RuntimeError("Could not create " + path)

    try:
        from metahuman_toolset.metahuman import MetaHumanToolset, BodyShape, SkinTone, EyeColor
        session = MetaHumanToolset.begin_edit(path)
        try:
            body = BodyShape()
            body.masculine_feminine, body.height_cm, body.muscularity, body.fat = 0.15, 180.0, 0.55, 0.35
            MetaHumanToolset.set_body_shape(session, body)
            skin = SkinTone()
            skin.lightness, skin.redness = 0.4, 0.5
            MetaHumanToolset.set_skin_tone(session, skin)
            eyes = EyeColor()
            eyes.temperature, eyes.brightness = 0.8, 0.3
            MetaHumanToolset.set_eye_color(session, eyes)
        finally:
            MetaHumanToolset.end_edit(session)
    except Exception as error:
        warn("Could not apply the male body, skin and eyes: %s" % error)

    for slot, item in (("Hair", "/Grooms/Bindings/Hair/WI_Hair_S_BuzzCut"),
                       ("Eyebrows", "/Grooms/Bindings/Eyebrows/WI_Eyebrows_M_Natural"),
                       ("Outfits", "/Clothing/WI_DefaultGarment")):
        wardrobe = unreal.load_asset(WARDROBE + item)
        if not wardrobe:
            warn("Missing wardrobe item " + item)
            continue
        key = character.internal_collection.try_add_item_from_wardrobe_item(slot, wardrobe)
        character.internal_collection.default_instance.try_add_slot_selection(
            unreal.MetaHumanPipelineSlotSelection(slot_name=slot, selected_item=key))
    assets.save_loaded_asset(character)
    return character


def assemble(character):
    subsystem = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    if not subsystem.try_add_object_to_edit(character):
        raise RuntimeError("Close the MetaHuman Creator tab for this character and run again.")
    try:
        textures = unreal.MetaHumanCharacterTextureRequestParams()
        textures.blocking, textures.report_progress = True, False
        subsystem.request_texture_sources(character, textures)

        rig = unreal.MetaHumanCharacterAutoRiggingRequestParams()
        rig.blocking, rig.report_progress = True, False
        rig.rig_type = unreal.MetaHumanRigType.JOINTS_ONLY
        subsystem.request_auto_rigging(character, rig)

        params = unreal.MetaHumanCharacterEditorBuildParameters()
        params.pipeline_type = unreal.MetaHumanDefaultPipelineType.OPTIMIZED
        params.pipeline_quality = unreal.MetaHumanQualityLevel.MEDIUM
        params.absolute_build_path = BUILD_FOLDER
        params.common_folder_path = MHC_FOLDER + "/Common"
        params.enable_wardrobe_item_validation = False
        subsystem.build_meta_human(character=character, params=params)
    finally:
        if subsystem.is_object_added_for_editing(character):
            subsystem.remove_object_to_edit(character)
    assets.save_directory(MHC_FOLDER)


def find_assembled_blueprint():
    for path in assets.list_assets(BUILD_FOLDER, recursive=True):
        name = path.rsplit(".", 1)[-1]
        if name.startswith("BP_") and MHC_NAME.split("_", 1)[1] in name:
            return assets.load_asset(path)
    return None


def attach_visual(operator, visual):
    subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    library = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = subobjects.k2_gather_subobject_data_for_blueprint(operator)
    for handle in handles:
        if str(library.get_variable_name(library.get_data(handle))) == "MetaHumanVisual":
            log("Operator already has its MetaHuman visual.")
            return
    handle, failure = subobjects.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=handles[0], new_class=unreal.ChildActorComponent, blueprint_context=operator))
    if not failure.is_empty():
        raise RuntimeError(str(failure))
    subobjects.rename_subobject(handle, unreal.Text("MetaHumanVisual"))
    component = library.get_object(library.get_data(handle))
    component.set_editor_property("child_actor_class", visual.generated_class())
    # Feet at the bottom of the default capsule, facing the capsule's forward.
    component.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, -88.0))
    component.set_editor_property("relative_rotation", unreal.Rotator(0.0, 0.0, -90.0))
    compile_and_save(operator)
    log("MetaHuman attached to " + operator.get_name())


def main():
    operator, mode = make_blueprints()
    make_level(mode)
    try:
        visual = find_assembled_blueprint()
        if not visual:
            assemble(make_character())
            visual = find_assembled_blueprint()
        if not visual:
            warn("No assembled MetaHuman was produced. Check the log above (cloud sign-in is the usual cause), "
                 "or assemble %s by hand in MetaHuman Creator into %s and run again." % (MHC_NAME, BUILD_FOLDER))
        else:
            attach_visual(operator, visual)
    except Exception as error:
        warn("MetaHuman step failed: %s. The cameras can still be tested in %s." % (error, LEVEL_PATH))
    log("Done. Open %s and press Play." % LEVEL_PATH)


main()
