"""Builds /Game/ColossusRising/Nuclear/Maps/NuclearFacility: a Chernobyl-inspired nuclear power station
built from the imported NuclearKit and its NuclearKit_Site.json layout.

Highlights:
  - Uses Base + Crisis.Breach + Crisis.SteamLeak + Crisis.Scram + Beacon.Alarm + State.Offline layers
    so one reactor block is in active Chernobyl-style crisis while the rest of the complex stands degraded.
  - Groups U1, U2, and Site into destructible ColossusStructure Geometry Collection assemblies (mirroring
    build_airport_map.py) so performance stays high even with 1,700+ placed kit pieces.
  - Overcast Soviet-grey atmosphere, dense olive-ash fog, muted sun, faint Cherenkov blue glow on the
    breached unit, and red alarm beacon lights.
  - Wasteland dirt/soil/mud voxel terrain (fully diggable), arena boundary walls, and two PlayerStarts ~220 m apart.

Run headless:
    UnrealEditor.exe "<ColossusRising.uproject>" -ExecCmds="py <this file>" -RenderOffscreen -unattended -nosplash -nosound
"""

import collections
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

SITE_JSON = os.environ.get(
    "NUCLEAR_SITE_JSON",
    r"C:\Users\pruss\My Drive\BlenderAssets\InfrustructureKits\PowerKit\NuclearKit\FBX\NuclearKit_Site.json",
)
LEVEL = "/Game/ColossusRising/Nuclear/Maps/NuclearFacility"
ASSEMBLIES = "/Game/ColossusRising/Nuclear/Assemblies"
LOOKS = "/Game/ColossusRising/Nuclear/Materials"
SURFACES = "/Game/Environment/TextureLibrary/VoxelSurfaces/"
KIT = "/Game/ColossusRising/Kits/Nuclear"
TAG = "CR_NuclearFacility"

# Medium-to-large industrial footprint centered around NuclearKit_Site.json (X: -23000..26000, Y: -10000..24300)
SHIFT_X = -1500.0
SHIFT_Y = -7000.0
HALF = 28000  # 560 m x 560 m arena fighting ground (clipped cleanly around the full station)
SPAWNS = [(-11000, -11000, 45.0), (11000, 9000, -135.0)]

# Chernobyl crisis layering: keep base station + active breach/steam/scram/alarm indicators.
ACTIVE_LAYERS = {
    "Base",
    "Crisis.Breach",
    "Crisis.SteamLeak",
    "Crisis.Scram",
    "Beacon.Alarm",
    "State.Offline",
}

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.EditorAssetLibrary
V = unreal.Vector


