"""Builds /Game/Maps/Dev/L_MovementTest, a graybox course for the playable motion matching pawn.

Run headless:
    UnrealEditor-Cmd.exe "<absolute path to Alterant.uproject>" -run=pythonscript
        -script="<absolute path to Tools/Python/build_movement_test_level.py>" -unattended -nullrhi
        -ini:Engine:[/Script/PythonScriptPlugin.PythonScriptPluginSettings]:bRunPipInstallOnStartup=False

The level uses AAlterantMovementTestGameMode, so Play spawns AAlterantHumanMotionMatchingPawn wearing the creator's
saved character, or the base MetaHuman male when there is no save. The player starts at the origin facing +X. Each
lane runs along +X and is sized to the WWS_Traversal defaults, so the contextual traversal input (Space) finds it:

    Y = -2400  Vault      blocks 50, 80, and 110 cm high (vault range 35 to 125 cm)
    Y = -1800  Ledges     platforms 150 and 200 cm high to hang from and climb onto (ledge range 45 to 220 cm)
    Y = -1200  Climb      a 700 cm wall, beyond the ledge range
    Y =  -600  Wall run   a 2400 cm wall on the lane's left side; sprint along it and press Space
    Y =     0  Run track  4000 cm straight with a marker every 500 cm for gait, sprint, slide, and dodge
    Y =   600  Stances    a 150 cm ceiling (crouch, 110 cm capsule) then a 106 cm ceiling (prone, 100 cm capsule)
    Y =  1200  Stairs     20 cm steps up to a 300 cm platform that ends in a drop
    Y =  1800  Drops      a ramp up to a 120 cm platform with open edges
    Y =  2800  Pool       a water-filled tank, 160 cm deep, with stairs up to its rim (swimming)

The script is idempotent: it reopens the level if it exists, removes the actors it tagged on the last run, and
rebuilds them. Actors without the tag are left alone.
"""

import unreal

LEVEL_PATH = "/Game/Maps/Dev/L_MovementTest"
GAME_MODE_CLASS = "/Script/Alterant.AlterantMovementTestGameMode"
TAG = "WWS_MovementTest"
CUBE = "/Engine/BasicShapes/Cube.Cube"
GRID_MATERIAL = "/Engine/EngineMaterials/WorldGridMaterial.WorldGridMaterial"

level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cube = unreal.load_asset(CUBE)
grid = unreal.load_asset(GRID_MATERIAL)


def tag(actor, label):
    actor.tags = [TAG]
    actor.set_actor_label(label)
    actor.set_folder_path("MovementTest")
    return actor


def box(label, center, size, yaw=0.0, pitch=0.0):
    """A cube scaled to `size` (cm) whose center is `center`."""
    actor = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*center), unreal.Rotator(0.0, pitch, yaw))
    component = actor.static_mesh_component
    component.set_static_mesh(cube)
    component.set_material(0, grid)
    component.set_collision_profile_name("BlockAll")
    actor.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    component.set_mobility(unreal.ComponentMobility.STATIC)
    return tag(actor, label)


def block_on_floor(label, x, y, length, width, height):
    """A box standing on the floor (z = 0), starting at x and centered on y."""
    return box(label, (x + length * 0.5, y, height * 0.5), (length, width, height))


def label_text(text, x, y, z=260.0):
    actor = actors.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, 180.0))
    component = actor.text_render
    component.set_editor_property("text", text)
    component.set_editor_property("world_size", 40.0)
    component.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    component.set_editor_property("text_render_color", unreal.Color(255, 220, 64, 255))
    return tag(actor, "Label_" + text.split("\n")[0].replace(" ", ""))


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
    sun = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(0.0, -50.0, 30.0))
    sun.light_component.set_editor_property("intensity", 8.0)
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    sun.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    tag(sun, "Sun")
    sky = actors.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 1200), unreal.Rotator())
    sky.light_component.set_editor_property("real_time_capture", True)
    sky.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    tag(sky, "SkyLight")
    tag(actors.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0), unreal.Rotator()), "SkyAtmosphere")
    tag(actors.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, -200), unreal.Rotator()), "HeightFog")
    # The pawn's capsule half-height is 96 cm; start a little above the floor and let it settle.
    tag(actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, 110), unreal.Rotator()), "PlayerStart")
    # Floor: top surface at z = 0.
    box("Floor", (2500.0, 0.0, -50.0), (9000.0, 8000.0, 100.0))


