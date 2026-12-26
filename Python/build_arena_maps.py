"""Turns the layouts of arena_rules.py into levels, /Game/ColossusRising/<Arena>/Maps/<Arena>.

From a terminal, one editor per arena, all nine or those named:
    python dev-tools/Python/build_arena_maps.py [OilRig NeonRooftops ...]
UE_EDITOR names another UnrealEditor.exe. Inside the editor the arena comes from the variable ARENA.

It needs an editor that ticks, because PCG works in the background. Only actors tagged by an earlier run are replaced.
The buildings and destructible procedural bridges are generated again on every run.
"""

import math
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


EXTRA_BUILDERS = {
    "Airport": os.path.join(HERE, "build_airport_map.py"),
    "NuclearFacility": os.path.join(HERE, "build_nuclear_facility_map.py"),
}


def launch(names):
    """Runs the editor once per arena across all 12 catalog maps (10 arena_rules + 2 kit-layout builders)."""
    arenas = [a for a in arena_rules.plan() if not names or a.id in names]
    extras = [(k, v) for k, v in EXTRA_BUILDERS.items() if not names or k in names]
    known = {a.id for a in arena_rules.plan()} | set(EXTRA_BUILDERS)
    unknown = set(names) - known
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
    for name, script_path in extras:
        if not os.path.exists(script_path):
            print("Missing builder script for %s: %s" % (name, script_path))
            failed.append(name)
            continue
        log = os.path.join(os.path.dirname(PROJECT), "Saved", "Logs", "Build_%s.log" % name)
        started = time.time()
        print("Building %s via %s, log in %s" % (name, os.path.basename(script_path), log), flush=True)
        res = subprocess.run([EDITOR, PROJECT, "-ExecCmds=py %s" % script_path.replace("\\", "/"), "-RenderOffscreen", "-unattended",
                              "-nosplash", "-nosound", "-abslog=" + log], timeout=3600)
        ok = res.returncode == 0
        print("%s %s after %.0f s" % (name, "built" if ok else "FAILED", time.time() - started), flush=True)
        if not ok:
            failed.append(name)
    return 1 if failed else 0


if unreal is None:
    sys.exit(launch(sys.argv[1:]))


SURFACES = "/Game/Environment/TextureLibrary/VoxelSurfaces/"
GENERATOR_MATERIALS = "/WWS_BuildingGenerator/Materials/"
GRAPH = "/Game/ColossusRising/Ruins/PCG_RuinedBuilding"
BUILDING_DOLLARS_PER_SQUARE_METRE = 20000.0
BRIDGE_DOLLARS_PER_PART = 250000.0

ROAD_STYLE = {
    "asphalt": ((0.06, 0.065, 0.075), 0.72, 0.0),
    "concrete": ((0.38, 0.37, 0.35), 0.85, 0.0),
    "cobble": ((0.44, 0.39, 0.31), 0.88, 0.0),
    "dirt": ((0.34, 0.25, 0.16), 0.94, 0.0),
    "industrial": ((0.14, 0.13, 0.12), 0.78, 0.15),
    "steel": ((0.22, 0.24, 0.27), 0.45, 0.75),
}

BRIDGE_STYLE = {
    "steel_truss": ("M_BuildingMetal", (0.28, 0.21, 0.13), 0.35),
    "concrete_girder": ("M_BuildingConcrete", (0.48, 0.47, 0.44), 0.0),
    "stone_arch": ("M_BuildingConcrete", (0.58, 0.54, 0.46), 0.0),
}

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


def simple_pbr_material(name, color, roughness, metallic=0.0):
    m = asset(ROOT + "/Materials", name, unreal.Material, unreal.MaterialFactoryNew())
    edit.delete_all_material_expressions(m)

    col_node = edit.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -320, -180)
    col_node.set_editor_property("constant", unreal.LinearColor(*color, 1.0))
    edit.connect_material_property(col_node, "", unreal.MaterialProperty.MP_BASE_COLOR)

    r_node = edit.create_material_expression(m, unreal.MaterialExpressionConstant, -320, -20)
    r_node.set_editor_property("r", roughness)
    edit.connect_material_property(r_node, "", unreal.MaterialProperty.MP_ROUGHNESS)

    if metallic > 0.0:
        met_node = edit.create_material_expression(m, unreal.MaterialExpressionConstant, -320, 120)
        met_node.set_editor_property("r", metallic)
        edit.connect_material_property(met_node, "", unreal.MaterialProperty.MP_METALLIC)

    edit.recompile_material(m)
    assets.save_loaded_asset(m)
    return m


