"""Build /Game/Environment/Maps/BattleArena — a small-scale Kaiju Battle Arena.

Combines:
  - Voxel Plugin 2 Pro (VoxelWorld assigned VMM_ColossusEnv Mega Material)
  - Fluid Ninja Live (NinjaLive actor covering the central battle bowl)
  - Ultra Dynamic Sky + Ultra Dynamic Weather (driving UDW parameters live)
  - Circular ~120m diameter arena perimeter built from Megascans 4K sandstone & granite rocks
    with 4 cardinal sightlines/entry gaps
  - Central arena combat floor using MI_Voxel_WastelandDirt (anti-tiling, POM, AO, live Fluid Ninja + UDW)
  - Opposing North / South PlayerStarts facing the center

Idempotent: reopens /Game/Environment/Maps/BattleArena if it exists, deletes
only actors tagged with "CR_BattleArena", and rebuilds them.
"""

import json
import math
from pathlib import Path
import unreal

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_PATH = PROJECT_ROOT / "dev-tools" / "battle_arena_report.json"

LEVEL_PATH = "/Game/Environment/Maps/BattleArena"
TAG = "CR_BattleArena"

SKY_CLASS = "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C"
WEATHER_CLASS = "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather.Ultra_Dynamic_Weather_C"
NINJA_CLASS = "/Game/FluidNinjaLive/NinjaLive.NinjaLive_C"

MEGA_MAT_PATH = "/Game/Environment/TextureLibrary/VoxelSurfaces/VMM_ColossusEnv"
FLOOR_MI_PATH = "/Game/Environment/TextureLibrary/VoxelSurfaces/Materials/MI_Voxel_WastelandDirt"
RIM_MI_PATHS = [
    "/Game/Environment/TextureLibrary/VoxelSurfaces/Materials/MI_Voxel_Sandstone",
    "/Game/Environment/TextureLibrary/VoxelSurfaces/Materials/MI_Voxel_GraniteRock",
]
OUTER_MI_PATH = "/Game/Environment/TextureLibrary/VoxelSurfaces/Materials/MI_Voxel_MeadowTurf"

ROCK_MESHES = [
    "/Game/Megascans_4k/3D_Asset/01_Rock_Sandstone_ogyvN/ogyvN_LOD0",
    "/Game/Megascans_4k/3D_Asset/11_Grey_Sandstone_ogAwj/ogAwj_LOD0",
    "/Game/Megascans_4k/3D_Asset/010_Granite_Rock_pdcgj/pdcgj_LOD0",
    "/Game/Megascans_4k/3D_Asset/12_Granite_Rock_ohlx3/ohlx3_LOD0",
    "/Game/Megascans_4k/3D_Asset/06_Granite_Rocks_oheuu/oheuu_LOD0",
    "/Game/Megascans_4k/3D_Asset/13_Granite_Rocks_ohhaY/ohhaY_LOD0",
    "/Game/Megascans_4k/3D_Asset/15_Rocks_ohdbf/ohdbf_LOD0",
]

LOG_AND_ROOT_MESHES = [
    "/Game/Megascans_4k/3D_Asset/02_Tree_Log_pcwqs/pcwqs_LOD0",
    "/Game/Megascans_4k/3D_Asset/18_Tree_Log_phyqK/phyqK_LOD0",
    "/Game/Megascans_4k/3D_Asset/07_Dry_Root_pbpxR/pbpxR_LOD0",
    "/Game/Megascans_4k/3D_Asset/14_Dead_Tree_Root_phyr1/phyr1_LOD0",
]

PCG_FOLDER = "/Game/Environment/PCG"
PCG_GRAPH_NAME = "PCG_BattleArena_Scatter"

TREE_MESH = "/Game/FluidNinjaLive/Meshes/Tree/SM_BlackAlder_Forest_Simple.SM_BlackAlder_Forest_Simple"

MEADOW_FOLIAGE_MESHES = [
    "/Game/MegascansMeadowPack/Tall_Grass_01/Var1/Tall_Grass_01_Var1_LOD0",
    "/Game/MegascansMeadowPack/Tall_Grass_02/Var1/Tall_Grass_02_Var1_LOD0",
    "/Game/MegascansMeadowPack/Tall_Grass_03/Var1/Tall_Grass_03_Var1_LOD0",
    "/Game/MegascansMeadowPack/Grass_01/Var1/Grass_01_Var1_LOD0",
    "/Game/MegascansMeadowPack/Grass_02/Var1/Grass_02_Var1_LOD0",
    "/Game/MegascansMeadowPack/Grass_03/Var1/Grass_03_Var1_LOD0",
    "/Game/MegascansMeadowPack/Weed_01/Var1/Weed_01_Var1_LOD0",
    "/Game/MegascansMeadowPack/Weed_02/Var1/Weed_02_Var1_LOD0",
    "/Game/MegascansMeadowPack/Clovers_01/Var1/Clovers_01_Var1_LOD0",
    "/Game/MegascansMeadowPack/Leaf_Pile_01/Var1/Leaf_Pile_01_Var1_LOD0",
]

