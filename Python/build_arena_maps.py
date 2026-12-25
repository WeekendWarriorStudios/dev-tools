"""Turns the layouts of arena_rules.py into levels, /Game/ColossusRising/<Arena>/Maps/<Arena>.

From a terminal, one editor per arena, all nine or those named:
    python dev-tools/Python/build_arena_maps.py [OilRig NeonRooftops ...]
UE_EDITOR names another UnrealEditor.exe. Inside the editor the arena comes from the variable ARENA.

It needs an editor that ticks, because PCG works in the background. Only actors tagged by an earlier run are replaced.
The buildings are generated again on every run.
"""

import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arena_rules  # noqa: E402

try:
    import unreal
except ImportError:
    unreal = None

PROJECT = os.path.normpath(os.path.join(HERE, "..", "..", "ColossusRising.uproject"))
EDITOR = os.environ.get("UE_EDITOR", r"A:\GE\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe")


def launch(names):
    """Runs the editor once per arena and says which ones did not finish."""
    arenas = [a for a in arena_rules.plan() if not names or a.id in names]
    unknown = set(names) - {a.id for a in arenas}
    if unknown:
        print("No such arena: " + ", ".join(sorted(unknown)))
        return 1
    failed = []
    for a in arenas:
        if a.problems():
            failed.append(a.id)
            print(a.id, "breaks the rules:", "; ".join(a.problems()))
            continue
        log = os.path.join(os.path.dirname(PROJECT), "Saved", "Logs", "Build_%s.log" % a.id)
        started = time.time()
        print("Building %s, log in %s" % (a.id, log), flush=True)
        subprocess.run([EDITOR, PROJECT, "-ExecCmds=py %s" % os.path.abspath(__file__).replace("\\", "/"), "-RenderOffscreen", "-unattended",
                        "-nosplash", "-nosound", "-abslog=" + log], env=dict(os.environ, ARENA=a.id), timeout=3600)
        with open(log, encoding="utf-8", errors="replace") as handle:
            done = "ARENA %s done" % a.id in handle.read()
        print("%s %s after %.0f s" % (a.id, "built" if done else "FAILED", time.time() - started), flush=True)
        if not done:
            failed.append(a.id)
    return 1 if failed else 0


if unreal is None:
    sys.exit(launch(sys.argv[1:]))


SURFACES = "/Game/Environment/TextureLibrary/VoxelSurfaces/"
GENERATOR_MATERIALS = "/WWS_BuildingGenerator/Materials/"
GRAPH = "/Game/ColossusRising/Ruins/PCG_RuinedBuilding"
BUILDING_DOLLARS_PER_SQUARE_METRE = 20000.0

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
edit = unreal.MaterialEditingLibrary
V = unreal.Vector

ARENA = arena_rules.plan(os.environ.get("ARENA"))[0]
ROOT = "/Game/ColossusRising/" + ARENA.id
TAG = "CR_" + ARENA.id


def spawn(cls, label, folder, location=(0, 0, 0), rotation=(0, 0, 0)):
    actor = actors.spawn_actor_from_class(cls, V(*location), unreal.Rotator(roll=rotation[0], pitch=rotation[1], yaw=rotation[2]))
    actor.tags = [TAG]
    actor.set_actor_label(label)
    actor.set_folder_path(ARENA.id + "/" + folder)
    return actor


def asset(folder, name, cls, factory):
    path = folder + "/" + name
    return unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name, folder, cls, factory)