def build_lanes():
    # Vault: blocks 40 cm deep, inside the 35 to 125 cm vault range.
    y = -2400.0
    label_text("VAULT\n50 / 80 / 110 cm\nSpace while moving", 350, y)
    for x, height in ((600.0, 50.0), (1300.0, 80.0), (2000.0, 110.0)):
        block_on_floor("Vault_%d" % height, x, y, 40.0, 400.0, height)

    # Ledges: platforms to hang from and climb onto (45 to 220 cm), each 400 cm deep.
    y = -1800.0
    label_text("LEDGES\n150 / 200 cm\nSpace at the wall,\nSpace again to climb", 350, y)
    block_on_floor("Ledge_150", 700.0, y, 400.0, 400.0, 150.0)
    block_on_floor("Ledge_200", 1700.0, y, 400.0, 400.0, 200.0)

    # Climb: taller than the ledge range, so Space at the wall climbs.
    y = -1200.0
    label_text("CLIMB\n700 cm wall", 350, y)
    block_on_floor("ClimbWall", 800.0, y, 60.0, 500.0, 700.0)

    # Wall run: the wall stands on the lane's left (-Y) side; run along +X beside it.
    y = -600.0
    label_text("WALL RUN\nSprint along the wall,\nSpace", 350, y)
    box("WallRunWall", (700.0 + 1200.0, y - 220.0, 200.0), (2400.0, 40.0, 400.0))
    # Tic-tac: a wall straight ahead at the end of the wall-run lane.
    box("TicTacWall", (3300.0, y, 200.0), (40.0, 500.0, 400.0))

    # Run track with a thin marker every 500 cm to judge gait speed.
    y = 0.0
    label_text("RUN TRACK\nShift sprint, Alt dodge,\nCtrl+Shift slide", 350, y + 250.0)
    for index in range(1, 9):
        x = 500.0 * index
        box("TrackMarker_%d" % index, (x, y, 0.5), (10.0, 400.0, 1.0))

    # Stances: crouch fits under 150 cm (standing is 192 cm), prone fits under 106 cm (crouch is 110 cm).
    y = 600.0
    label_text("STANCES\nCrouch: tap Ctrl\nProne: hold Ctrl", 350, y)
    for name, start, length, clearance in (("Crouch", 800.0, 600.0, 150.0), ("Prone", 1800.0, 600.0, 106.0)):
        box(name + "Ceiling", (start + length * 0.5, y, clearance + 20.0), (length, 400.0, 40.0))
        for side in (-1.0, 1.0):
            box("%sWall_%s" % (name, "L" if side < 0 else "R"), (start + length * 0.5, y + side * 220.0, (clearance + 40.0) * 0.5), (length, 40.0, clearance + 40.0))

    # Stairs up to a 300 cm platform that ends in a drop.
    y = 1200.0
    label_text("STAIRS + DROP\n20 cm steps, 300 cm drop", 350, y)
    step_depth, step_height = 30.0, 20.0
    for index in range(15):
        height = step_height * (index + 1)
        block_on_floor("Stair_%02d" % index, 600.0 + step_depth * index, y, step_depth, 400.0, height)
    block_on_floor("StairPlatform", 600.0 + step_depth * 15, y, 600.0, 400.0, 300.0)

    # Drops: a ramp up to a 120 cm platform with open edges on three sides.
    y = 1800.0
    label_text("RAMP + DROPS\n120 cm edges", 350, y)
    ramp_length = 600.0
    ramp_angle = 11.3  # degrees: rises 120 cm over 600 cm
    box("DropRamp", (600.0 + ramp_length * 0.5, y, 60.0 - 10.0), (ramp_length + 10.0, 400.0, 20.0), pitch=ramp_angle)
    block_on_floor("DropPlatform", 600.0 + ramp_length, y, 600.0, 400.0, 120.0)


def build_pool():
    """A tank whose water body fills it, with stairs up to the rim. Returns the water body actor or None."""
    y = 2800.0
    x0, x1 = 900.0, 2100.0
    y0, y1 = y - 600.0, y + 600.0
    rim, depth = 180.0, 160.0
    label_text("POOL\nWalk up and jump in", 350, y)
    wall = 40.0
    box("PoolWall_W", (x0 - wall * 0.5, y, rim * 0.5), (wall, y1 - y0 + wall * 2, rim))
    box("PoolWall_E", (x1 + wall * 0.5, y, rim * 0.5), (wall, y1 - y0 + wall * 2, rim))
    box("PoolWall_S", ((x0 + x1) * 0.5, y0 - wall * 0.5, rim * 0.5), (x1 - x0, wall, rim))
    box("PoolWall_N", ((x0 + x1) * 0.5, y1 + wall * 0.5, rim * 0.5), (x1 - x0, wall, rim))
    for index in range(9):
        height = 20.0 * (index + 1)
        block_on_floor("PoolStair_%d" % index, x0 - wall - 30.0 * (9 - index), y, 30.0, 300.0, height)

    if not hasattr(unreal, "WaterBodyCustom"):
        unreal.log_warning("The Water plugin is not loaded; the pool has no water.")
        return None
    # A custom water body is a flat volume shaped by a mesh, so it fills the tank exactly.
    water = actors.spawn_actor_from_class(unreal.WaterBodyCustom, unreal.Vector((x0 + x1) * 0.5, y, depth - 10.0), unreal.Rotator())
    tag(water, "PoolWater")
    return water


def configure_world():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    settings = world.get_world_settings()
    game_mode = unreal.load_class(None, GAME_MODE_CLASS)
    if not game_mode:
        raise RuntimeError("Missing " + GAME_MODE_CLASS + "; build the Alterant editor target first.")
    settings.set_editor_property("default_game_mode", game_mode)


def main():
    open_level()
    configure_world()
    build_environment()
    build_lanes()
    water = build_pool()
    if not level_editor.save_current_level():
        raise RuntimeError("Could not save " + LEVEL_PATH)
    count = len([a for a in actors.get_all_level_actors() if TAG in [str(t) for t in a.tags]])
    unreal.log("MOVEMENT_TEST_LEVEL OK %s actors=%d water=%s" % (LEVEL_PATH, count, water.get_name() if water else "none"))


main()
