"""Builds /Game/ColossusRising/Ruins/Maps/CrumblingRuin: a dead city that the forest is taking back. A sunken plaza inside a
ring of stone pillars, eight half-fallen towers around it, rubble mounds, craters and trees. Everything that stands can be
climbed and brought down, and the ground can be dug.

Like build_park_arena_map.py it needs an editor that ticks, so it cannot run as a commandlet:
    UnrealEditor.exe "<ColossusRising.uproject>" -ExecCmds="py <this file>" -RenderOffscreen -unattended -nosplash -nosound
It closes the editor when done. Only actors tagged by an earlier run are replaced, and buildings only if their recipe
changed. Lengths are in cm. The teams start in the south and the north. The layout is the same after half a turn, so that
neither side has the better half; only the seeds of the ruins differ.
"""

import hashlib
import json
import math
import random
import time

import unreal

LEVEL = "/Game/ColossusRising/Ruins/Maps/CrumblingRuin"
RUINS = "/Game/ColossusRising/Ruins"
BUILDINGS = RUINS + "/Buildings"
LOOKS = RUINS + "/Materials"
SURFACES = "/Game/Environment/TextureLibrary/VoxelSurfaces/"
FOREST = "/Game/MWBroadleafForest/Meshes/"
KIT = "/WWS_BuildingGenerator/Materials/"
GRAPH = "/Game/ColossusRising/Ruins/PCG_RuinedBuilding"
TAG = "CR_CrumblingRuin"

HALF = 13000                  # half size of the ground that can be fought on
PLAZA = 4300                  # radius of the open middle
SPAWNS = [(0, -10800, 90), (0, 10800, -90)]
DOLLARS_PER_SQUARE_METRE = 20000.0

# Name: material and tint.
STYLES = {
    "old_stone": ("M_BuildingConcrete", (0.36, 0.36, 0.30)),
    "mossy": ("M_BuildingConcrete", (0.24, 0.29, 0.17)),
    "old_brick": ("M_BuildingBrick", (0.17, 0.075, 0.045)),
}
# Half of the ruins; the other half stands across the middle.
# x, y, yaw, bays wide, bays deep, storeys, footprint, how ruined, panels lost, style.
RUINED = [
    (8300, -4300, 90, 5, 4, 13, 0, 0.40, 0.22, "old_stone"),
    (8600, 3600, 90, 4, 4, 9, 1, 0.55, 0.35, "old_brick"),
    (5200, 9000, 0, 5, 4, 7, 2, 0.60, 0.40, "mossy"),
    (-4900, 8700, 0, 4, 4, 15, 0, 0.35, 0.20, "old_stone"),
]
PILLARS = 10                  # around the plaza
PILLAR_RING = 5000
MOUNDS = [(2700, -7600, 1500, 0.30), (10300, 200, 1700, 0.34), (-1900, 1900, 1100, 0.24)]
CRATERS = [(4700, -2300, 1000, 0.45), (-3100, -5900, 900, 0.5)]

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
edit = unreal.MaterialEditingLibrary
V = unreal.Vector


def both(items):
    """Every (x, y, ...) and the same one half a turn around the middle."""
    return [side for item in items for side in (item, (-item[0], -item[1], *item[2:]))]


def spawn(cls, label, folder, location=(0, 0, 0), rotation=(0, 0, 0), tags=()):
    actor = actors.spawn_actor_from_class(cls, V(*location), unreal.Rotator(roll=rotation[0], pitch=rotation[1], yaw=rotation[2]))
    actor.tags = [TAG, *tags]
    actor.set_actor_label(label)
    actor.set_folder_path("CrumblingRuin/" + folder)
    return actor


def look(name, parent, tint):
    path = f"{LOOKS}/{name}"
    i = unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name, LOOKS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(i, unreal.load_asset(KIT + parent))
    edit.set_material_instance_vector_parameter_value(i, "Tint", unreal.LinearColor(*tint, 1.0))
    edit.update_material_instance(i)
    assets.save_loaded_asset(i)
    return i


