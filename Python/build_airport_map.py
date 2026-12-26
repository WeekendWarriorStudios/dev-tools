"""Builds /Game/ColossusRising/Airport/Maps/Airport: a runway, taxiway, apron with parked airliners, terminal, hangar, control
tower, fuel farm, garage and fire station from the AirportKit, with two aircraft in the air. Everything can be brought down.

Needs the kit imported (import_transport_kits.py) and broken (break_kits.py), and an editor that ticks:
    UnrealEditor.exe "<ColossusRising.uproject>" -ExecCmds="py <this file>" -RenderOffscreen -unattended -nosplash -nosound
It closes the editor when done. Each large building is one Geometry Collection made from the kit's own layout, because
hundreds of separate actors would cost too much. Lengths are in cm. The teams start south and north of the apron.
"""

import json
import math
import os
import sys
import time

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import city_life  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["KITS_AS_MODULE"] = "1"
import break_kits

LAYOUT = os.path.join(os.environ.get("TRANSPORT_KITS", r"C:\Users\pruss\My Drive\BlenderAssets\TransportationKits"),
                      "AirportKit", "FBX", "AirportKit_layout.json")
LEVEL = "/Game/ColossusRising/Airport/Maps/Airport"
ASSEMBLIES = "/Game/ColossusRising/Airport/Assemblies"
LOOKS = "/Game/ColossusRising/Airport/Materials"
SURFACES = "/Game/Environment/TextureLibrary/VoxelSurfaces/"
KIT = "/Game/ColossusRising/Kits/Airport"
TAG = "CR_Airport"
HALF = 25000
SPAWNS = [(0, -8000, 90), (0, 11000, -90)]

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.EditorAssetLibrary
V = unreal.Vector