CYLINDER_MESH = "/Engine/BasicShapes/Cylinder.Cylinder"
CUBE_MESH = "/Engine/BasicShapes/Cube.Cube"

ARENA_RADIUS_CM = 6000.0   # ~120 m organic natural canyon bowl
RIM_COUNT = 34

level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def tag(actor, label, folder="BattleArena"):
    actor.tags = [TAG]
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    return actor


def open_or_create_level():
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL_PATH):
        if not level_editor.load_level(LEVEL_PATH):
            raise RuntimeError(f"Could not open {LEVEL_PATH}")
        for actor in list(actors_sub.get_all_level_actors()):
            if TAG in [str(t) for t in actor.tags]:
                actors_sub.destroy_actor(actor)
    else:
        unreal.EditorAssetLibrary.make_directory("/Game/Environment/Maps")
        if not level_editor.new_level(LEVEL_PATH, False):
            raise RuntimeError(f"Could not create {LEVEL_PATH}")


def spawn_sky_and_weather():
    created = []
    for path, label in ((SKY_CLASS, "Ultra_Dynamic_Sky"), (WEATHER_CLASS, "Ultra_Dynamic_Weather")):
        cls = unreal.load_class(None, path)
        if cls:
            a = actors_sub.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0), unreal.Rotator())
            if a:
                # Best-effort bright humid overcast + light wetness defaults
                if label == "Ultra_Dynamic_Sky":
                    for prop, val in (("Cloud_Coverage", 0.65), ("Time_of_Day", 10.5)):
                        try:
                            a.set_editor_property(prop, val)
                        except Exception:
                            pass
                tag(a, label, "BattleArena/Atmosphere")
                created.append(label)

    # Low-lying humid canyon mist (ExponentialHeightFog)
    fog_actor = actors_sub.spawn_actor_from_class(
        unreal.ExponentialHeightFog,
        unreal.Vector(0.0, 0.0, 120.0),
        unreal.Rotator(),
    )
    if fog_actor:
        fc = fog_actor.component
        if fc:
            try:
                fc.set_editor_property("fog_density", 0.018)
                fc.set_editor_property("fog_height_falloff", 0.45)
                fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.55, 0.62, 0.58, 1.0))
                fc.set_editor_property("volumetric_fog", True)
                fc.set_editor_property("volumetric_fog_distance", 16000.0)
            except Exception:
                pass
        tag(fog_actor, "ArenaCanyonMist_Fog", "BattleArena/Atmosphere")
        created.append("ArenaCanyonMist_Fog")

    return created


def spawn_creek():
    """Spawn a spline-driven creek winding gently through the canyon floor."""
    report = {"water_body_river": False, "water_zone": False, "fallback_spline": False}
    wz_cls = getattr(unreal, "WaterZone", None)
    if wz_cls:
        wz = actors_sub.spawn_actor_from_class(wz_cls, unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator())
        if wz:
            try:
                wz.set_editor_property("zone_extent", unreal.Vector2D(26000.0, 26000.0))
            except Exception:
                pass
            tag(wz, "ArenaWaterZone", "BattleArena/Creek")
            report["water_zone"] = True

    creek_pts = [
        unreal.Vector(-1800.0, 7400.0, 5.0),
        unreal.Vector(-1150.0, 4600.0, 2.0),
        unreal.Vector(-600.0, 1900.0, 2.0),
        unreal.Vector(-250.0, -400.0, 2.0),
        unreal.Vector(550.0, -2800.0, 2.0),
        unreal.Vector(1350.0, -5400.0, 2.0),
        unreal.Vector(1900.0, -7600.0, 5.0),
    ]

    wbr_cls = getattr(unreal, "WaterBodyRiver", None)
    if wbr_cls:
        river = actors_sub.spawn_actor_from_class(wbr_cls, unreal.Vector(0.0, 0.0, 2.0), unreal.Rotator())
        if river:
            tag(river, "ArenaCreek_WaterBodyRiver", "BattleArena/Creek")
            splines = river.get_components_by_class(unreal.SplineComponent)
            if splines:
                sc = splines[0]
                sc.clear_spline_points(False)
                for pt in creek_pts:
                    sc.add_spline_point(pt, unreal.SplineCoordinateSpace.WORLD, False)
                sc.set_closed_loop(False, True)
                sc.update_spline()
            report["water_body_river"] = True
            return report

    # Fallback editable creek spline if WaterBodyRiver is unavailable
    creek_actor = actors_sub.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 2.0), unreal.Rotator())
    if creek_actor:
        tag(creek_actor, "ArenaCreek_Spline", "BattleArena/Creek")
        sc = _add_component_to_actor(creek_actor, unreal.SplineComponent, "CreekSpline")
        if sc:
            sc.clear_spline_points(False)
            for pt in creek_pts:
                sc.add_spline_point(pt, unreal.SplineCoordinateSpace.WORLD, False)
            sc.set_closed_loop(False, True)
            sc.update_spline()
            report["fallback_spline"] = True
    return report