def scatter(label, folder, mesh, places, tags=(), solid=False):
    """One actor that draws many copies of a mesh. Without collision unless solid."""
    actor = spawn(unreal.Actor, label, folder, tags=tags)
    root = subobjects.k2_gather_subobject_data_for_instance(actor)[0]
    handle, why = subobjects.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent))
    part = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobjects.k2_find_subobject_data_from_handle(handle))
    if not part:
        raise RuntimeError("No instances for %s: %s" % (label, why))
    part.set_editor_property("static_mesh", unreal.load_asset(mesh))
    part.set_collision_profile_name("BlockAll" if solid else "NoCollision")
    part.add_instances([unreal.Transform(V(*at), unreal.Rotator(roll=0, pitch=0, yaw=yaw), V(size, size, size)) for at, yaw, size in places], False, True)
    return actor


def surface(name):
    return unreal.load_asset(SURFACES + "SurfaceTypes/VST_Env_" + name)


def ball(label, location, radius, scale, kind, hole):
    actor = spawn(unreal.VoxelStampActor, label, "Ground", location)
    unreal.ColossusTestCity.set_ball_stamp(actor, radius, kind, 150.0, 1, hole)
    actor.set_actor_scale3d(V(*scale))


def build_ground():
    moss, stones, dirt = surface("ForestMoss"), surface("ForestStones"), surface("ForestDirt")
    if not (moss and stones and dirt):
        raise RuntimeError("The forest ground surfaces are missing")
    path = LOOKS + "/VMM_CrumblingRuin"
    blend = unreal.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset(SURFACES + "VMM_ColossusEnv", path)
    blend.set_editor_property("surface_types", [moss, stones, dirt])
    assets.save_loaded_asset(blend)
    world = spawn(unreal.VoxelWorld, "RuinVoxelWorld", "Ground")
    world.set_editor_property("mega_material", blend)
    # 20 m deep, twice the depth of bedrock. It runs on behind the invisible walls, under the forest.
    soil = spawn(unreal.VoxelStampActor, "RuinSoil", "Ground", (0, 0, -1000))
    unreal.ColossusTestCity.set_box_stamp(soil, V(2 * HALF + 12000, 2 * HALF + 12000, 2000), moss)
    ball("PlazaHollow", (0, 0, 0), PLAZA, (1.0, 1.0, 0.055), stones, True)
    for i, (x, y, radius, flat) in enumerate(both(MOUNDS)):
        ball("Mound%d" % i, (x, y, -150), radius, (1.0, 1.0, flat), stones, False)
    for i, (x, y, radius, flat) in enumerate(both(CRATERS)):
        ball("Crater%d" % i, (x, y, 0), radius, (1.0, 1.0, flat), dirt, True)
    craters = spawn(unreal.VoxelSculptVolume, "RuinCraters", "Ground")
    terrain = spawn(unreal.ColossusSectorTerrain, "RuinTerrain", "Ground")
    terrain.set_editor_property("sculpt_volume", craters)
    for i, (x, y, yaw) in enumerate(SPAWNS):
        spawn(unreal.PlayerStart, "PlayerStart%d" % i, "Game", (x, y, 430), (0, 0, yaw))
        guard = spawn(unreal.ColossusProtectedArea, "SpawnGuard%d" % i, "Game", (x, y, 0))
        guard.box.set_box_extent(V(700, 700, 3000))
    for label, x, y, sx, sy in (("West", -HALF - 100, 0, 2, 300), ("East", HALF + 100, 0, 2, 300), ("South", 0, -HALF - 100, 300, 2), ("North", 0, HALF + 100, 300, 2)):
        # Not climbable, because it is not of the static kind.
        wall = spawn(unreal.StaticMeshActor, "ArenaEdge" + label, "Game", (x, y, 10000))
        wall.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        wall.static_mesh_component.set_collision_profile_name("InvisibleWallDynamic")
        wall.static_mesh_component.set_editor_property("cast_shadow", False)
        wall.set_actor_hidden_in_game(True)
        wall.set_is_temporarily_hidden_in_editor(True)
        wall.set_actor_scale3d(V(sx, sy, 200))


