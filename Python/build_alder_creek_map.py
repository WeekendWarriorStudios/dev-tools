"""Builds /Game/StateOfRuin/Maps/AlderCreek, the greybox raid zone for Vertical Slice 01.

Run with no editor open:
    UnrealEditor-Cmd.exe "<StateofRuin.uproject>" -unattended -nullrhi
        -ExecutePythonScript="<this file>"

The level uses ASORSliceRaidGameMode. ASORSliceDirector finds its sites through actor tags named "Slice.<Site>",
so move the tagged TargetPoints to re-lay out the raid; no code change is needed.

The script is idempotent: it reopens the level if it exists, removes the actors it tagged on the last run, and
rebuilds them. Actors without the tag are left alone, so hand-placed art survives a rebuild.
"""

import unreal

LEVEL_PATH = "/Game/StateOfRuin/Maps/AlderCreek"
GAME_MODE_CLASS = "/Script/SOR_Slice.SORSliceRaidGameMode"
TAG = "SOR_AlderCreekGreybox"

level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)


def tinted(name, colour):
    """A flat-colour instance of the basic shape material, saved beside the map."""
    path = "/Game/StateOfRuin/Maps/AlderCreekMaterials"
    material = unreal.load_asset("%s/%s" % (path, name))
    if not material:
        material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, path, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(
        material, unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(material, "Color", unreal.LinearColor(*colour, 1.0))
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material


def tag(actor, label, extra=()):
    actor.tags = [TAG, *extra]
    actor.set_actor_label(label)
    actor.set_folder_path("AlderCreek")
    return actor


def spawn(cls, label, location, rotation=(0.0, 0.0, 0.0), extra=()):
    pitch, yaw, roll = rotation
    actor = actors.spawn_actor_from_class(cls, unreal.Vector(*location), unreal.Rotator(roll, pitch, yaw))
    return tag(actor, label, extra)


def box(label, center, size, material):
    """A cube of `size` cm centred on `center`."""
    actor = spawn(unreal.StaticMeshActor, label, center)
    component = actor.static_mesh_component
    component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube.Cube"))
    component.set_material(0, material)
    component.set_collision_profile_name("BlockAll")
    actor.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    return actor


def wall(label, start, end, material, height=300.0, thickness=30.0):
    """An axis-aligned wall standing on the ground from `start` to `end` (x, y)."""
    length_x = abs(end[0] - start[0]) + thickness
    length_y = abs(end[1] - start[1]) + thickness
    centre = ((start[0] + end[0]) / 2.0, (start[1] + end[1]) / 2.0, height / 2.0)
    return box(label, centre, (length_x, length_y, height), material)


def site(name, x, y, z=0.0, index=0):
    return spawn(unreal.TargetPoint, "Slice_%s_%d" % (name, index), (x, y, z), extra=("Slice.%s" % name,))


def sign(text, location, yaw):
    actor = spawn(unreal.TextRenderActor, "Sign_%s" % text, location, (0.0, yaw, 0.0))
    component = actor.text_render
    component.set_text(text)
    component.set_world_size(90.0)
    component.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    component.set_text_render_color(unreal.Color(235, 235, 235, 255))


def build():
    grid = tinted("MI_Greybox_Building", (0.18, 0.17, 0.15))
    ground = tinted("MI_Greybox_Ground", (0.05, 0.055, 0.035))
    plain = tinted("MI_Greybox_Road", (0.012, 0.012, 0.014))

    # Ground and roads. Road surfaces sit a hair above the ground so they read without affecting movement.
    box("Ground", (2000.0, 0.0, -50.0), (20000.0, 12000.0, 100.0), ground)
    box("Road_Main", (2000.0, 0.0, 1.0), (16000.0, 500.0, 2.0), plain)
    box("Road_Detour", (4000.0, -3200.0, 1.0), (7000.0, 400.0, 2.0), plain)
    box("Road_DetourEast", (7500.0, -1600.0, 1.0), (400.0, 3200.0, 2.0), plain)
    box("Road_DetourWest", (700.0, -1600.0, 1.0), (400.0, 3200.0, 2.0), plain)

    # Zone edge.
    for label, start, end in (("Edge_North", (-8000, 6000), (12000, 6000)), ("Edge_South", (-8000, -6000), (12000, -6000)),
                              ("Edge_West", (-8000, -6000), (-8000, 6000)), ("Edge_East", (12000, -6000), (12000, 6000))):
        wall(label, start, end, grid, height=600.0, thickness=100.0)

    # Urgent care: one room plus a back treatment bay, door facing the road.
    wall("Clinic_W", (2700, -2400), (2700, -900), grid)
    wall("Clinic_E", (4500, -2400), (4500, -900), grid)
    wall("Clinic_S", (2700, -2400), (4500, -2400), grid)
    wall("Clinic_N_Left", (2700, -900), (3400, -900), grid)
    wall("Clinic_N_Right", (3800, -900), (4500, -900), grid)
    wall("Clinic_Divider", (3600, -2400), (3600, -1700), grid)
    sign("URGENT CARE", (3600.0, -870.0, 340.0), 90.0)

    # Maintenance yard: low fence with a wide gate, and cover inside.
    wall("Yard_W", (3600, 900), (3600, 2900), grid, height=200.0)
    wall("Yard_E", (6600, 900), (6600, 2900), grid, height=200.0)
    wall("Yard_N", (3600, 2900), (6600, 2900), grid, height=200.0)
    wall("Yard_S_Left", (3600, 900), (4500, 900), grid, height=200.0)
    wall("Yard_S_Right", (5500, 900), (6600, 900), grid, height=200.0)
    box("Yard_Container", (5400.0, 1900.0, 130.0), (600.0, 240.0, 260.0), grid)
    box("Yard_Stack", (4300.0, 2400.0, 60.0), (240.0, 240.0, 120.0), grid)
    sign("MAINTENANCE YARD", (5000.0, 880.0, 260.0), -90.0)

    # Abandoned cars for cover along the road.
    for index, (x, y) in enumerate(((2100.0, -180.0), (5200.0, 170.0), (8200.0, -120.0))):
        box("Car_%d" % index, (x, y, 75.0), (430.0, 190.0, 150.0), grid)

    # West gate: the validated way out.
    box("Gate_PostL", (-4500.0, -400.0, 250.0), (100.0, 100.0, 500.0), grid)
    box("Gate_PostR", (-4500.0, 400.0, 250.0), (100.0, 100.0, 500.0), grid)
    sign("COUNTY GATE", (-4450.0, 0.0, 560.0), 0.0)
    sign("PICKUP", (1500.0, 560.0, 200.0), -90.0)
    sign("FOOT EXIT", (-1500.0, 2100.0, 250.0), -90.0)

    # Sites the director reads.
    site("Insertion", 0.0, 0.0)
    site("Radio", 900.0, 420.0, 70.0)
    site("Clinic", 4300.0, -2200.0, 90.0)
    site("Sample", 3000.0, -2200.0, 45.0)
    for index, (x, y) in enumerate(((4200.0, 1500.0), (5900.0, 2500.0), (6200.0, 1400.0))):
        site("Yard", x, y, 40.0, index)
    site("TruckStart", 9500.0, 0.0)
    site("Extract", 1500.0, 0.0)
    site("Detour", 7500.0, -3200.0, 0.0, 0)
    site("Detour", 700.0, -3200.0, 0.0, 1)
    site("Detour", 700.0, 0.0, 0.0, 2)
    site("Egress", -4500.0, 0.0)
    site("FootExit", -1500.0, 2200.0, 100.0)
    for index, (x, y) in enumerate(((3200.0, -1300.0), (4100.0, -1500.0), (4900.0, -700.0), (6500.0, -1500.0))):
        site("Walker", x, y, 100.0, index)
    for index, (x, y) in enumerate(((5800.0, 2300.0), (6300.0, 1100.0))):
        site("Raider", x, y, 100.0, index)

    # Night lighting that still lets the greybox be read.
    moon = spawn(unreal.DirectionalLight, "Moon", (0.0, 0.0, 1000.0), (-40.0, 35.0, 0.0))
    moon_light = moon.get_component_by_class(unreal.DirectionalLightComponent)
    moon_light.set_mobility(unreal.ComponentMobility.MOVABLE)
    moon_light.set_intensity(3.0)
    moon_light.set_light_color(unreal.LinearColor(0.55, 0.65, 0.9, 1.0))
    moon_light.set_atmosphere_sun_light(True)
    spawn(unreal.SkyAtmosphere, "SkyAtmosphere", (0.0, 0.0, 0.0))
    sky = spawn(unreal.SkyLight, "SkyLight", (0.0, 0.0, 800.0))
    sky_light = sky.get_component_by_class(unreal.SkyLightComponent)
    sky_light.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky_light.set_editor_property("real_time_capture", True)
    for label, x, y, colour in (("Lamp_Pickup", 1500.0, 400.0, (1.0, 0.75, 0.4)), ("Lamp_Clinic", 3600.0, -1500.0, (0.8, 0.9, 1.0)),
                                ("Lamp_Yard", 5000.0, 1800.0, (1.0, 0.6, 0.3)), ("Lamp_Gate", -4300.0, 0.0, (1.0, 0.2, 0.15))):
        lamp = spawn(unreal.PointLight, label, (x, y, 450.0))
        light = lamp.get_component_by_class(unreal.PointLightComponent)
        light.set_mobility(unreal.ComponentMobility.MOVABLE)
        light.set_intensity(400.0)
        light.set_attenuation_radius(2500.0)
        light.set_light_color(unreal.LinearColor(*colour, 1.0))

    # Fixed exposure: auto exposure would lift the night back to daylight and blow out the lamps.
    volume = spawn(unreal.PostProcessVolume, "NightExposure", (0.0, 0.0, 0.0))
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    for name, value in (("override_auto_exposure_min_brightness", True), ("auto_exposure_min_brightness", 1.5),
                        ("override_auto_exposure_max_brightness", True), ("auto_exposure_max_brightness", 1.5)):
        settings.set_editor_property(name, value)
    volume.set_editor_property("settings", settings)

    spawn(unreal.PlayerStart, "PlayerStart", (0.0, 0.0, 120.0))

    bounds = spawn(unreal.NavMeshBoundsVolume, "NavBounds", (2000.0, 0.0, 100.0))
    bounds.set_actor_scale3d(unreal.Vector(105.0, 62.0, 5.0))

    # A script-run editor never ticks long enough to bake tiles, so the zone generates them when it loads.
    meshes = [a for a in actors.get_all_level_actors() if isinstance(a, unreal.RecastNavMesh)]
    for navmesh in meshes or [spawn(unreal.RecastNavMesh, "NavMesh", (0.0, 0.0, 0.0))]:
        navmesh.set_editor_property("runtime_generation", unreal.RuntimeGenerationType.DYNAMIC)

    director_class = unreal.load_class(None, "/Script/SOR_Slice.SORSliceDirector")
    if not director_class:
        raise RuntimeError("SOR_Slice is not built; build the editor target first.")
    spawn(director_class, "SliceDirector", (0.0, 0.0, 200.0))


def main():
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL_PATH):
        level_editor.load_level(LEVEL_PATH)
        for actor in actors.get_all_level_actors():
            if TAG in [str(t) for t in actor.tags]:
                actors.destroy_actor(actor)
    else:
        if not level_editor.new_level(LEVEL_PATH):
            raise RuntimeError("Could not create " + LEVEL_PATH)

    game_mode = unreal.load_class(None, GAME_MODE_CLASS)
    if not game_mode:
        raise RuntimeError("SOR_Slice is not built; build the editor target first.")
    build()
    editor.get_editor_world().get_world_settings().set_editor_property("default_game_mode", game_mode)
    unreal.SystemLibrary.execute_console_command(editor.get_editor_world(), "RebuildNavigation")
    if not level_editor.save_current_level():
        raise RuntimeError("Could not save " + LEVEL_PATH)
    unreal.log("SOR_ALDERCREEK_BUILT actors=%d" % len([a for a in actors.get_all_level_actors() if TAG in [str(t) for t in a.tags]]))


main()