def fluid_material(fluid):
    """Animated water, lava, or ice surface using dual-layer scrolling world-space noise."""
    m = asset(ROOT + "/Materials", "M_Fluid", unreal.Material, unreal.MaterialFactoryNew())
    edit.delete_all_material_expressions(m)
    kind = fluid.get("kind", "lava" if fluid.get("glow") else "water")

    # World-space scrolling coordinate driver so ripples/magma never look like a flat solid plane.
    tex_coord = edit.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -950, 0)
    tex_coord.set_editor_property("u_tiling", 48.0 if kind == "water" else 22.0)
    tex_coord.set_editor_property("v_tiling", 48.0 if kind == "water" else 22.0)

    pan = edit.create_material_expression(m, unreal.MaterialExpressionPanner, -740, -60)
    pan.set_editor_property("speed_x", 0.04 if kind == "water" else 0.015)
    pan.set_editor_property("speed_y", 0.025 if kind == "water" else 0.01)
    edit.connect_material_expressions(tex_coord, "", pan, "Coordinate")

    noise = edit.create_material_expression(m, unreal.MaterialExpressionNoise, -520, -60)
    noise.set_editor_property("scale", 2.8 if kind == "water" else 1.4)
    noise.set_editor_property("levels", 3)
    edit.connect_material_expressions(pan, "", noise, "Position")

    base_col = edit.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -320, -240)
    base_col.set_editor_property("constant", unreal.LinearColor(*fluid["color"], 1.0))
    edit.connect_material_property(base_col, "", unreal.MaterialProperty.MP_BASE_COLOR)

    # Subtle roughness ripple variation.
    r_min = edit.create_material_expression(m, unreal.MaterialExpressionConstant, -360, 0)
    r_max = edit.create_material_expression(m, unreal.MaterialExpressionConstant, -360, 90)
    if kind == "ice":
        r_min.set_editor_property("r", 0.14)
        r_max.set_editor_property("r", 0.36)
    elif kind == "lava":
        r_min.set_editor_property("r", 0.28)
        r_max.set_editor_property("r", 0.72)
    else:
        r_min.set_editor_property("r", 0.03)
        r_max.set_editor_property("r", 0.16)
    r_lerp = edit.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -180, 20)
    edit.connect_material_expressions(r_min, "", r_lerp, "A")
    edit.connect_material_expressions(r_max, "", r_lerp, "B")
    edit.connect_material_expressions(noise, "", r_lerp, "Alpha")
    edit.connect_material_property(r_lerp, "", unreal.MaterialProperty.MP_ROUGHNESS)

    if fluid["glow"]:
        glow_col = edit.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -380, 240)
        glow_col.set_editor_property("constant", unreal.LinearColor(*fluid["glow"], 1.0))
        mul = edit.create_material_expression(m, unreal.MaterialExpressionMultiply, -180, 240)
        edit.connect_material_expressions(glow_col, "", mul, "A")
        edit.connect_material_expressions(noise, "", mul, "B")
        edit.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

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
        unreal.ColossusTestCity.set_ball_stamp(actor, m["r"], kinds[m["surface"]], 180.0, 1, m["hole"])
        actor.set_actor_scale3d(V(1.0, 1.0, m["height"] / max(1.0, m["r"])))

    # Organic carved waterways (rivers, canals, arroyos, lava fissures) using smoothed hole stamps.
    cut_idx = 0
    for wi, w in enumerate(ARENA.waterways):
        w_surface = kinds[min(w.get("surface", 2), len(kinds) - 1)]
        step = max(350.0, w["width"] * 0.45)
        for px, py, _ in arena_rules.sample_polyline(w["points"], step):
            radius = w["width"] * 0.58
            top_z = ARENA.height_at(px, py)
            actor = spawn(unreal.VoxelStampActor, "WaterCut_%02d_%03d" % (wi, cut_idx), "Waterways", (px, py, top_z + 20.0))
            unreal.ColossusTestCity.set_ball_stamp(actor, radius, w_surface, 160.0, 2, True)
            actor.set_actor_scale3d(V(1.0, 1.0, max(0.22, (w["depth"] + 60.0) / max(1.0, radius))))
            cut_idx += 1

    # 3D Voxel overhangs: elevated flattened rock shelves titans can walk underneath.
    for oi, oh in enumerate(ARENA.overhangs):
        oh_surface = kinds[min(oh.get("surface", 1), len(kinds) - 1)]
        actor = spawn(unreal.VoxelStampActor, "Overhang_%02d" % oi, "Caves", (oh["x"], oh["y"], oh["z"]))
        unreal.ColossusTestCity.set_ball_stamp(actor, oh["r"], oh_surface, 200.0, 2, False)
        actor.set_actor_scale3d(V(1.0, 1.0, max(0.18, oh["thickness"] / max(1.0, oh["r"]))))

    # 3D Voxel caves & flank tunnels carved cleanly through ridges/cliffs at higher priority.
    cave_idx = 0
    for ci, cv in enumerate(ARENA.caves):
        cv_surface = kinds[min(cv.get("surface", 1), len(kinds) - 1)]
        pts = cv["points"]
        rad = cv["radius"]
        for i in range(len(pts) - 1):
            x1, y1, z1 = pts[i]
            x2, y2, z2 = pts[i + 1]
            seg_len = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2)
            steps = max(1, int(seg_len / max(260.0, rad * 0.55)))
            for k in range(steps + 1):
                t = k / steps
                px = x1 + (x2 - x1) * t
                py = y1 + (y2 - y1) * t
                pz = z1 + (z2 - z1) * t
                actor = spawn(unreal.VoxelStampActor, "Cave_%02d_%03d" % (ci, cave_idx), "Caves", (px, py, pz))
                unreal.ColossusTestCity.set_ball_stamp(actor, rad, cv_surface, 180.0, 3, True)
                cave_idx += 1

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
        water.set_actor_scale3d(V(2000, 2000, 1))

    for i, s in enumerate(ARENA.spawns):
        spawn(unreal.PlayerStart, "PlayerStart%d" % i, "Game", (s["x"], s["y"], s["z"] + 430), (0, 0, s["yaw"]))
        guard = spawn(unreal.ColossusProtectedArea, "SpawnGuard%d" % i, "Game", (s["x"], s["y"], s["z"]))
        guard.box.set_box_extent(V(700, 700, 3000))
    long = 2 * half / 100 + 40
    for label, x, y, sx, sy in (("West", -half - 100, 0, 2, long), ("East", half + 100, 0, 2, long), ("South", 0, -half - 100, long, 2), ("North", 0, half + 100, long, 2)):
        wall = spawn(unreal.StaticMeshActor, "ArenaEdge" + label, "Game", (x, y, 10000))
        wall.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        wall.static_mesh_component.set_collision_profile_name("InvisibleWallDynamic")
        wall.static_mesh_component.set_editor_property("cast_shadow", False)
        wall.set_actor_hidden_in_game(True)
        wall.set_is_temporarily_hidden_in_editor(True)
        wall.set_actor_scale3d(V(sx, sy, 200))