def build_nature(plans):
    dice = random.Random(41)
    trees = [FOREST + "Trees/Beech/SM_BF_TreeBeechLarge_" + c for c in "ABCD"] + [FOREST + "Trees/Oak/SM_BF_TreeOakLarge_" + c for c in "ABCD"]
    young = [FOREST + "Trees/Beech/SM_BF_TreeBeechMedium_" + c for c in "ABC"] + [FOREST + "Trees/Oak/SM_BF_TreeOakMedium_" + c for c in "ABC"]
    rocks = [FOREST + "Rocks/SM_BF_RockLarge_" + c for c in "AB"] + [FOREST + "Rocks/SM_BF_Rock_" + c for c in "ABCD"]
    logs = [FOREST + "Debris/SM_BF_DebrisFallenTree_" + c for c in "AB"]
    places, kept = {}, []

    def free(x, y, room):
        """Clear of the plaza, the starts, the way between them, and anything that stands."""
        if math.hypot(x, y) < PILLAR_RING + 900 or any(math.dist((x, y), s[:2]) < 1900 for s in SPAWNS) or (abs(x) < 900 and abs(y) < HALF):
            return False
        if any(math.dist((x, y), p["at"][:2]) < p["reach"] + 500 for p in plans):
            return False
        return all(math.dist((x, y), q) > room for q in kept)

    def put(mesh, x, y, size, sink=15.0):
        places.setdefault(mesh, []).append(((x, y, -sink), dice.uniform(0, 360), size))
        kept.append((x, y))

    for _ in range(5000):
        x, y = dice.uniform(-HALF + 500, HALF - 500), dice.uniform(-HALF + 500, HALF - 500)
        if len(kept) < 130 and not any(math.dist((x, y), m[:2]) < m[2] for m in both(MOUNDS) + both(CRATERS)) and free(x, y, 950):
            big = dice.random() < 0.45
            put(dice.choice(trees if big else young), x, y, dice.uniform(0.6, 0.95) if big else dice.uniform(1.0, 1.5))
    # The forest beyond the edge closes the view.
    for _ in range(9000):
        x, y = dice.uniform(-HALF - 5000, HALF + 5000), dice.uniform(-HALF - 5000, HALF + 5000)
        if max(abs(x), abs(y)) > HALF + 500 and len(kept) < 620 and all(math.dist((x, y), q) > 750 for q in kept):
            put(dice.choice(trees), x, y, dice.uniform(0.9, 1.4))
    for i, (mesh, where) in enumerate(sorted(places.items())):
        scatter("Trees%02d" % i, "Forest", mesh, where, tags=("RuinTree",))
    # Rubble at the foot of every ruin, and over the mounds. Low enough to step over, so it blocks nobody.
    rubble = {}
    for p in plans:
        for _ in range(16 if p["reach"] > 600 else 4):
            turn, out = dice.uniform(0, math.tau), p["reach"] * dice.uniform(0.85, 1.35)
            x, y = p["at"][0] + out * math.cos(turn), p["at"][1] + out * math.sin(turn)
            rubble.setdefault(dice.choice(rocks), []).append(((x, y, -25.0), dice.uniform(0, 360), dice.uniform(0.5, 1.2)))
    for x, y, _, _ in both(CRATERS):
        rubble.setdefault(dice.choice(logs), []).append(((x + 900, y + 500, 0.0), dice.uniform(0, 360), 1.3))
    for i, (mesh, where) in enumerate(sorted(rubble.items())):
        scatter("Rubble%02d" % i, "Rubble", mesh, where, tags=("RuinRubble",))


def build_far_ground():
    """Ground out to the horizon, so that no sky shows below the trees. It lies under bedrock, where nobody can dig to it."""
    far = spawn(unreal.StaticMeshActor, "FarGround", "Forest", (0, 0, -1100))
    part = far.static_mesh_component
    part.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
    part.set_material(0, look("MI_Ruin_far_ground", "M_BuildingConcrete", (0.035, 0.05, 0.02)))
    part.set_collision_profile_name("NoCollision")
    part.set_editor_property("cast_shadow", False)
    far.set_actor_scale3d(V(10000, 10000, 1))