def facade(name, style):
    i = asset(ROOT + "/Materials", "MI_Facade_" + name, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(i, unreal.load_asset(GENERATOR_MATERIALS + style["parent"]))
    edit.set_material_instance_vector_parameter_value(i, "Tint", unreal.LinearColor(*style["tint"], 1.0))
    edit.update_material_instance(i)
    assets.save_loaded_asset(i)
    return i


def fluid_material(fluid):
    """A flat colour, with a glow for lava. It is looked at only: nothing swims, burns or breaks yet."""
    m = asset(ROOT + "/Materials", "M_Fluid", unreal.Material, unreal.MaterialFactoryNew())
    edit.delete_all_material_expressions(m)

    def put(value, material_property, y):
        if isinstance(value, tuple):
            node = edit.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, y)
            node.set_editor_property("constant", unreal.LinearColor(*value, 1.0))
        else:
            node = edit.create_material_expression(m, unreal.MaterialExpressionConstant, -300, y)
            node.set_editor_property("r", value)
        edit.connect_material_property(node, "", material_property)

    put(fluid["color"], unreal.MaterialProperty.MP_BASE_COLOR, -200)
    put(0.08, unreal.MaterialProperty.MP_ROUGHNESS, 0)
    if fluid["glow"]:
        put(fluid["glow"], unreal.MaterialProperty.MP_EMISSIVE_COLOR, 200)
    edit.recompile_material(m)
    assets.save_loaded_asset(m)
    return m


def surface(name):
    found = unreal.load_asset(SURFACES + "SurfaceTypes/VST_Env_" + name)
    if not found:
        raise RuntimeError("No ground surface " + name)
    return found


def box(label, x, y, width, depth, bottom, top, kind):
    actor = spawn(unreal.VoxelStampActor, label, "Ground", (x, y, (bottom + top) / 2))
    unreal.ColossusTestCity.set_box_stamp(actor, V(width, depth, top - bottom), kind)


def build_ground():
    kinds = [surface(n) for n in ARENA.ground]
    path = ROOT + "/Materials/VMM_" + ARENA.id
    blend = unreal.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset(SURFACES + "VMM_ColossusEnv", path)
    blend.set_editor_property("surface_types", kinds)
    assets.save_loaded_asset(blend)
    world = spawn(unreal.VoxelWorld, "VoxelWorld", "Ground")
    world.set_editor_property("mega_material", blend)
    half = ARENA.half
    box("Floor", 0, 0, 2 * half + 12000, 2 * half + 12000, -2000, 0, kinds[0])
    for i, t in enumerate(ARENA.land):
        box("Land%02d" % i, t["x"], t["y"], t["w"], t["d"], -200, t["top"], kinds[t["surface"]])
    for i, m in enumerate(ARENA.mounds):
        actor = spawn(unreal.VoxelStampActor, "Mound%02d" % i, "Ground", (m["x"], m["y"], ARENA.height_at(m["x"], m["y"])))
        unreal.ColossusTestCity.set_ball_stamp(actor, m["r"], kinds[m["surface"]], 150.0, 1, m["hole"])
        actor.set_actor_scale3d(V(1.0, 1.0, m["height"] / m["r"]))
    craters = spawn(unreal.VoxelSculptVolume, "Craters", "Ground")
    terrain = spawn(unreal.ColossusSectorTerrain, "Terrain", "Ground")
    terrain.set_editor_property("sculpt_volume", craters)

    if ARENA.fluid:
        water = spawn(unreal.StaticMeshActor, "Fluid", "Ground", (0, 0, ARENA.fluid["z"]))
        part = water.static_mesh_component
        part.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
        part.set_material(0, fluid_material(ARENA.fluid))
        part.set_collision_profile_name("NoCollision")
        part.set_editor_property("cast_shadow", False)
        # The plane is 1 m wide. It runs on to the horizon.
        water.set_actor_scale3d(V(2000, 2000, 1))

    for i, s in enumerate(ARENA.spawns):
        spawn(unreal.PlayerStart, "PlayerStart%d" % i, "Game", (s["x"], s["y"], s["z"] + 430), (0, 0, s["yaw"]))
        guard = spawn(unreal.ColossusProtectedArea, "SpawnGuard%d" % i, "Game", (s["x"], s["y"], s["z"]))
        guard.box.set_box_extent(V(700, 700, 3000))
    long = 2 * half / 100 + 40
    for label, x, y, sx, sy in (("West", -half - 100, 0, 2, long), ("East", half + 100, 0, 2, long), ("South", 0, -half - 100, long, 2), ("North", 0, half + 100, long, 2)):
        # Not climbable, because it is not of the static kind.
        wall = spawn(unreal.StaticMeshActor, "ArenaEdge" + label, "Game", (x, y, 10000))
        wall.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        wall.static_mesh_component.set_collision_profile_name("InvisibleWallDynamic")
        wall.static_mesh_component.set_editor_property("cast_shadow", False)
        wall.set_actor_hidden_in_game(True)
        wall.set_is_temporarily_hidden_in_editor(True)
        wall.set_actor_scale3d(V(sx, sy, 200))