def spawn_voxel_world():
    report = {"voxel_world_spawned": False, "mega_material_assigned": False, "voxel_world_class": None}
    vw_cls = getattr(unreal, "VoxelWorld", None)
    if not vw_cls:
        return report

    report["voxel_world_class"] = str(vw_cls)
    vw = actors_sub.spawn_actor_from_class(vw_cls, unreal.Vector(0, 0, 0), unreal.Rotator())
    if not vw:
        return report

    tag(vw, "VoxelWorld_BattleArena", "BattleArena/Voxel")
    report["voxel_world_spawned"] = True

    mega_mat = unreal.load_asset(MEGA_MAT_PATH)
    if mega_mat:
        for prop in ("mega_material", "MegaMaterial"):
            try:
                vw.set_editor_property(prop, mega_mat)
                report["mega_material_assigned"] = True
                break
            except Exception as exc:
                report["mega_material_error"] = str(exc)

    return report


def spawn_fluid_ninja_live():
    cls = unreal.load_class(None, NINJA_CLASS)
    if not cls:
        return {"spawned": False, "reason": "NinjaLive class not loaded"}
    a = actors_sub.spawn_actor_from_class(cls, unreal.Vector(0, 0, 20.0), unreal.Rotator())
    if not a:
        return {"spawned": False, "reason": "spawn failed"}
    tag(a, "NinjaLive_ArenaFloor", "BattleArena/VFX")
    # Scale comfortably to span the inner combat bowl (~100m x 100m footprint)
    a.set_actor_scale3d(unreal.Vector(10.0, 10.0, 1.0))
    return {"spawned": True, "label": "NinjaLive_ArenaFloor"}