def spawn(cls, label, folder, location=(0, 0, 0), yaw=0.0, pitch=0.0):
    actor = actors.spawn_actor_from_class(cls, V(*location), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
    actor.tags = [TAG]
    actor.set_actor_label(label)
    actor.set_folder_path("NuclearFacility/" + folder)
    return actor


def kit_meshes():
    return {
        p.split(".")[1]: p.split(".")[0]
        for p in assets.list_assets(KIT, recursive=True)
        if p.split(".")[1].startswith("SM_")
    }


def make_assembly(name, entries, meshes, tier):
    """Combines multiple placed NuclearKit entries into one destructible Geometry Collection kit piece."""
    used, places, low, high, missing, clear = [], [], [1e9] * 3, [-1e9] * 3, set(), False
    for entry in entries:
        tail = entry["Mesh"].rsplit("/", 1)[-1]
        mesh_name = tail.split(".")[0].replace(".", "_")
        if mesh_name not in meshes:
            missing.add(mesh_name)
            continue
        mesh = unreal.load_asset(meshes[mesh_name])
        if not mesh:
            missing.add(mesh_name)
            continue
        x = entry["X"] + SHIFT_X
        y = entry["Y"] + SHIFT_Y
        z = entry["Z"]
        yaw = entry.get("Yaw", 0.0)
        place = unreal.Transform(V(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
        used.append(mesh)
        places.append(place)
        box = mesh.get_bounding_box()
        for cx in (box.min.x, box.max.x):
            for cy in (box.min.y, box.max.y):
                for cz in (box.min.z, box.max.z):
                    at = place.transform_location(V(cx, cy, cz))
                    for i, val in enumerate((at.x, at.y, at.z)):
                        low[i] = min(low[i], val)
                        high[i] = max(high[i], val)
        clear = clear or break_kits.is_clear(mesh)

    if not used:
        unreal.log_warning("NUCLEAR %s had no valid meshes (missing: %s)" % (name, ", ".join(sorted(missing))))
        return None

    rules = unreal.WWSBreakRules()
    rules.set_editor_property("chunk_cm", 700.0)
    rules.set_editor_property("max_chunks_per_mesh", 2)
    rules.set_editor_property("nanite", not clear)
    rules.set_editor_property(
        "part_cm",
        V(3200, 3200, 600) if tier == unreal.ColossusKitTier.LANDMARK else V(1e6, 1e6, 1e6),
    )
    kit, broken, error = unreal.WWSKitBreaker.break_assembly("%s/GC_%s" % (ASSEMBLIES, name), used, places, rules)
    problem = break_kits.write_piece(kit, broken, error, ASSEMBLIES, name, tier, False, V(*low), V(*high))
    if problem:
        unreal.log_error("NUCLEAR %s: %s" % (name, problem))
        return None
    if missing:
        unreal.log_warning("NUCLEAR %s omitted %d missing meshes" % (name, len(missing)))
    return unreal.load_asset("%s/DA_%s" % (ASSEMBLIES, name))


def place_piece(piece, label, folder, at=(0, 0, 0), yaw=0.0, high_point=False):
    actor = spawn(unreal.ColossusStructure, label, folder, at, yaw)
    actor.use_kit_piece(piece)
    actor.set_editor_property("high_point", high_point)
    return actor


def chunk_entries(entries, cell_size=12000.0):
    """Spacially buckets site entries into manageable cells so each assembly stays performant."""
    buckets = collections.defaultdict(list)
    for e in entries:
        gx = int(math.floor((e["X"] + SHIFT_X) / cell_size))
        gy = int(math.floor((e["Y"] + SHIFT_Y) / cell_size))
        buckets[(gx, gy)].append(e)
    return buckets


def build_station(site_data, meshes):
    landmark = unreal.ColossusKitTier.LANDMARK
    filtered = [e for e in site_data if e.get("Layer", "Base") in ACTIVE_LAYERS]
    by_group = collections.defaultdict(list)
    for e in filtered:
        by_group[e.get("Group", "Site")].append(e)

    # Build Reactor Unit 1 & Unit 2 (mark reactor domes/blocks as high points for Vertical Dominance)
    for group_name in ("U1", "U2"):
        group_entries = by_group.get(group_name, [])
        if not group_entries:
            continue
        is_breached = group_name == "U2"
        # Split into lower and upper or spatial halves so they collapse dramatically
        buckets = chunk_entries(group_entries, cell_size=16000.0)
        for idx, ((gx, gy), items) in enumerate(sorted(buckets.items())):
            asm_name = "Reactor_%s_%d" % (group_name, idx)
            piece = make_assembly(asm_name, items, meshes, landmark)
            if piece:
                place_piece(piece, asm_name, "Reactors", (0, 0, 0), high_point=True)
                unreal.log("NUCLEAR placed %s (%d parts)" % (asm_name, len(items)))
        if is_breached:
            # Compute center of U2 for eerie Cherenkov cyan glow + red alarm lights
            cx = sum(e["X"] + SHIFT_X for e in group_entries) / len(group_entries)
            cy = sum(e["Y"] + SHIFT_Y for e in group_entries) / len(group_entries)
            cherenkov = spawn(unreal.PointLight, "CherenkovGlow_U2", "Atmosphere", (cx, cy, 1800))
            cherenkov.light_component.set_light_color(unreal.LinearColor(0.08, 0.55, 1.0, 1.0))
            cherenkov.light_component.set_intensity(180000.0)
            cherenkov.light_component.set_attenuation_radius(6500.0)
            cherenkov.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)

            alarm = spawn(unreal.PointLight, "CrisisAlarm_U2", "Atmosphere", (cx + 1200, cy - 1200, 3200))
            alarm.light_component.set_light_color(unreal.LinearColor(1.0, 0.08, 0.04, 1.0))
            alarm.light_component.set_intensity(95000.0)
            alarm.light_component.set_attenuation_radius(4800.0)
            alarm.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)

    # Build surrounding Site (fences, control building, switchyard, auxiliary blocks) in spatial cells
    site_entries = by_group.get("Site", [])
    site_buckets = chunk_entries(site_entries, cell_size=14000.0)
    for idx, ((gx, gy), items) in enumerate(sorted(site_buckets.items())):
        asm_name = "SiteCell_%d_%d" % (gx + 5, gy + 5)
        piece = make_assembly(asm_name, items, meshes, landmark)
        if piece:
            high_pt = idx < 2  # Ensure at least 4 total high points across reactors + site blocks
            place_piece(piece, asm_name, "Site", (0, 0, 0), high_point=high_pt)
            unreal.log("NUCLEAR placed %s (%d parts)" % (asm_name, len(items)))


def build_ground():
    dirt = unreal.load_asset(SURFACES + "SurfaceTypes/VST_Env_WastelandDirt")
    soil_look = unreal.load_asset(SURFACES + "SurfaceTypes/VST_Env_WastelandRoughSoil")
    mud = unreal.load_asset(SURFACES + "SurfaceTypes/VST_Env_WastelandMud")
    if not (dirt and soil_look and mud):
        raise RuntimeError("Wasteland ground surfaces missing in " + SURFACES)

    path = LOOKS + "/VMM_NuclearFacility"
    blend = (
        unreal.load_asset(path)
        if assets.does_asset_exist(path)
        else assets.duplicate_asset(SURFACES + "VMM_ColossusEnv", path)
    )
    blend.set_editor_property("surface_types", [dirt, soil_look, mud])
    assets.save_loaded_asset(blend)

    world = spawn(unreal.VoxelWorld, "NuclearVoxelWorld", "Ground")
    world.set_editor_property("mega_material", blend)
    soil = spawn(unreal.VoxelStampActor, "NuclearSoil", "Ground", (0, 0, -1000))
    unreal.ColossusTestCity.set_box_stamp(soil, V(2 * HALF + 14000, 2 * HALF + 14000, 2000), dirt)
    holes = spawn(unreal.VoxelSculptVolume, "NuclearCraters", "Ground")
    terrain = spawn(unreal.ColossusSectorTerrain, "NuclearTerrain", "Ground")
    terrain.set_editor_property("sculpt_volume", holes)

    for i, (x, y, yaw) in enumerate(SPAWNS):
        spawn(unreal.PlayerStart, "PlayerStart%d" % i, "Game", (x, y, 430), yaw)
        guard = spawn(unreal.ColossusProtectedArea, "SpawnGuard%d" % i, "Game", (x, y, 0))
        guard.box.set_box_extent(V(800, 800, 3000))

    for label, x, y, sx, sy in (
        ("West", -HALF - 100, 0, 2, 2 * HALF / 100 + 40),
        ("East", HALF + 100, 0, 2, 2 * HALF / 100 + 40),
        ("South", 0, -HALF - 100, 2 * HALF / 100 + 40, 2),
        ("North", 0, HALF + 100, 2 * HALF / 100 + 40, 2),
    ):
        wall = spawn(unreal.StaticMeshActor, "ArenaEdge" + label, "Game", (x, y, 10000))
        wall.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        wall.static_mesh_component.set_collision_profile_name("InvisibleWallDynamic")
        wall.static_mesh_component.set_editor_property("cast_shadow", False)
        wall.set_actor_scale3d(V(sx, sy, 200))
        wall.set_actor_hidden_in_game(True)


def build_chernobyl_sky():
    # Overcast, cold, pale-ashy Eastern European sky with dense radioactive-dust haze
    sun = spawn(unreal.DirectionalLight, "ChernobylSun", "Sky", (0, 0, 5000), -55.0, -24.0)
    sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    sun.light_component.set_intensity(4.2)
    sun.light_component.set_light_color(unreal.LinearColor(0.86, 0.88, 0.80, 1.0))

    spawn(unreal.SkyAtmosphere, "Atmosphere", "Sky")
    spawn(unreal.VolumetricCloud, "OvercastClouds", "Sky")

    sky = spawn(unreal.SkyLight, "SkyLight", "Sky")
    sky.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture", True)
    sky.light_component.set_intensity(0.95)

    fog = spawn(unreal.ExponentialHeightFog, "ExclusionZoneFog", "Sky")
    fog.component.set_editor_property("fog_density", 0.022)
    fog.component.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.32, 0.35, 0.30, 1.0))
    fog.component.set_editor_property("fog_height_falloff", 0.14)