def build_props():
    names = {p["piece"] for p in ARENA.props}
    paths = {p.split(".")[1]: p.split(".")[0] for p in assets.list_assets("/Game/ColossusRising/Kits", recursive=True) if p.split(".")[1].startswith("DA_")}
    missing = sorted(n for n in names if "DA_" + n not in paths)
    if missing:
        raise RuntimeError("No kit piece for " + ", ".join(missing))
    for i, p in enumerate(ARENA.props):
        actor = spawn(unreal.ColossusStructure, "%s_%02d" % (p["piece"], i), "Props", (p["x"], p["y"], p["z"]), (0, 0, p["yaw"]))
        actor.use_kit_piece(unreal.load_asset(paths["DA_" + p["piece"]]))


def build_scatter():
    for i, group in enumerate(ARENA.scatter):
        if not assets.does_asset_exist(group["mesh"]):
            raise RuntimeError("No mesh " + group["mesh"])
        actor = spawn(unreal.Actor, "Scatter%02d" % i, "Scatter")
        root = subobjects.k2_gather_subobject_data_for_instance(actor)[0]
        handle, why = subobjects.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent))
        part = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobjects.k2_find_subobject_data_from_handle(handle))
        if not part:
            raise RuntimeError("No instances for %s: %s" % (group["mesh"], why))
        part.set_editor_property("static_mesh", unreal.load_asset(group["mesh"]))
        part.set_collision_profile_name("NoCollision")
        part.add_instances([unreal.Transform(V(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw), V(size, size, size))
                            for x, y, z, yaw, size in group["places"]], False, True)


def build_sky():
    pitch, yaw, lux, color, density, haze = ARENA.sky
    sun = spawn(unreal.DirectionalLight, "Sun", "Sky", (0, 0, 5000), (0, pitch, yaw))
    sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    sun.light_component.set_intensity(lux)
    sun.light_component.set_light_color(unreal.LinearColor(*color, 1.0))
    spawn(unreal.SkyAtmosphere, "Atmosphere", "Sky")
    spawn(unreal.VolumetricCloud, "Clouds", "Sky")
    sky = spawn(unreal.SkyLight, "SkyLight", "Sky")
    sky.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture", True)
    fog = spawn(unreal.ExponentialHeightFog, "Haze", "Sky")
    fog.component.set_editor_property("fog_density", density)
    fog.component.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(*haze, 1.0))
    for i, light in enumerate(ARENA.lights):
        lamp = spawn(unreal.PointLight, "Sign%02d" % i, "Lights", (light["x"], light["y"], light["z"]))
        lamp.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        lamp.light_component.set_light_color(unreal.LinearColor(*light["color"], 1.0))
        lamp.light_component.set_intensity(60000.0)
        lamp.light_component.set_attenuation_radius(3000.0)
        lamp.light_component.set_editor_property("cast_shadows", False)


def building_graph():
    if assets.does_asset_exist(GRAPH):
        return unreal.load_asset(GRAPH)
    graph = tools.create_asset("PCG_RuinedBuilding", GRAPH.rsplit("/", 1)[0], unreal.PCGGraph, unreal.PCGGraphFactory())
    if not unreal.WWSBuildingGenerator.author_graph(graph):
        raise RuntimeError("The PCG graph could not be built")
    assets.save_loaded_asset(graph)
    return graph