def spawn_arena_floor_and_rim():
    floor_mat = unreal.load_asset(FLOOR_MI_PATH)
    outer_mat = unreal.load_asset(OUTER_MI_PATH)
    rim_mats = [unreal.load_asset(p) for p in RIM_MI_PATHS]
    rim_mats = [m for m in rim_mats if m]
    cyl = unreal.load_asset(CYLINDER_MESH)
    cube = unreal.load_asset(CUBE_MESH)

    # Central battle bowl floor (120 m diameter cylinder, top at Z=0)
    floor = actors_sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -50.0), unreal.Rotator())
    fc = floor.static_mesh_component
    fc.set_static_mesh(cyl)
    if floor_mat:
        fc.set_material(0, floor_mat)
    fc.set_collision_profile_name("BlockAll")
    floor.set_actor_scale3d(unreal.Vector(120.0, 120.0, 1.0))
    tag(floor, "ArenaFloor_CombatBowl", "BattleArena/Geometry")

    # Outer apron ground (300 m x 300 m meadow turf skirt at Z=-65)
    apron = actors_sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -115.0), unreal.Rotator())
    ac = apron.static_mesh_component
    ac.set_static_mesh(cube)
    if outer_mat:
        ac.set_material(0, outer_mat)
    ac.set_collision_profile_name("BlockAll")
    apron.set_actor_scale3d(unreal.Vector(300.0, 300.0, 1.0))
    tag(apron, "ArenaFloor_OuterMeadow", "BattleArena/Geometry")

    # Perimeter rock/sandstone canyon walls — irregular natural amphitheater with 2 narrow ravine entries (N/S)
    loaded_rocks = [unreal.load_asset(p) for p in ROCK_MESHES]
    loaded_rocks = [m for m in loaded_rocks if m]
    loaded_logs = [unreal.load_asset(p) for p in LOG_AND_ROOT_MESHES]
    loaded_logs = [m for m in loaded_logs if m]

    placed_rocks = 0
    for i in range(RIM_COUNT):
        angle_deg = (360.0 / RIM_COUNT) * i
        # Leave natural narrow canyon ravine gaps on North (90) and South (270) only
        if any(abs((angle_deg - g + 180) % 360 - 180) < 9.0 for g in (90, 270)):
            continue
        rad = math.radians(angle_deg)
        # Organic canyon contour using layered sine modulation (not a sterile circle)
        contour = math.sin(rad * 3.0) * 650.0 + math.cos(rad * 5.0) * 320.0
        r_inner = ARENA_RADIUS_CM + contour
        x = math.cos(rad) * r_inner
        y = math.sin(rad) * r_inner

        # Tier 1: Inner jagged boulders & ledges
        rock = actors_sub.spawn_actor_from_class(
            unreal.StaticMeshActor,
            unreal.Vector(x, y, -160.0 + (i % 3) * 55.0),
            unreal.Rotator((i % 3 - 1) * 5.0, angle_deg + 90.0 + (i * 23) % 55, (i % 2) * 4.0),
        )
        rc = rock.static_mesh_component
        if loaded_rocks:
            rc.set_static_mesh(loaded_rocks[i % len(loaded_rocks)])
            scale = 11.0 + (i % 4) * 3.5
        else:
            rc.set_static_mesh(cube)
            scale = 8.0
        if rim_mats:
            rc.set_material(0, rim_mats[i % len(rim_mats)])
        rc.set_collision_profile_name("BlockAll")
        rock.set_actor_scale3d(unreal.Vector(scale, scale * 0.85, scale * 1.35))
        tag(rock, f"ArenaCanyonInner_{i:02d}", "BattleArena/Perimeter")
        placed_rocks += 1

        # Tier 2: Towering outer cliff wall every other slot for natural amphitheater silhouette
        if i % 2 == 0:
            r_outer = r_inner + 1450.0
            ox = math.cos(rad) * r_outer
            oy = math.sin(rad) * r_outer
            cliff = actors_sub.spawn_actor_from_class(
                unreal.StaticMeshActor,
                unreal.Vector(ox, oy, -80.0),
                unreal.Rotator(0.0, angle_deg + 45.0 + (i * 19) % 40, 0.0),
            )
            cc = cliff.static_mesh_component
            if loaded_rocks:
                cc.set_static_mesh(loaded_rocks[(i + 3) % len(loaded_rocks)])
            else:
                cc.set_static_mesh(cube)
            if rim_mats:
                cc.set_material(0, rim_mats[(i + 1) % len(rim_mats)])
            cc.set_collision_profile_name("BlockAll")
            cs = 18.0 + (i % 3) * 5.0
            cliff.set_actor_scale3d(unreal.Vector(cs * 1.1, cs * 0.9, cs * 2.1))
            tag(cliff, f"ArenaCanyonCliff_{i:02d}", "BattleArena/Perimeter")
            placed_rocks += 1

    # Fallen ancient logs & dead roots framing natural combat pockets around the edges
    placed_logs = 0
    if loaded_logs:
        log_specs = [
            (-3600.0, -2100.0, 28.0, 6.5),
            (3800.0, 1800.0, -140.0, 7.0),
            (-3400.0, 2700.0, 62.0, 5.8),
            (3200.0, -2900.0, -45.0, 6.2),
            (4600.0, -350.0, 95.0, 5.5),
            (-4700.0, 500.0, -82.0, 6.0),
        ]
        for idx, (lx, ly, yaw, sc) in enumerate(log_specs):
            log_actor = actors_sub.spawn_actor_from_class(
                unreal.StaticMeshActor,
                unreal.Vector(lx, ly, -30.0),
                unreal.Rotator(0.0, yaw, 0.0),
            )
            lc = log_actor.static_mesh_component
            lc.set_static_mesh(loaded_logs[idx % len(loaded_logs)])
            lc.set_collision_profile_name("BlockAll")
            log_actor.set_actor_scale3d(unreal.Vector(sc, sc, sc))
            tag(log_actor, f"ArenaFallenTimber_{idx:02d}", "BattleArena/Props")
            placed_logs += 1

    # Interactable physics boulders inside the combat ring (movable, throwable Kaiju props)
    interactable_boulders = 0
    if loaded_rocks:
        boulder_specs = [
            (-2100.0, -1400.0, 2.8, 0),
            (2300.0, -900.0, 3.2, 2),
            (-1800.0, 1900.0, 3.0, 4),
            (2400.0, 2100.0, 2.6, 5),
            (-3200.0, 200.0, 3.4, 3),
            (3100.0, -2400.0, 2.9, 1),
            (400.0, 2800.0, 3.1, 6),
            (-500.0, -2900.0, 2.7, 2),
        ]
        for idx, (bx, by, bscale, mesh_idx) in enumerate(boulder_specs):
            boulder = actors_sub.spawn_actor_from_class(
                unreal.StaticMeshActor,
                unreal.Vector(bx, by, 140.0),
                unreal.Rotator(0.0, (idx * 53) % 360, 0.0),
            )
            bc = boulder.static_mesh_component
            bc.set_static_mesh(loaded_rocks[mesh_idx % len(loaded_rocks)])
            if rim_mats:
                bc.set_material(0, rim_mats[idx % len(rim_mats)])
            bc.set_mobility(unreal.ComponentMobility.MOVABLE)
            bc.set_collision_profile_name("PhysicsActor")
            bc.set_simulate_physics(True)
            boulder.set_actor_scale3d(unreal.Vector(bscale, bscale * 0.92, bscale))
            boulder.tags = [TAG, "Interactable", "ThrowableBoulder"]
            boulder.set_actor_label(f"InteractableBoulder_{idx:02d}")
            boulder.set_folder_path("BattleArena/Interactables")
            interactable_boulders += 1

    # Trees ringing the canyon edges and outer ledges (Black Alder from FluidNinjaLive)
    tree_mesh = unreal.load_asset(TREE_MESH)
    placed_trees = 0
    if tree_mesh:
        for i in range(16):
            angle_deg = (360.0 / 16.0) * i + 11.0
            if any(abs((angle_deg - g + 180) % 360 - 180) < 12.0 for g in (90, 270)):
                continue
            rad = math.radians(angle_deg)
            contour = math.sin(rad * 3.0) * 650.0 + math.cos(rad * 5.0) * 320.0
            r_tree = ARENA_RADIUS_CM + contour - 750.0 if i % 3 == 0 else ARENA_RADIUS_CM + contour + 650.0
            tx = math.cos(rad) * r_tree
            ty = math.sin(rad) * r_tree
            tree = actors_sub.spawn_actor_from_class(
                unreal.StaticMeshActor,
                unreal.Vector(tx, ty, -25.0),
                unreal.Rotator(0.0, (i * 71) % 360, 0.0),
            )
            tc = tree.static_mesh_component
            tc.set_static_mesh(tree_mesh)
            tc.set_collision_profile_name("BlockAll")
            ts = 1.6 + (i % 4) * 0.35
            tree.set_actor_scale3d(unreal.Vector(ts, ts, ts))
            tree.tags = [TAG, "Interactable", "DestructibleTree"]
            tree.set_actor_label(f"ArenaTree_{i:02d}")
            tree.set_folder_path("BattleArena/Trees")
            placed_trees += 1

        # 3 small natural tree clusters tucked inside the arena flanks (clear center sightline)
        cluster_centers = [
            (-3200.0, -1900.0),
            (3300.0, 1500.0),
            (-2800.0, 2500.0),
        ]
        cluster_offsets = [
            (0.0, 0.0, 1.85),
            (360.0, -240.0, 1.35),
            (-290.0, 310.0, 1.55),
            (180.0, 420.0, 1.25),
        ]
        for c_idx, (cx, cy) in enumerate(cluster_centers):
            for t_idx, (ox, oy, ts) in enumerate(cluster_offsets):
                tree = actors_sub.spawn_actor_from_class(
                    unreal.StaticMeshActor,
                    unreal.Vector(cx + ox, cy + oy, -20.0),
                    unreal.Rotator(0.0, ((c_idx * 4 + t_idx) * 89) % 360, 0.0),
                )
                tc = tree.static_mesh_component
                tc.set_static_mesh(tree_mesh)
                tc.set_collision_profile_name("BlockAll")
                tree.set_actor_scale3d(unreal.Vector(ts, ts, ts))
                tree.tags = [TAG, "Interactable", "DestructibleTree"]
                tree.set_actor_label(f"ArenaTreeCluster_{c_idx:02d}_{t_idx:02d}")
                tree.set_folder_path("BattleArena/Trees/Clusters")
                placed_trees += 1

    # 4 large line-of-sight blocking destructible rock features inside the arena bowl
    los_rocks_placed = 0
    if loaded_rocks:
        los_specs = [
            (-1350.0, -750.0, 5.8, 5.2, 8.8, 0, 22.0),
            (1500.0, 650.0, 6.4, 5.0, 9.6, 2, -38.0),
            (-900.0, 2050.0, 5.4, 4.6, 7.6, 3, 64.0),
            (1150.0, -2100.0, 5.6, 4.8, 8.2, 1, -15.0),
        ]
        for idx, (rx, ry, sx, sy, sz, mesh_idx, yaw) in enumerate(los_specs):
            feature = actors_sub.spawn_actor_from_class(
                unreal.StaticMeshActor,
                unreal.Vector(rx, ry, -90.0),
                unreal.Rotator(0.0, yaw, 0.0),
            )
            frc = feature.static_mesh_component
            frc.set_static_mesh(loaded_rocks[mesh_idx % len(loaded_rocks)])
            if rim_mats:
                frc.set_material(0, rim_mats[idx % len(rim_mats)])
            frc.set_mobility(unreal.ComponentMobility.MOVABLE)
            frc.set_collision_profile_name("BlockAll")
            feature.set_actor_scale3d(unreal.Vector(sx, sy, sz))
            feature.tags = [TAG, "Interactable", "DestructibleRockFeature", "LineOfSightCover"]
            feature.set_actor_label(f"DestructibleRockFeature_{idx:02d}")
            feature.set_folder_path("BattleArena/Interactables/RockFeatures")
            los_rocks_placed += 1

    # Distant misty mountain peak silhouettes behind the North ravine gap
    distant_peaks_placed = 0
    if loaded_rocks:
        peak_specs = [
            (-5200.0, 21000.0, -400.0, 48.0, 38.0, 62.0, 0),
            (0.0, 25500.0, -500.0, 56.0, 44.0, 78.0, 2),
            (5800.0, 22000.0, -400.0, 46.0, 36.0, 58.0, 3),
            (-2400.0, 29000.0, -600.0, 64.0, 48.0, 86.0, 1),
            (3200.0, 28500.0, -600.0, 58.0, 42.0, 74.0, 5),
        ]
        for idx, (px, py, pz, sx, sy, sz, mesh_idx) in enumerate(peak_specs):
            peak = actors_sub.spawn_actor_from_class(
                unreal.StaticMeshActor,
                unreal.Vector(px, py, pz),
                unreal.Rotator(0.0, (idx * 61) % 360, 0.0),
            )
            pc = peak.static_mesh_component
            pc.set_static_mesh(loaded_rocks[mesh_idx % len(loaded_rocks)])
            if rim_mats:
                pc.set_material(0, rim_mats[idx % len(rim_mats)])
            pc.set_collision_profile_name("NoCollision")
            peak.set_actor_scale3d(unreal.Vector(sx, sy, sz))
            tag(peak, f"ArenaDistantPeak_{idx:02d}", "BattleArena/Vista")
            distant_peaks_placed += 1

    # Overgrown clearing grasses, tall grass, weeds & leaf piles around rim/flanks/creek banks
    foliage_meshes = [unreal.load_asset(p) for p in MEADOW_FOLIAGE_MESHES]
    foliage_meshes = [m for m in foliage_meshes if m]
    grass_clusters_placed = 0
    if foliage_meshes:
        # Ring of meadow clumps just inside the canyon walls
        for i in range(44):
            angle_deg = (360.0 / 44.0) * i + 4.0
            if any(abs((angle_deg - g + 180) % 360 - 180) < 8.0 for g in (90, 270)):
                continue
            rad = math.radians(angle_deg)
            contour = math.sin(rad * 3.0) * 650.0 + math.cos(rad * 5.0) * 320.0
            r_grass = ARENA_RADIUS_CM + contour - (950.0 + (i % 5) * 420.0)
            gx = math.cos(rad) * r_grass
            gy = math.sin(rad) * r_grass
            clump = actors_sub.spawn_actor_from_class(
                unreal.StaticMeshActor,
                unreal.Vector(gx, gy, -6.0),
                unreal.Rotator(0.0, (i * 47) % 360, 0.0),
            )
            gc = clump.static_mesh_component
            gc.set_static_mesh(foliage_meshes[i % len(foliage_meshes)])
            gc.set_collision_profile_name("NoCollision")
            gs = 2.4 + (i % 4) * 0.75
            clump.set_actor_scale3d(unreal.Vector(gs, gs, gs * 1.15))
            tag(clump, f"ArenaGrassClump_{i:02d}", "BattleArena/Foliage")
            grass_clusters_placed += 1

        # Creek-bank reeds/grass tufts following the winding creek edges
        bank_centers = [
            (-1150.0, 4600.0), (-600.0, 1900.0), (-250.0, -400.0),
            (550.0, -2800.0), (1350.0, -5400.0),
        ]
        for b_idx, (bx, by) in enumerate(bank_centers):
            for side in (-1.0, 1.0):
                clump = actors_sub.spawn_actor_from_class(
                    unreal.StaticMeshActor,
                    unreal.Vector(bx + side * 480.0, by + side * 140.0, -4.0),
                    unreal.Rotator(0.0, (b_idx * 73 + (15 if side > 0 else 195)) % 360, 0.0),
                )
                gc = clump.static_mesh_component
                gc.set_static_mesh(foliage_meshes[b_idx % 3])  # Tall_Grass_01..03
                gc.set_collision_profile_name("NoCollision")
                gs = 3.0 + (b_idx % 3) * 0.55
                clump.set_actor_scale3d(unreal.Vector(gs, gs, gs * 1.25))
                tag(clump, f"ArenaCreekGrass_{b_idx:02d}_{'R' if side > 0 else 'L'}", "BattleArena/Foliage")
                grass_clusters_placed += 1

    # Opposing PlayerStarts (South & North canyon ravines facing center)
    ps_south = actors_sub.spawn_actor_from_class(
        unreal.PlayerStart,
        unreal.Vector(0.0, -4500.0, 120.0),
        unreal.Rotator(0.0, 90.0, 0.0),
    )
    tag(ps_south, "PlayerStart_South", "BattleArena/Spawns")

    ps_north = actors_sub.spawn_actor_from_class(
        unreal.PlayerStart,
        unreal.Vector(0.0, 4500.0, 120.0),
        unreal.Rotator(0.0, -90.0, 0.0),
    )
    tag(ps_north, "PlayerStart_North", "BattleArena/Spawns")

    return {
        "rim_rocks_placed": placed_rocks,
        "fallen_logs_placed": placed_logs,
        "interactable_boulders": interactable_boulders,
        "los_rock_features": los_rocks_placed,
        "trees_placed": placed_trees,
        "distant_peaks_placed": distant_peaks_placed,
        "grass_clusters_placed": grass_clusters_placed,
        "player_starts": 2,
    }