def build_roads():
    """Place ground-conforming road ribbon segments with curbs and optional lane markings."""
    cube_mesh = unreal.load_asset("/Engine/BasicShapes/Cube")
    mats = {}
    curb_mat = simple_pbr_material("M_RoadCurb", (0.50, 0.49, 0.46), 0.85)
    stripe_mat = simple_pbr_material("M_RoadStripe", (0.85, 0.72, 0.24), 0.65)
    seg_id = 0
    for ri, r in enumerate(ARENA.roads):
        col, rough, metal = ROAD_STYLE.get(r["kind"], ROAD_STYLE["asphalt"])
        if r["kind"] not in mats:
            mats[r["kind"]] = simple_pbr_material("M_Road_" + r["kind"], col, rough, metal)
        mat = mats[r["kind"]]
        pts = r["points"]
        zs = r["z"]
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            z1, z2 = zs[i], zs[i + 1]
            length = math.hypot(x2 - x1, y2 - y1)
            if length < 100.0:
                continue
            cx, cy, cz = (x1 + x2) * 0.5, (y1 + y2) * 0.5, (z1 + z2) * 0.5
            yaw = math.degrees(math.atan2(y2 - y1, x2 - x1))
            pitch = -math.degrees(math.atan2(z2 - z1, length))
            deck = spawn(unreal.StaticMeshActor, "Road_%02d_%02d" % (ri, seg_id), "Roads", (cx, cy, cz + 6.0), (0, pitch, yaw))
            part = deck.static_mesh_component
            part.set_static_mesh(cube_mesh)
            part.set_material(0, mat)
            part.set_collision_profile_name("BlockAll")
            deck.set_actor_scale3d(V(length / 100.0 + 0.4, r["width"] / 100.0, 0.14))

            if r["curbs"]:
                nx = -math.sin(math.radians(yaw))
                ny = math.cos(math.radians(yaw))
                offset = r["width"] * 0.5 + 35.0
                for side in (-1, 1):
                    curb = spawn(unreal.StaticMeshActor, "Curb_%02d_%02d_%d" % (ri, seg_id, 0 if side < 0 else 1), "Roads",
                                 (cx + nx * side * offset, cy + ny * side * offset, cz + 18.0), (0, pitch, yaw))
                    cp = curb.static_mesh_component
                    cp.set_static_mesh(cube_mesh)
                    cp.set_material(0, curb_mat)
                    cp.set_collision_profile_name("NoCollision")
                    curb.set_actor_scale3d(V(length / 100.0, 0.65, 0.34))

            if r["markings"]:
                dash_step = 750.0
                n_dashes = max(1, int(length / dash_step))
                for d in range(n_dashes):
                    t = (d + 0.5) / n_dashes
                    dx = x1 + (x2 - x1) * t
                    dy = y1 + (y2 - y1) * t
                    dz = z1 + (z2 - z1) * t
                    stripe = spawn(unreal.StaticMeshActor, "Stripe_%02d_%02d_%02d" % (ri, seg_id, d), "Roads",
                                   (dx, dy, dz + 14.0), (0, pitch, yaw))
                    sp = stripe.static_mesh_component
                    sp.set_static_mesh(cube_mesh)
                    sp.set_material(0, stripe_mat)
                    sp.set_collision_profile_name("NoCollision")
                    sp.set_editor_property("cast_shadow", False)
                    stripe.set_actor_scale3d(V(3.2, 0.24, 0.04))
            seg_id += 1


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
            unreal.log_warning("Skipping missing scatter mesh: " + group["mesh"])
            continue
        actor = spawn(unreal.Actor, "Scatter_%s_%02d" % (group.get("kind", "foliage"), i), "Scatter")
        root = subobjects.k2_gather_subobject_data_for_instance(actor)[0]
        handle, why = subobjects.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent))
        part = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobjects.k2_find_subobject_data_from_handle(handle))
        if not part:
            raise RuntimeError("No instances for %s: %s" % (group["mesh"], why))
        part.set_editor_property("static_mesh", unreal.load_asset(group["mesh"]))
        part.set_collision_profile_name("BlockAll" if group.get("collide", False) else "NoCollision")
        transforms = []
        for entry in group["places"]:
            x, y, z, yaw, size = entry[:5]
            tilt = entry[5] if len(entry) > 5 else 0.0
            transforms.append(unreal.Transform(V(x, y, z), unreal.Rotator(roll=tilt * 0.6, pitch=tilt, yaw=yaw), V(size, size, size)))
        part.add_instances(transforms, False, True)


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
        lamp.light_component.set_intensity(2500.0)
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