def start_building(index, plan, graph, looks):
    g = spawn(unreal.WWSBuildingGenerator, "Generator%02d" % index, "Buildings", (plan["x"], plan["y"], plan["z"]), (0, 0, plan["yaw"]))
    g.get_component_by_class(unreal.PCGComponent).set_graph(graph)
    style = ARENA.styles[plan["style"]]
    seed = 500 + index
    for key, value in (("Seed", seed), ("BaysX", plan["bays"]), ("BaysY", plan["deep"]), ("Storeys", plan["storeys"]), ("BayCm", arena_rules.BAY),
                       ("BayVariation", 0.0), ("SetbackChance", 0.0), ("Footprint", plan["footprint"]), ("PodiumStoreys", 0), ("WindowShare", style["window"]),
                       ("ParapetCm", 0), ("Ruin", plan["ruin"]), ("LostPanels", plan["lost"])):
        if not g.set_shape(key, value):
            raise RuntimeError("The building graph has no parameter " + key)
    shell = g.get_editor_property("shell")
    for key, value in (("wall", looks[plan["style"]]), ("window_width", 0.5), ("window_bottom", 0.18), ("window_top", 0.86), ("pane_cm", 110),
                       ("seed", seed), ("wall_chunk_square_metres", 6.0), ("whole_windows", True)):
        shell.set_editor_property(key, value)
    g.set_editor_property("shell", shell)
    g.set_editor_property("mass_scale", 0.001)
    g.set_editor_property("folder", ROOT + "/Buildings")
    g.generate()
    return g


def main():
    problems = ARENA.problems()
    if problems:
        raise RuntimeError("; ".join(problems))
    if assets.does_asset_exist(ARENA.level()):
        levels.load_level(ARENA.level())
    else:
        levels.new_level(ARENA.level())
    for actor in actors.get_all_level_actors():
        if TAG in [str(t) for t in actor.tags]:
            actors.destroy_actor(actor)
    build_ground()
    build_props()
    build_scatter()
    build_sky()
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", unreal.ColossusTitanTestGameMode)
    graph = building_graph()
    looks = {name: facade(name, style) for name, style in ARENA.styles.items()}
    todo = list(enumerate(ARENA.buildings))
    built = []
    state = {"busy": None}

    def stop():
        unreal.unregister_slate_post_tick_callback(state["handle"])
        unreal.SystemLibrary.quit_editor()

    def finish():
        used = {b.get_component_by_class(unreal.GeometryCollectionComponent).get_editor_property("rest_collection").get_path_name().split(".")[0] for b in built}
        assets.save_directory(ROOT + "/Buildings", True, True)
        if not levels.save_current_level():
            raise RuntimeError("Could not save " + ARENA.level())
        for old in assets.list_assets(ROOT + "/Buildings"):
            if old.split(".")[0] not in used:
                assets.delete_asset(old)

    def tick(_):
        try:
            if state["busy"]:
                index, plan, g, since = state["busy"]
                result, building = g.get_editor_property("result"), g.get_editor_property("building")
                if building:
                    area = plan["bays"] * plan["deep"] * (arena_rules.BAY / 100.0) ** 2
                    building.set_editor_property("value", area * plan["storeys"] * (1.0 - 0.6 * plan["ruin"]) * BUILDING_DOLLARS_PER_SQUARE_METRE)
                    building.tags = [TAG]
                    building.set_actor_label("Building%02d_%s" % (index, plan["style"]))
                    building.set_folder_path(ARENA.id + "/Buildings")
                    built.append(building)
                    actors.destroy_actor(g)
                    state["busy"] = None
                elif result != "Generating" or time.time() - since > 120:
                    raise RuntimeError("building %d: %s" % (index, result))
            elif todo:
                index, plan = todo.pop(0)
                state["busy"] = (index, plan, start_building(index, plan, graph, looks), time.time())
            elif "saved" not in state:
                state["saved"] = float("inf")   # saving calls this function again
                finish()
                state["saved"] = time.time()
            elif time.time() - state["saved"] > 25:
                # Until then Voxel puts together the ground material in the background. A game cannot do that itself.
                unreal.log("ARENA %s done" % ARENA.id)
                stop()
        except Exception as error:
            unreal.log_error("ARENA %s failed: %r" % (ARENA.id, error))
            stop()

    state["handle"] = unreal.register_slate_post_tick_callback(tick)


try:
    main()
except Exception as error:
    unreal.log_error("ARENA %s failed: %r" % (ARENA.id, error))
    unreal.SystemLibrary.quit_editor()
    raise