def main():
    with open(SITE_JSON, encoding="utf-8") as handle:
        site_data = json.load(handle)

    if assets.does_asset_exist(LEVEL):
        levels.load_level(LEVEL)
    else:
        levels.new_level(LEVEL)

    for actor in actors.get_all_level_actors():
        if TAG in [str(t) for t in actor.tags]:
            actors.destroy_actor(actor)

    meshes = kit_meshes()
    unreal.log("NUCLEAR loaded %d kit meshes" % len(meshes))
    build_ground()
    build_station(site_data, meshes)
    city_life.service_road(LOOKS, HALF, [s[:2] for s in SPAWNS], lambda cls, label, folder, location, rotation: spawn(cls, label, folder, location, rotation[2]))
    build_chernobyl_sky()

    world_settings = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
    world_settings.set_editor_property("default_game_mode", unreal.ColossusTitanTestGameMode)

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
                unreal.unregister_slate_post_tick_callback(state["handle"])
                unreal.log("NUCLEAR done")
                unreal.SystemLibrary.quit_editor()
        except Exception as error:
            unreal.log_error("NUCLEAR failed: %r" % error)
            unreal.unregister_slate_post_tick_callback(state["handle"])
            unreal.SystemLibrary.quit_editor()

    state["handle"] = unreal.register_slate_post_tick_callback(tick)


try:
    main()
except Exception as error:
    unreal.log_error("NUCLEAR failed: %r" % error)
    unreal.SystemLibrary.quit_editor()
    raise