def _add_component_to_actor(actor, comp_cls, name):
    """Attach a component to a spawned actor using UE 5.8 SubobjectDataSubsystem."""
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_instance(actor)
    if not handles:
        return None
    root_handle = handles[0]
    params = unreal.AddNewSubobjectParams(
        parent_handle=root_handle,
        new_class=comp_cls,
        blueprint_context=None,
    )
    new_handle, _fail_reason = sds.add_new_subobject(params)
    data = sds.k2_find_subobject_data_from_handle(new_handle)
    if not data:
        return None
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(data)
    if obj and name:
        try:
            obj.rename(name)
        except Exception:
            pass
    return obj


def spawn_editable_splines_and_pcg():
    """Create editable perimeter/path spline actors and a PCG graph asset + PCGVolume."""
    report = {
        "perimeter_spline": False,
        "ravine_spline": False,
        "pcg_graph": None,
        "pcg_volume": False,
        "pcgex_classes_found": 0,
    }

    pcgex_classes = sorted(a for a in dir(unreal) if "PCGEx" in a)
    report["pcgex_classes_found"] = len(pcgex_classes)

    # 1. Editable closed perimeter spline matching the organic canyon contour
    perim_actor = actors_sub.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator())
    if perim_actor:
        tag(perim_actor, "ArenaPerimeterSpline", "BattleArena/Splines")
        perim_sc = _add_component_to_actor(perim_actor, unreal.SplineComponent, "PerimeterSpline")
        if perim_sc:
            perim_sc.clear_spline_points(False)
            num_pts = 16
            for i in range(num_pts):
                rad = math.radians((360.0 / num_pts) * i)
                contour = math.sin(rad * 3.0) * 650.0 + math.cos(rad * 5.0) * 320.0
                r = ARENA_RADIUS_CM + contour
                pt = unreal.Vector(math.cos(rad) * r, math.sin(rad) * r, 0.0)
                perim_sc.add_spline_point(pt, unreal.SplineCoordinateSpace.WORLD, False)
            perim_sc.set_closed_loop(True, True)
            perim_sc.update_spline()
            report["perimeter_spline"] = True

    # 2. Editable North->South ravine sightline spline
    ravine_actor = actors_sub.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator())
    if ravine_actor:
        tag(ravine_actor, "ArenaRavinePathSpline", "BattleArena/Splines")
        ravine_sc = _add_component_to_actor(ravine_actor, unreal.SplineComponent, "RavinePathSpline")
        if ravine_sc:
            ravine_sc.clear_spline_points(False)
            for pt in (
                unreal.Vector(0.0, -7800.0, 20.0),
                unreal.Vector(-350.0, -3200.0, 0.0),
                unreal.Vector(0.0, 0.0, 0.0),
                unreal.Vector(320.0, 3200.0, 0.0),
                unreal.Vector(0.0, 7800.0, 20.0),
            ):
                ravine_sc.add_spline_point(pt, unreal.SplineCoordinateSpace.WORLD, False)
            ravine_sc.set_closed_loop(False, True)
            ravine_sc.update_spline()
            report["ravine_spline"] = True

    # 3. Create reusable PCG_BattleArena_Scatter graph asset (editable + PCGEx-ready)
    pcg_graph_cls = getattr(unreal, "PCGGraph", None)
    pcg_volume_cls = getattr(unreal, "PCGVolume", None)
    pcg_graph = None
    if pcg_graph_cls:
        graph_path = f"{PCG_FOLDER}/{PCG_GRAPH_NAME}"
        if unreal.EditorAssetLibrary.does_asset_exist(graph_path):
            pcg_graph = unreal.load_asset(graph_path)
        else:
            unreal.EditorAssetLibrary.make_directory(PCG_FOLDER)
            asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
            pcg_graph = asset_tools.create_asset(PCG_GRAPH_NAME, PCG_FOLDER, pcg_graph_cls, None)
        if pcg_graph:
            unreal.EditorAssetLibrary.save_loaded_asset(pcg_graph)
            report["pcg_graph"] = graph_path

    # 4. Spawn PCGVolume spanning the arena so user can tweak/regenerate in-editor
    if pcg_volume_cls:
        pcg_vol = actors_sub.spawn_actor_from_class(pcg_volume_cls, unreal.Vector(0, 0, 500.0), unreal.Rotator())
        if pcg_vol:
            tag(pcg_vol, "ArenaPCG_Volume", "BattleArena/PCG")
            pcg_vol.set_actor_scale3d(unreal.Vector(80.0, 80.0, 12.0))
            if pcg_graph:
                for comp in pcg_vol.get_components_by_class(unreal.PCGComponent):
                    try:
                        comp.set_graph(pcg_graph)
                    except Exception:
                        pass
            report["pcg_volume"] = True

    return report