def collect_bridge_parts():
    """Convert ARENA.bridges into destructible WWSBuildingGenerator jobs (piers + girder deck spans)."""
    jobs = []
    for br in ARENA.bridges:
        bstyle = br["style"]
        # Load-bearing piers seated from bed up to deck soffit.
        for pi, pier in enumerate(br["piers"]):
            height_cm = max(380, pier["top_z"] - pier["base_z"])
            storeys = max(1, int(round(height_cm / float(arena_rules.STOREY))))
            jobs.append({
                "kind": "bridge_pier",
                "label": "%s_Pier%02d" % (br["name"], pi),
                "folder": "Bridges",
                "x": pier["x"], "y": pier["y"], "z": pier["base_z"],
                "yaw": br["yaw"],
                "bays": 1, "deep": 1, "storeys": storeys,
                "bay_cm": max(260, int(pier["radius"] * 1.9)),
                "style": "bridge_" + bstyle,
                "footprint": 0, "ruin": 0.0, "lost": 0.0,
                "window": 0.0 if bstyle != "steel_truss" else 0.35,
            })
        # Modular deck girder spans seated across piers.
        for si, sp in enumerate(br["spans"]):
            bays = max(2, int(round(sp["length"] / 520.0)))
            deep = max(2, int(round(sp["width"] / 520.0)))
            jobs.append({
                "kind": "bridge_span",
                "label": "%s_Span%02d" % (br["name"], si),
                "folder": "Bridges",
                "x": sp["x"], "y": sp["y"], "z": sp["z"] - 360,
                "yaw": sp["yaw"],
                "bays": bays, "deep": deep, "storeys": 1,
                "bay_cm": 520,
                "style": "bridge_" + bstyle,
                "footprint": 0, "ruin": 0.0, "lost": 0.0,
                "window": 0.25 if bstyle == "steel_truss" else 0.0,
            })
    return jobs