def build_sky():
    sun = spawn(unreal.DirectionalLight, "Sun", "Sky", (0, 0, 5000), (0, -24, -118))
    sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    sun.light_component.set_intensity(7.0)
    spawn(unreal.SkyAtmosphere, "Atmosphere", "Sky")
    spawn(unreal.VolumetricCloud, "Clouds", "Sky")
    sky = spawn(unreal.SkyLight, "SkyLight", "Sky")
    sky.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture", True)
    fog = spawn(unreal.ExponentialHeightFog, "Mist", "Sky")
    fog.component.set_editor_property("fog_density", 0.014)
    fog.component.set_editor_property("fog_height_falloff", 0.12)
    view = spawn(unreal.PostProcessVolume, "Look", "Sky")
    view.set_editor_property("unbound", True)
    settings = view.get_editor_property("settings")
    for key, value in (("auto_exposure_bias", -0.5), ("bloom_intensity", 0.4), ("color_saturation", unreal.Vector4(0.95, 1.0, 0.92, 1.0)), ("color_contrast", unreal.Vector4(1.08, 1.08, 1.08, 1.0))):
        settings.set_editor_property("override_" + key, True)
        settings.set_editor_property(key, value)
    view.set_editor_property("settings", settings)


def plan_ruins():
    plans = []

    def add(name, x, y, yaw, shape, style):
        reach = 0.5 * math.hypot(shape["BaysX"], shape["BaysY"]) * shape["BayCm"]
        mark = hashlib.md5(json.dumps([shape, style, "v1"], sort_keys=True).encode()).hexdigest()[:10]
        plans.append({"name": name, "at": (x, y, 0), "yaw": yaw, "shape": shape, "style": style, "reach": reach, "mark": "Recipe_" + mark})

    for i, (x, y, yaw, bays, deep, storeys, footprint, ruin, lost, style) in enumerate(RUINED):
        for side in (0, 1):
            s = -1 if side else 1
            add("Tower%d%s" % (i, "AB"[side]), s * x, s * y, yaw + 180 * side, {
                "Seed": 300 + 2 * i + side, "BaysX": bays, "BaysY": deep, "Storeys": storeys, "BayCm": 600, "BayVariation": 0.0, "SetbackChance": 0.0,
                "Footprint": footprint, "PodiumStoreys": 0, "WindowShare": 0.75, "ParapetCm": 0, "Ruin": ruin, "LostPanels": lost}, style)
    for i in range(PILLARS):
        # Turned by half a step, so that the way from start to start runs between two of them.
        turn = math.tau * (i + 0.5) / PILLARS
        storeys = 3 + (i % (PILLARS // 2)) * 2 % 5
        add("Pillar%d" % i, round(PILLAR_RING * math.sin(turn)), round(PILLAR_RING * math.cos(turn)), round(-math.degrees(turn)), {
            "Seed": 400 + i, "BaysX": 1, "BaysY": 1, "Storeys": storeys, "BayCm": 380, "BayVariation": 0.0, "SetbackChance": 0.0,
            "Footprint": 0, "PodiumStoreys": 0, "WindowShare": 0.0, "ParapetCm": 0, "Ruin": 0.0, "LostPanels": 0.0}, "mossy")
    return plans


def ruin_graph():
    """The standard building with the parameters for ruins. The plugin's saved graph is older than those."""
    if assets.does_asset_exist(GRAPH):
        return unreal.load_asset(GRAPH)
    graph = tools.create_asset("PCG_RuinedBuilding", RUINS, unreal.PCGGraph, unreal.PCGGraphFactory())
    if not unreal.WWSBuildingGenerator.author_graph(graph):
        raise RuntimeError("The PCG graph could not be built")
    assets.save_loaded_asset(graph)
    return graph


def start_building(plan, graph):
    g = spawn(unreal.WWSBuildingGenerator, plan["name"], "Buildings", plan["at"], (0, 0, plan["yaw"]))
    g.get_component_by_class(unreal.PCGComponent).set_graph(graph)
    for key, value in plan["shape"].items():
        if not g.set_shape(key, value):
            raise RuntimeError("The building graph has no parameter " + key)
    shell = g.get_editor_property("shell")
    for key, value in (("wall", plan["look"]), ("window_width", 0.5), ("window_bottom", 0.18), ("window_top", 0.86), ("pane_cm", 110),
                       ("seed", plan["shape"]["Seed"]), ("wall_chunk_square_metres", 6.0), ("whole_windows", True)):
        shell.set_editor_property(key, value)
    g.set_editor_property("shell", shell)
    g.set_editor_property("mass_scale", 0.001)
    g.set_editor_property("folder", BUILDINGS)
    g.generate()
    return g


def main():
    if assets.does_asset_exist(LEVEL):
        levels.load_level(LEVEL)
    else:
        levels.new_level(LEVEL)
    plans = plan_ruins()
    marks = {p["mark"]: p for p in plans}
    for actor in actors.get_all_level_actors():
        tags = [str(t) for t in actor.tags]
        if TAG not in tags:
            continue
        plan = next((marks[t] for t in tags if t in marks), None)
        if plan and "done" not in plan and isinstance(actor, unreal.WWSBuilding):
            plan["done"] = actor
            actor.set_actor_location_and_rotation(V(*plan["at"]), unreal.Rotator(roll=0, pitch=0, yaw=plan["yaw"]), False, True)
        else:
            actors.destroy_actor(actor)
    build_ground()
    build_nature(plans)
    build_far_ground()
    build_sky()
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", unreal.ColossusTitanTestGameMode)
    graph = ruin_graph()
    looks = {name: look("MI_Ruin_" + name, *style) for name, style in STYLES.items()}
    todo = [p for p in plans if "done" not in p]
    for p in todo:
        p["look"] = looks[p["style"]]
    unreal.log("CRUMBLING RUIN %d ruins to build, %d kept" % (len(todo), len(plans) - len(todo)))
    state = {"started": time.time(), "busy": None}

    def finish_all():
        used = {p["done"].get_component_by_class(unreal.GeometryCollectionComponent).get_editor_property("rest_collection").get_path_name().split(".")[0] for p in plans}
        assets.save_directory(BUILDINGS, True, True)
        if not levels.save_current_level():
            raise RuntimeError("Could not save " + LEVEL)
        for old in assets.list_assets(BUILDINGS):
            if old.split(".")[0] not in used:
                assets.delete_asset(old)
        unreal.log("CRUMBLING RUIN saved after %.0f s" % (time.time() - state["started"]))

    def tick(_):
        try:
            if state["busy"]:
                plan, g, since = state["busy"]
                result, building = g.get_editor_property("result"), g.get_editor_property("building")
                if building:
                    shape = plan["shape"]
                    area = shape["BaysX"] * shape["BaysY"] * (shape["BayCm"] / 100.0) ** 2
                    building.set_editor_property("value", area * shape["Storeys"] * (1.0 - 0.6 * shape["Ruin"]) * DOLLARS_PER_SQUARE_METRE)
                    building.tags = [TAG, plan["mark"], "RuinBuilding"]
                    building.set_actor_label("Ruin_" + plan["name"])
                    building.set_folder_path("CrumblingRuin/Buildings")
                    plan["done"] = building
                    unreal.log("CRUMBLING RUIN %s: %s" % (plan["name"], result))
                    actors.destroy_actor(g)
                    state["busy"] = None
                elif result != "Generating" or time.time() - since > 120:
                    raise RuntimeError("%s: %s" % (plan["name"], result))
            elif todo:
                plan = todo.pop(0)
                state["busy"] = (plan, start_building(plan, graph), time.time())
            elif "saved" not in state:
                state["saved"] = math.inf   # saving calls this function again
                finish_all()
                state["saved"] = time.time()
            elif time.time() - state["saved"] > 25:
                # Until then Voxel puts together the ground material in the background. A game cannot do that itself: it crashes without it.
                unreal.unregister_slate_post_tick_callback(state["handle"])
                unreal.log("CRUMBLING RUIN done")
                unreal.SystemLibrary.quit_editor()
        except Exception as error:
            unreal.log_error("CRUMBLING RUIN failed: %r" % error)
            unreal.unregister_slate_post_tick_callback(state["handle"])
            unreal.SystemLibrary.quit_editor()

    state["handle"] = unreal.register_slate_post_tick_callback(tick)


try:
    main()
except Exception as error:
    unreal.log_error("CRUMBLING RUIN failed: %r" % error)
    unreal.SystemLibrary.quit_editor()
    raise