def discover_voxel_stamp_classes():
    return sorted(
        attr for attr in dir(unreal)
        if "Voxel" in attr and ("Stamp" in attr or "HeightGraph" in attr or "VolumeGraph" in attr)
    )


def main():
    open_or_create_level()
    atmosphere = spawn_sky_and_weather()
    voxel = spawn_voxel_world()
    ninja = spawn_fluid_ninja_live()
    creek = spawn_creek()
    splines_pcg = spawn_editable_splines_and_pcg()
    geometry = spawn_arena_floor_and_rim()
    stamp_classes = discover_voxel_stamp_classes()

    saved = level_editor.save_current_level()
    if not saved:
        raise RuntimeError(f"Failed to save level {LEVEL_PATH}")

    report = {
        "level_path": LEVEL_PATH,
        "arena_diameter_m": (ARENA_RADIUS_CM * 2.0) / 100.0,
        "atmosphere": atmosphere,
        "voxel": voxel,
        "fluid_ninja_live": ninja,
        "creek": creek,
        "splines_and_pcg": splines_pcg,
        "geometry": geometry,
        "available_voxel_stamp_classes": stamp_classes[:25],
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    unreal.log_warning(
        f"BattleArena OK | voxel={voxel['voxel_world_spawned']} (mm={voxel['mega_material_assigned']}) | "
        f"ninja={ninja['spawned']} | creek_river={creek['water_body_river']} | "
        f"rim_rocks={geometry['rim_rocks_placed']} | trees={geometry['trees_placed']} | "
        f"boulders={geometry['interactable_boulders']} | los_rocks={geometry['los_rock_features']} | "
        f"grass={geometry['grass_clusters_placed']} | peaks={geometry['distant_peaks_placed']} | "
        f"pcg={splines_pcg['pcg_volume']}"
    )


main()