def spawn(cls, label, folder, location=(0, 0, 0), yaw=0.0, pitch=0.0):
    actor = actors.spawn_actor_from_class(cls, V(*location), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
    actor.tags = [TAG]
    actor.set_actor_label(label)
    actor.set_folder_path("Airport/" + folder)
    return actor


def kit_meshes():
    return {p.split(".")[1]: p.split(".")[0] for p in assets.list_assets(KIT, recursive=True) if p.split(".")[1].startswith("SM_")}


def assembly(name, parts, meshes, tier, shift=(0.0, 0.0), skip=()):
    """One kit piece for many placed meshes. Returns it, with what was left out."""
    used, places, low, high, missing, clear = [], [], [1e9] * 3, [-1e9] * 3, set(), False
    for part in parts:
        # "/Game/.../Name.Name", and a name may hold a dot of its own, which the import turned into an underscore.
        tail = part["Mesh"].rsplit("/", 1)[-1]
        mesh_name = tail[:len(tail) // 2].replace(".", "_")
        if mesh_name.startswith("SK_"):
            mesh_name = "SM_" + mesh_name[3:]  # The kit's skinned pieces stand still here.
        if any(word in mesh_name for word in skip):
            continue
        if mesh_name not in meshes:
            missing.add(mesh_name)
            continue
        mesh = unreal.load_asset(meshes[mesh_name])
        x, y, z = part["Location"]
        place = unreal.Transform(V(x + shift[0], y + shift[1], z), unreal.Rotator(roll=0, pitch=0, yaw=part.get("Yaw", 0.0)))
        used.append(mesh)
        places.append(place)
        box = mesh.get_bounding_box()
        for cx in (box.min.x, box.max.x):
            for cy in (box.min.y, box.max.y):
                for cz in (box.min.z, box.max.z):
                    at = place.transform_location(V(cx, cy, cz))
                    for i, v in enumerate((at.x, at.y, at.z)):
                        low[i], high[i] = min(low[i], v), max(high[i], v)
        clear = clear or break_kits.is_clear(mesh)
    if not used:
        raise RuntimeError(name + " has no meshes: " + ", ".join(sorted(missing)))
    rules = unreal.WWSBreakRules()
    rules.set_editor_property("chunk_cm", 600.0)
    rules.set_editor_property("max_chunks_per_mesh", 2)
    rules.set_editor_property("nanite", not clear)
    # Wide parts, so that the top one is wide enough to fight on.
    rules.set_editor_property("part_cm", V(3000, 3000, 600) if tier == unreal.ColossusKitTier.LANDMARK else V(1e6, 1e6, 1e6))
    kit, broken, error = unreal.WWSKitBreaker.break_assembly("%s/GC_%s" % (ASSEMBLIES, name), used, places, rules)
    problem = break_kits.write_piece(kit, broken, error, ASSEMBLIES, name, tier, False, V(*low), V(*high))
    if problem:
        raise RuntimeError("%s: %s" % (name, problem))
    if missing:
        unreal.log_warning("AIRPORT %s leaves out %s" % (name, ", ".join(sorted(missing))))
    return unreal.load_asset("%s/DA_%s" % (ASSEMBLIES, name))


def place(piece, label, folder, at, yaw=0.0, high_point=False):
    actor = spawn(unreal.ColossusStructure, label, folder, at, yaw)
    actor.use_kit_piece(piece)
    actor.set_editor_property("high_point", high_point)
    return actor


def build_airfield(layout, meshes):
    archetypes = layout["archetypes"]
    landmark, ground = unreal.ColossusKitTier.LANDMARK, unreal.ColossusKitTier.GROUND

    # Runway: 480 m of it, in eight slabs, so that digging takes out one slab at a time.
    runway = archetypes["Runway"]["parts"]
    middle = 128000.0
    for i in range(8):
        low, high = middle - 24000 + 6000 * i, middle - 24000 + 6000 * (i + 1)
        parts = [p for p in runway if low <= p["Location"][0] < high]
        if parts:
            piece = assembly("Runway_%d" % i, parts, meshes, ground, (-low, 0.0))
            place(piece, "Runway%d" % i, "Pavement", (-24000 + 6000 * i, -19000, 0))
    taxi = assembly("Taxiway", archetypes["Taxiway_200"]["parts"], meshes, ground)
    place(taxi, "Taxiway", "Pavement", (-10000, -13500, 0))
    apron = assembly("Apron", archetypes["Apron_10x6"]["parts"], meshes, ground)
    for i, x in enumerate((-13500, -4500, 4500)):
        place(apron, "Apron%d" % i, "Pavement", (x, 3000, 0))

    buildings = (
        ("Terminal", "Terminal", (-6000, 23500, 0), True),
        ("Hangar", "Hangar", (-20000, 3000, 0), False),  # Hollow: nobody can stand on it.
        ("ControlTower", "ControlTower", (13500, -2500, 0), True),
        ("ParkingGarage", "ParkingGarage", (12000, 20500, 0), True),
        ("FuelFarm", "FuelFarm", (-22500, 14500, 0), False),
        ("FireStation", "FireStation", (15000, 9000, 0), False),
    )
    for label, kind, at, high_point in buildings:
        piece = assembly(kind, archetypes[kind]["parts"], meshes, landmark)
        place(piece, label, "Buildings", at, high_point=high_point)
        unreal.log("AIRPORT built " + label)

    # Stands with their airliners at the gate, nose to the north.
    for kind, plane, x in (("Stand_NarrowBody", "Airliner_NarrowBody", -8500), ("Stand_WideBody", "Airliner_WideBody", 0),
                           ("Stand_Regional", "Airliner_Regional", 8500)):
        piece = assembly(kind, archetypes[kind]["parts"], meshes, ground, skip=("Airliner",))  # Placed on their own.
        place(piece, kind, "Stands", (x, 500, 0))
        aircraft = unreal.load_asset("%s/Aircraft/DA_AK_%s" % (KIT, plane))
        if not aircraft:
            raise RuntimeError("No kit piece for " + plane)
        place(aircraft, plane, "Stands", (x, 1750, 0), 90.0)


def flight(label, piece, points, speed, bank, offset):
    body = place(piece, label + "Body", "Flights", points[0])
    body.set_editor_property("foundation_half_extent_cm", unreal.Vector2D())
    route = spawn(unreal.ColossusRoute, label, "Flights")
    route.set_path([V(*p) for p in points], True, False)
    car = unreal.ColossusRouteCar()
    car.set_editor_property("body", body)
    route.set_editor_property("cars", [car])
    route.set_editor_property("speed_cm_per_second", speed)
    route.set_editor_property("max_bank_degrees", bank)
    route.set_editor_property("offset_seconds", offset)


def build_flights():
    small = unreal.load_asset(KIT + "/Aircraft/DA_AK_Aircraft_TwinProp")
    liner = unreal.load_asset(KIT + "/Aircraft/DA_AK_Airliner_Regional")
    if not small or not liner:
        raise RuntimeError("The flying aircraft have no kit pieces")
    ring = [(34000 * math.cos(a), 30000 * math.sin(a), 11000) for a in (math.tau * i / 8 for i in range(8))]
    flight("HighLoop", liner, ring, 5000.0, 25.0, 0.0)
    # A touch-and-go: low over the runway, where it runs down whoever stands on it, then around behind the buildings.
    pattern = [(-24000, -19000, 3000), (-8000, -19000, 500), (8000, -19000, 500), (24000, -19000, 3000),
               (38000, -6000, 7000), (24000, 2000, 9000), (-24000, 2000, 9000), (-38000, -6000, 7000)]
    flight("TouchAndGo", small, pattern, 4000.0, 30.0, 0.0)


def build_ground():
    turf, soil_look, dirt = (unreal.load_asset(SURFACES + "SurfaceTypes/VST_Env_" + n) for n in ("MeadowTurf", "WastelandDirt", "WastelandRoughSoil"))
    if not (turf and soil_look and dirt):
        raise RuntimeError("The ground surfaces are missing")
    path = LOOKS + "/VMM_Airport"
    blend = unreal.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset(SURFACES + "VMM_ColossusEnv", path)
    blend.set_editor_property("surface_types", [turf, soil_look, dirt])
    assets.save_loaded_asset(blend)
    world = spawn(unreal.VoxelWorld, "AirportVoxelWorld", "Ground")
    world.set_editor_property("mega_material", blend)
    soil = spawn(unreal.VoxelStampActor, "AirportSoil", "Ground", (0, 0, -1000))
    unreal.ColossusTestCity.set_box_stamp(soil, V(2 * HALF + 12000, 2 * HALF + 12000, 2000), turf)
    holes = spawn(unreal.VoxelSculptVolume, "AirportCraters", "Ground")
    terrain = spawn(unreal.ColossusSectorTerrain, "AirportTerrain", "Ground")
    terrain.set_editor_property("sculpt_volume", holes)
    for i, (x, y, yaw) in enumerate(SPAWNS):
        spawn(unreal.PlayerStart, "PlayerStart%d" % i, "Game", (x, y, 430), yaw)
        guard = spawn(unreal.ColossusProtectedArea, "SpawnGuard%d" % i, "Game", (x, y, 0))
        guard.box.set_box_extent(V(700, 700, 3000))
    for label, x, y, sx, sy in (("West", -HALF - 100, 0, 2, 2 * HALF / 100 + 40), ("East", HALF + 100, 0, 2, 2 * HALF / 100 + 40),
                                ("South", 0, -HALF - 100, 2 * HALF / 100 + 40, 2), ("North", 0, HALF + 100, 2 * HALF / 100 + 40, 2)):
        wall = spawn(unreal.StaticMeshActor, "ArenaEdge" + label, "Game", (x, y, 10000))
        wall.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        wall.static_mesh_component.set_collision_profile_name("InvisibleWallDynamic")
        wall.static_mesh_component.set_editor_property("cast_shadow", False)
        wall.set_actor_scale3d(V(sx, sy, 200))
        wall.set_actor_hidden_in_game(True)


def build_sky():
    sun = spawn(unreal.DirectionalLight, "Sun", "Sky", (0, 0, 5000), -35.0, -45.0)
    sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    sun.light_component.set_intensity(8.0)
    spawn(unreal.SkyAtmosphere, "Atmosphere", "Sky")
    spawn(unreal.VolumetricCloud, "Clouds", "Sky")
    sky = spawn(unreal.SkyLight, "SkyLight", "Sky")
    sky.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture", True)
    spawn(unreal.ExponentialHeightFog, "Haze", "Sky").component.set_editor_property("fog_density", 0.008)


def main():
    with open(LAYOUT, encoding="utf-8") as handle:
        layout = json.load(handle)
    if assets.does_asset_exist(LEVEL):
        levels.load_level(LEVEL)
    else:
        levels.new_level(LEVEL)
    for actor in actors.get_all_level_actors():
        if TAG in [str(t) for t in actor.tags]:
            actors.destroy_actor(actor)
    meshes = kit_meshes()
    build_ground()
    build_airfield(layout, meshes)
    build_flights()
    city_life.service_road(LOOKS, HALF, [s[:2] for s in SPAWNS], lambda cls, label, folder, location, rotation: spawn(cls, label, folder, location, rotation[2]))
    build_sky()
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", unreal.ColossusTitanTestGameMode)
    state = {"since": time.time()}

    def tick(_):
        try:
            if "saved" not in state:
                state["saved"] = math.inf
                assets.save_directory(ASSEMBLIES, True, True)
                if not levels.save_current_level():
                    raise RuntimeError("Could not save " + LEVEL)
                state["saved"] = time.time()
            elif time.time() - state["saved"] > 25:
                # Until then Voxel puts together the ground material in the background.
                unreal.unregister_slate_post_tick_callback(state["handle"])
                unreal.log("AIRPORT done")
                unreal.SystemLibrary.quit_editor()
        except Exception as error:
            unreal.log_error("AIRPORT failed: %r" % error)
            unreal.unregister_slate_post_tick_callback(state["handle"])
            unreal.SystemLibrary.quit_editor()

    state["handle"] = unreal.register_slate_post_tick_callback(tick)


try:
    main()
except Exception as error:
    unreal.log_error("AIRPORT failed: %r" % error)
    unreal.SystemLibrary.quit_editor()
    raise