def start_building(index, plan, graph, looks):
    folder = plan.get("folder", "Buildings")
    label = plan.get("label", "Generator%02d" % index)
    g = spawn(unreal.WWSBuildingGenerator, "Gen_" + label, folder, (plan["x"], plan["y"], plan["z"]), (0, 0, plan["yaw"]))
    g.get_component_by_class(unreal.PCGComponent).set_graph(graph)
    style = ARENA.styles[plan["style"]]
    seed = 500 + index
    bay_cm = plan.get("bay_cm", arena_rules.BAY)
    win_share = plan.get("window", style["window"])
    for key, value in (("Seed", seed), ("BaysX", plan["bays"]), ("BaysY", plan["deep"]), ("Storeys", plan["storeys"]), ("BayCm", bay_cm),
                       ("BayVariation", 0.0), ("SetbackChance", 0.0), ("Footprint", plan["footprint"]), ("PodiumStoreys", 0), ("WindowShare", win_share),
                       ("ParapetCm", 35 if plan.get("kind") == "bridge_span" else 0), ("Ruin", plan["ruin"]), ("LostPanels", plan["lost"])):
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
    build_roads()
    build_props()
    build_scatter()
    build_sky()
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", unreal.ColossusTitanTestGameMode)

    # Ensure bridge styles exist for any destructible bridges in this arena.
    for bstyle, (parent, tint, win) in BRIDGE_STYLE.items():
        ARENA.styles["bridge_" + bstyle] = {"parent": parent, "tint": tint, "window": win}

    graph = building_graph()
    looks = {name: facade(name, style) for name, style in ARENA.styles.items()}
    todo = list(enumerate(list(ARENA.buildings) + collect_bridge_parts()))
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
                    if plan.get("kind", "").startswith("bridge_"):
                        building.set_editor_property("value", BRIDGE_DOLLARS_PER_PART)
                        building.set_actor_label(plan["label"])
                        building.set_folder_path(ARENA.id + "/Bridges")
                    else:
                        area = plan["bays"] * plan["deep"] * (arena_rules.BAY / 100.0) ** 2
                        building.set_editor_property("value", area * plan["storeys"] * (1.0 - 0.6 * plan["ruin"]) * BUILDING_DOLLARS_PER_SQUARE_METRE)
                        building.set_actor_label("Building%02d_%s" % (index, plan["style"]))
                        building.set_folder_path(ARENA.id + "/Buildings")
                    building.tags = [TAG]
                    built.append(building)
                    actors.destroy_actor(g)
                    state["busy"] = None
                elif result != "Generating" or time.time() - since > 120:
                    raise RuntimeError("structure %d: %s" % (index, result))
            elif todo:
                index, plan = todo.pop(0)
                state["busy"] = (index, plan, start_building(index, plan, graph, looks), time.time())
            elif "saved" not in state:
                state["saved"] = float("inf")
                finish()
                state["saved"] = time.time()
            elif time.time() - state["saved"] > 25:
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
