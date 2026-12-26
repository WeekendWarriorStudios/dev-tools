"""Road traffic and street dressing for the arenas. The planning half is plain Python; build() needs Unreal.

A road is {"points": [(x, y)], "z": [height], "width": cm, "kind": str}. An obstacle is (x, y, half_x, half_y, yaw),
a box on the ground. Lengths are in cm and traffic keeps to the right.
"""

import json
import math
import os
import random

STEP = 250.0              # between the points of a lane
CORNER = 900.0            # radius of a turn in a street that goes round
SPAWN_KEEP = 2000.0       # no traffic this near a start
CAR_HALF_WIDTH = 160.0
MIN_RUN = 4500.0          # a shorter stretch of clear road gets no traffic
CAR_SPACING = 2600.0
MAX_CARS = 32
MAX_PARKED = 20
SPEED = 1100.0
PAVED = ("asphalt", "concrete", "cobble", "industrial", "steel")
SIDEWALK = 280.0

# What drives where, from the vehicle kit's own VehicleKit_Spawn_Weights.csv: [vehicle, category, weight, factory %, weathered %].
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vehicle_mix.json")) as handle:
    MIX = json.load(handle)
LONG = ("Transit", "HeavyTrucks", "Municipal", "Commercial", "Construction", "Emergency", "Specialty")


def pick(rng, district, wide=True):
    """A kit piece for a street of this district. Long vehicles keep to wide roads."""
    rows = [r for r in MIX[district] if wide or r[1] not in LONG]
    car, _, _, factory, weathered = rng.choices(rows, weights=[r[2] for r in rows])[0]
    return "VH_%s_%s_Static" % (car, "Factory" if rng.random() * (factory + weathered) < factory else "Weathered")


def in_box(x, y, box, margin=0.0):
    bx, by, hx, hy, yaw = box
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    dx, dy = x - bx, y - by
    return abs(c * dx + s * dy) <= hx + margin and abs(-s * dx + c * dy) <= hy + margin


def resample(points, step=STEP):
    """Evenly spaced (x, y, z) along a polyline of (x, y, z)."""
    out = [points[0]]
    for a, b in zip(points, points[1:]):
        length = math.dist(a[:2], b[:2])
        n = max(1, int(math.ceil(length / step)))
        out += [tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3)) for k in range(1, n + 1)]
    return out


def road_line(road):
    return [(p[0], p[1], z) for p, z in zip(road["points"], road["z"])]


def is_ring(line):
    return len(line) > 3 and math.dist(line[0][:2], line[-1][:2]) < 1.0


def rounded(line, radius=CORNER):
    """A closed street with its corners turned into arcs. The first point is not repeated."""
    corners, out = line[:-1], []
    for i, b in enumerate(corners):
        a, c = corners[i - 1], corners[(i + 1) % len(corners)]
        cut_a = min(radius, math.dist(a[:2], b[:2]) * 0.45)
        cut_c = min(radius, math.dist(c[:2], b[:2]) * 0.45)
        p = tuple(b[k] + (a[k] - b[k]) * cut_a / max(1.0, math.dist(a[:2], b[:2])) for k in range(3))
        q = tuple(b[k] + (c[k] - b[k]) * cut_c / max(1.0, math.dist(c[:2], b[:2])) for k in range(3))
        for n in range(7):
            t = n / 6
            out.append(tuple((1 - t) ** 2 * p[k] + 2 * t * (1 - t) * b[k] + t * t * q[k] for k in range(3)))
    return out


def offset(line, side, closed):
    """The line moved to the right of its direction by side."""
    out = []
    for i, p in enumerate(line):
        a = line[i - 1] if i or closed else p
        b = line[(i + 1) % len(line)] if i + 1 < len(line) or closed else p
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1.0
        out.append((p[0] - dy / d * side, p[1] + dx / d * side, p[2]))
    return out


def lane_shift(road):
    return road["width"] * (0.2 if road["width"] >= 1200 else 0.25)


def clear_at(p, obstacles, spawns, half):
    if max(abs(p[0]), abs(p[1])) > half - 500:
        return False
    if any(math.dist(p[:2], s) < SPAWN_KEEP for s in spawns):
        return False
    return not any(in_box(p[0], p[1], o, CAR_HALF_WIDTH + 30) for o in obstacles)


def longest_run(line, ok):
    best, run = [], []
    for p in line:
        if ok(p):
            run.append(p)
            if len(run) > len(best):
                best = run
        else:
            run = []
    return list(best)


def turn_around(end, before, radius):
    """Half a circle from the right lane to the other one, beyond the end of the road."""
    dx, dy = end[0] - before[0], end[1] - before[1]
    d = math.hypot(dx, dy) or 1.0
    fx, fy = dx / d, dy / d
    rx, ry = -fy, fx
    return [(end[0] + radius * (rx * math.cos(a) + fx * math.sin(a)), end[1] + radius * (ry * math.cos(a) + fy * math.sin(a)), end[2])
            for a in (math.pi * n / 6 for n in range(1, 6))]


def length_of(loop):
    return sum(math.dist(loop[i - 1][:2], loop[i][:2]) for i in range(len(loop)))


def loops_for(road, obstacles, spawns, half):
    """Closed lanes for one road: two for a street that goes round, else one that turns back at both ends."""
    line = road_line(road)
    shift = lane_shift(road)
    ok = lambda p: clear_at(p, obstacles, spawns, half)
    if is_ring(line):
        ring = resample(rounded(line) + [rounded(line)[0]])[:-1]
        lanes = [offset(ring, shift, True), offset(ring[::-1], shift, True)]
        return [lane for lane in lanes if all(ok(p) for p in lane)]
    dense = resample(line)
    run = longest_run(dense, lambda p: all(ok(q) for q in offset_pair(dense, p, shift)))
    if len(run) < 2 or math.dist(run[0][:2], run[-1][:2]) < MIN_RUN:
        return []
    there = offset(run, shift, False)
    back = offset(run[::-1], shift, False)
    return [there + turn_around(run[-1], run[-2], shift) + back + turn_around(run[0], run[1], shift)]


def offset_pair(line, p, shift):
    i = line.index(p)
    a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1.0
    return [(p[0] - dy / d * side, p[1] + dx / d * side, p[2]) for side in (shift, -shift)]


def crosses(loop, others, gap=2 * CAR_HALF_WIDTH + 40):
    return any(math.dist(p[:2], q[:2]) < gap for other in others for p in loop for q in other)


def plan_traffic(roads, obstacles, spawns, half, seed=0, district="Downtown"):
    """Lanes that never cross each other, so that nothing drives through anything, each with its cars.

    Returns [{"points": [(x, y, z)], "cars": [(piece, behind_cm)], "speed": cm/s}].
    """
    rng = random.Random(seed)
    taken, chosen = [], []
    ordered = sorted(roads, key=lambda r: -length_of(road_line(r)))
    for road in ordered:
        if road.get("kind") not in PAVED + ("dirt",):
            continue
        lanes = loops_for(road, obstacles, spawns, half)
        # The two lanes of one street run side by side, so only other streets count as crossing.
        if not lanes or any(crosses(lane, taken) for lane in lanes):
            continue
        chosen += [(road, lane, length_of(lane)) for lane in lanes]
        taken += lanes
    # Every lane gets its share when there are more places than cars allowed.
    share = min(1.0, MAX_CARS / max(1.0, sum(int(length // CAR_SPACING) for _, _, length in chosen)))
    routes = []
    for road, lane, length in chosen:
        count = int(int(length // CAR_SPACING) * share)
        if count <= 0:
            continue
        cars = []
        for i in range(count):
            behind = i * length / count + rng.uniform(-300, 300)
            cars.append((pick(rng, district, road["width"] >= 1000), round(behind % length)))
        routes.append({"points": lane, "cars": cars, "speed": SPEED * rng.uniform(0.85, 1.1)})
    return routes


def parked_spots(roads, obstacles, spawns, half, seed=0, district="Downtown"):
    """Cars left at the kerb of the wide streets, clear of the driving lanes: (piece, x, y, z, yaw)."""
    rng = random.Random(seed + 1)
    out = []
    for road in roads:
        if road["width"] < 1200 or road.get("kind") not in PAVED:
            continue
        for a, b in zip(road_line(road), road_line(road)[1:]):
            length = math.dist(a[:2], b[:2])
            yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            for side in (-1, 1):
                along = 1500.0
                while along < length - 1500:
                    t = along / length
                    x = a[0] + (b[0] - a[0]) * t - math.sin(math.radians(yaw)) * side * (road["width"] / 2 - 110)
                    y = a[1] + (b[1] - a[1]) * t + math.cos(math.radians(yaw)) * side * (road["width"] / 2 - 110)
                    if rng.random() < 0.3 and clear_at((x, y), obstacles, spawns, half):
                        out.append((pick(rng, district, False), round(x), round(y), round(a[2] + (b[2] - a[2]) * t + 13),
                                    round(yaw + (0 if side > 0 else 180))))
                    along += 750.0
    rng.shuffle(out)
    return out[:MAX_PARKED]


def on_other_road(x, y, roads, own, margin):
    for road in roads:
        if road is own:
            continue
        for (x1, y1), (x2, y2) in zip(road["points"], road["points"][1:]):
            dx, dy = x2 - x1, y2 - y1
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / max(1.0, dx * dx + dy * dy)))
            if math.hypot(x - x1 - t * dx, y - y1 - t * dy) <= road["width"] / 2 + margin:
                return True
    return False


def plan_dressing(roads, obstacles, half):
    """Kerbside pavements, lane lines and lamp posts, as (x, y, z, yaw, size_x, size_y, size_z) of a 1 m cube."""
    out = {"sidewalk": [], "yellow": [], "white": [], "post": [], "arm": [], "lamp": []}
    for road in roads:
        if road.get("kind") not in PAVED:
            continue
        line, width = road_line(road), road["width"]
        for a, b in zip(line, line[1:]):
            length = math.dist(a[:2], b[:2])
            if length < 100:
                continue
            yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            nx, ny = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
            at = lambda t, side: (a[0] + (b[0] - a[0]) * t + nx * side, a[1] + (b[1] - a[1]) * t + ny * side, a[2] + (b[2] - a[2]) * t)
            n = max(1, int(length // 400))
            piece = length / n
            for i in range(n):
                t = (i + 0.5) / n
                for side in (-1, 1):
                    x, y, z = at(t, side * (width / 2 + SIDEWALK / 2))
                    if road["kind"] != "steel" and abs(x) < half and abs(y) < half and not on_other_road(x, y, roads, road, SIDEWALK / 2):
                        out["sidewalk"].append((x, y, z + 12, yaw, piece / 100, SIDEWALK / 100, 0.24))
                if road["kind"] in ("asphalt", "concrete"):
                    for side in (-14, 14):
                        x, y, z = at(t, side)
                        if not on_other_road(x, y, roads, road, 0):
                            out["yellow"].append((x, y, z + 14, yaw, piece / 100, 0.12, 0.02))
                    if width >= 1000:
                        for side in (-1, 1):
                            x, y, z = at(t, side * (width / 2 - 60))
                            if not on_other_road(x, y, roads, road, 0):
                                out["white"].append((x, y, z + 14, yaw, piece / 100, 0.12, 0.02))
            along, side = 1200.0, 1
            while along < length - 400 and road["kind"] in ("asphalt", "concrete", "cobble"):
                x, y, z = at(along / length, side * (width / 2 + SIDEWALK - 60))
                if abs(x) < half - 200 and abs(y) < half - 200 and not on_other_road(x, y, roads, road, 100) \
                        and not any(in_box(x, y, o, 60) for o in obstacles):
                    out["post"].append((x, y, z + 410, yaw, 0.18, 0.18, 8.2))
                    out["arm"].append((x - nx * side * 110, y - ny * side * 110, z + 815, yaw, 0.14, 2.3, 0.12))
                    out["lamp"].append((x - nx * side * 230, y - ny * side * 230, z + 800, yaw, 0.55, 0.45, 0.18))
                along += 2400.0
                side = -side
    return out


# -- Unreal ------------------------------------------------------------------------------------------------------------

def build_traffic(routes, parked, spawn):
    """spawn(cls, label, folder, location, rotation) is the calling builder's own."""
    import unreal
    paths = {p.split(".")[1]: p.split(".")[0] for p in
             unreal.EditorAssetLibrary.list_assets("/Game/ColossusRising/Kits/Vehicles", recursive=True) if p.split(".")[1].startswith(("DA_", "SM_"))}

    def vehicle(piece, label, folder, location, yaw):
        actor = spawn(unreal.ColossusStructure, label, folder, location, (0, 0, yaw))
        actor.use_kit_piece(unreal.load_asset(paths["DA_" + piece]))
        return actor

    for i, (piece, x, y, z, yaw) in enumerate(parked):
        vehicle(piece, "Parked%02d" % i, "Traffic/Parked", (x, y, z), yaw)
    for i, plan in enumerate(routes):
        points = plan["points"]
        cars = []
        for k, (piece, behind) in enumerate(plan["cars"]):
            x, y, z = points[0]
            body = vehicle(piece, "Car%02d_%02d" % (i, k), "Traffic/Moving", (x, y, z + 13), 0)
            # Digging under a moving car must not count as undermining it where it started.
            body.set_editor_property("foundation_half_extent_cm", unreal.Vector2D())
            car = unreal.ColossusRouteCar()
            car.set_editor_property("body", body)
            car.set_editor_property("behind_cm", behind)
            box = unreal.load_asset(paths["SM_" + piece]).get_bounding_box()
            car.set_editor_property("wheelbase_cm", (box.max.x - box.min.x) * 0.35)
            cars.append(car)
        route = spawn(unreal.ColossusRoute, "Traffic%02d" % i, "Traffic", (0, 0, 0), (0, 0, 0))
        route.set_path([unreal.Vector(x, y, z + 13) for x, y, z in points], True, True)
        route.set_editor_property("cars", cars)
        route.set_editor_property("speed_cm_per_second", plan["speed"])
        route.set_editor_property("titan_damage", 0.0)


def material(folder, name, color, roughness, grain=None, size=420.0):
    """A surface textured by world position, so that pieces of any size match. grain names a WWS generator texture."""
    import unreal
    edit, assets = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary
    path = folder + "/" + name
    m = unreal.load_asset(path) if assets.does_asset_exist(path) else \
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    edit.delete_all_material_expressions(m)
    m.set_editor_property("used_with_instanced_static_meshes", True)

    def node(cls, x, y, **values):
        n = edit.create_material_expression(m, getattr(unreal, "MaterialExpression" + cls), x, y)
        for key, value in values.items():
            n.set_editor_property(key, value)
        return n

    tint = node("Constant3Vector", -350, -400, constant=unreal.LinearColor(*color, 1.0))
    if grain:
        place = node("WorldPosition", -1300, 0)
        flat = node("ComponentMask", -1100, 0, r=True, g=True, b=False, a=False)
        edit.connect_material_expressions(place, "", flat, "")

        def sample(scale, y):
            uv = node("Divide", -950, y, const_b=scale)
            edit.connect_material_expressions(flat, "", uv, "A")
            s = node("TextureSample", -800, y, texture=unreal.load_asset("/WWS_BuildingGenerator/Materials/Textures/" + grain),
                     sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
            edit.connect_material_expressions(uv, "", s, "UVs")
            return s

        # The same grain at two sizes, so that no tile shows from above.
        both = node("Multiply", -500, -200)
        edit.connect_material_expressions(sample(size, -300), "R", both, "A")
        edit.connect_material_expressions(sample(size * 6.9, 0), "R", both, "B")
        shade = node("Power", -350, -200, const_exponent=0.5)
        edit.connect_material_expressions(both, "", shade, "Base")
        out = node("Multiply", -150, -300)
        edit.connect_material_expressions(tint, "", out, "A")
        edit.connect_material_expressions(shade, "", out, "B")
        tint = out
    edit.connect_material_property(tint, "", unreal.MaterialProperty.MP_BASE_COLOR)
    edit.connect_material_property(node("Constant", -300, 50, r=roughness), "", unreal.MaterialProperty.MP_ROUGHNESS)
    edit.recompile_material(m)
    assets.save_loaded_asset(m)
    return m


def instances(spawn, label, folder, mesh, places, look, shadow=False):
    """One actor that draws many copies of a mesh, without collision. places are those of plan_dressing."""
    import unreal
    if not places:
        return
    subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    actor = spawn(unreal.Actor, label, folder, (0, 0, 0), (0, 0, 0))
    root = subobjects.k2_gather_subobject_data_for_instance(actor)[0]
    handle, why = subobjects.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent))
    part = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobjects.k2_find_subobject_data_from_handle(handle))
    if not part:
        raise RuntimeError("No instances for %s: %s" % (label, why))
    part.set_editor_property("static_mesh", unreal.load_asset(mesh))
    part.set_collision_profile_name("NoCollision")
    part.set_editor_property("cast_shadow", shadow)
    part.set_material(0, look)
    part.add_instances([unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(sx, sy, sz))
                        for x, y, z, yaw, sx, sy, sz in places], False, True)


def build_dressing(plan, folder, spawn):
    looks = {
        "sidewalk": material(folder, "M_Sidewalk", (0.42, 0.40, 0.37), 0.85, "T_PolishedConcrete01_BC", 260.0),
        "yellow": material(folder, "M_PaintYellow", (0.62, 0.42, 0.03), 0.6),
        "white": material(folder, "M_PaintWhite", (0.62, 0.61, 0.58), 0.6),
        "post": material(folder, "M_LampMetal", (0.05, 0.055, 0.06), 0.45),
        "lamp": material(folder, "M_LampGlass", (0.75, 0.66, 0.45), 0.2),
    }
    looks["arm"] = looks["post"]
    for kind, places in plan.items():
        mesh = "/Engine/BasicShapes/Cylinder" if kind == "post" else "/Engine/BasicShapes/Cube"
        instances(spawn, "Street_" + kind, "Streets", mesh, places, looks[kind], shadow=kind in ("post", "arm"))


def service_road(folder, half, spawns, spawn, district="Industrial", seed=0):
    """For the maps laid out from kits: a road round the inside of the walls, as far in as it takes to be clear."""
    import unreal
    obstacles = []
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(actor, unreal.ColossusStructure):
            middle, extent = actor.get_actor_bounds(False)
            obstacles.append((middle.x, middle.y, extent.x, extent.y, 0))
    width = 1100
    for inset in range(1500, 9000, 500):
        e = half - inset
        road = {"points": [(-e, -e), (e, -e), (e, e), (-e, e), (-e, -e)], "z": [0] * 5, "width": width, "kind": "asphalt"}
        routes = plan_traffic([road], obstacles, spawns, half, seed=seed, district=district)
        if len(routes) == 2:
            break
    else:
        raise RuntimeError("No clear way round the map for a service road")
    asphalt = material(folder, "M_ServiceAsphalt", (0.07, 0.072, 0.078), 0.8, "T_PolishedConcrete01_BC")
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(road["points"], road["points"][1:])):
        deck = spawn(unreal.StaticMeshActor, "ServiceRoad%d" % i, "Streets", ((x1 + x2) / 2, (y1 + y2) / 2, 6), (0, 0, math.degrees(math.atan2(y2 - y1, x2 - x1))))
        deck.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        deck.static_mesh_component.set_material(0, asphalt)
        deck.set_actor_scale3d(unreal.Vector((math.hypot(x2 - x1, y2 - y1) + width) / 100.0, width / 100.0, 0.14))
    build_dressing(plan_dressing([road], obstacles, half), folder, spawn)
    build_traffic(routes, [], spawn)
    unreal.log("SERVICE ROAD with %d cars" % sum(len(r["cars"]) for r in routes))
