"""Builds /Game/ColossusRising/City/Maps/ParkArena: a diggable city park with paths, hills and a pond, streets around it,
and two blocks of generated buildings on either side. Titans can climb the buildings and bring them down.

It needs an editor that ticks, because PCG works in the background, so it cannot run as a commandlet:
    UnrealEditor.exe "<ColossusRising.uproject>" -ExecCmds="py <this file>" -RenderOffscreen -unattended -nosplash -nosound
It closes the editor when done. Only actors tagged by an earlier run are replaced, and buildings only if their entry in
BLOCKS or STYLES changed. Lengths are in cm. X runs across the park, Y along it.
"""

import hashlib
import json
import math
import random
import sys
import time

import unreal

sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "dev-tools/Python")
import build_terrain_rvt as terrain_blend  # noqa: E402

LEVEL = "/Game/ColossusRising/City/Maps/ParkArena"
CITY = "/Game/ColossusRising/City"
BUILDINGS = CITY + "/Buildings"
SURFACES = "/Game/Environment/TextureLibrary/VoxelSurfaces/"
TREES = "/Game/MWBroadleafForest/Meshes/Trees/"
KIT = "/WWS_BuildingGenerator/Materials/"
TAG = "CR_ParkArena"

PARK = (8000, 13000)          # half size
WALK = 400                    # sidewalk
ROAD = 2000                   # curb to curb
BLOCK_X = (PARK[0] + WALK + ROAD, PARK[0] + WALK + ROAD + 5600)
BLOCK_Y = (ROAD / 2, PARK[1])
EDGE = (BLOCK_X[1] + ROAD, PARK[1] + WALK + ROAD)   # half size of the arena
BAY = 600
GROUND_CAPTURE = ((0, 0, 0), (28000, 28000, 4000))   # centre and size of the box in which meshes can blend with the ground

# Material, tint, share of panels with windows, then the window: width, bottom, top (shares of the panel) and pane width.
STYLES = {
    "limestone": ("M_BuildingConcrete", (0.68, 0.61, 0.49), 0.90, 0.52, 0.20, 0.86, 110),
    "red_brick": ("M_BuildingBrick", (0.20, 0.050, 0.028), 0.85, 0.46, 0.22, 0.82, 95),
    "brown_brick": ("M_BuildingBrick", (0.10, 0.045, 0.026), 0.88, 0.50, 0.20, 0.84, 95),
    "yellow_brick": ("M_BuildingBrick", (0.42, 0.29, 0.15), 0.85, 0.55, 0.24, 0.82, 110),
    "glass": ("M_BuildingConcrete", (0.09, 0.10, 0.11), 1.00, 0.95, 0.05, 0.96, 150),
    "white": ("M_BuildingConcrete", (0.95, 0.93, 0.88), 0.95, 0.94, 0.34, 0.86, 180),
    "grey": ("M_BuildingConcrete", (0.34, 0.34, 0.33), 0.75, 0.62, 0.25, 0.80, 160),
    "sandstone": ("M_BuildingConcrete", (0.72, 0.45, 0.27), 0.92, 0.42, 0.12, 0.90, 80),
}
BLOCK, L, U, T, CROSS, COURT = range(6)
# Bays along the street, bays deep, storeys, footprint, storeys of the podium, chance of setbacks, style.
# The first row faces the park, from the cross street outward. The second row stands behind it.
BLOCKS = {
    "NE": ([(4, 4, 14, BLOCK, 3, 0.0, "sandstone"), (3, 4, 6, BLOCK, 0, 0.0, "red_brick"), (5, 4, 9, U, 0, 0.0, "limestone"), (3, 4, 12, BLOCK, 0, 0.1, "glass")],
           [(5, 3, 11, BLOCK, 0, 0.1, "grey"), (4, 3, 8, L, 0, 0.0, "yellow_brick"), (5, 3, 15, BLOCK, 5, 0.0, "white")]),
    "SE": ([(3, 4, 5, BLOCK, 0, 0.0, "brown_brick"), (5, 4, 17, BLOCK, 4, 0.0, "glass"), (4, 4, 8, L, 0, 0.0, "white"), (3, 4, 7, T, 0, 0.0, "yellow_brick")],
           [(4, 3, 13, BLOCK, 0, 0.2, "limestone"), (5, 3, 7, U, 0, 0.0, "red_brick"), (5, 3, 10, BLOCK, 0, 0.0, "grey")]),
    "NW": ([(5, 4, 7, COURT, 0, 0.0, "limestone"), (3, 4, 11, T, 0, 0.0, "grey"), (4, 4, 5, L, 0, 0.0, "red_brick"), (3, 4, 15, BLOCK, 0, 0.15, "glass")],
           [(5, 3, 12, BLOCK, 4, 0.0, "sandstone"), (4, 3, 9, BLOCK, 0, 0.0, "brown_brick"), (5, 3, 8, L, 0, 0.0, "white")]),
    "SW": ([(4, 4, 18, CROSS, 0, 0.0, "sandstone"), (3, 4, 4, BLOCK, 0, 0.0, "brown_brick"), (3, 4, 9, BLOCK, 0, 0.0, "white"), (5, 4, 10, U, 0, 0.0, "red_brick")],
           [(5, 3, 9, T, 0, 0.0, "yellow_brick"), (5, 3, 14, BLOCK, 0, 0.1, "glass"), (4, 3, 6, BLOCK, 0, 0.0, "limestone")]),
}
DOLLARS_PER_SQUARE_METRE = 20000.0

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
edit = unreal.MaterialEditingLibrary
P = unreal.MaterialProperty
V = unreal.Vector
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([CITY], True)


def spawn(cls, label, folder, location=(0, 0, 0), rotation=(0, 0, 0), tags=()):
    actor = actors.spawn_actor_from_class(cls, V(*location), unreal.Rotator(roll=rotation[0], pitch=rotation[1], yaw=rotation[2]))
    actor.tags = [TAG, *tags]
    actor.set_actor_label(label)
    actor.set_folder_path("ParkArena/" + folder)
    return actor


def node(m, cls, x, y, **values):
    n = edit.create_material_expression(m, getattr(unreal, "MaterialExpression" + cls), x, y)
    for key, value in values.items():
        n.set_editor_property(key, value)
    return n


def material(name):
    path = f"{CITY}/Materials/{name}"
    m = unreal.load_asset(path) if assets.does_asset_exist(path) else None
    if m:
        edit.delete_all_material_expressions(m)
    else:
        m = tools.create_asset(name, CITY + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("used_with_instanced_static_meshes", True)
    return m


def finish(m):
    edit.recompile_material(m)
    assets.save_loaded_asset(m)
    return m


def code(m, x, y, text, output, **inputs):
    n = node(m, "Custom", x, y, code=text, output_type=output)
    pins = []
    for name in inputs:
        pin = unreal.CustomInput()
        pin.set_editor_property("input_name", name)
        pins.append(pin)
    n.set_editor_property("inputs", pins)
    for name, source in inputs.items():
        edit.connect_material_expressions(source, "", n, name)
    return n


def street_material():
    """Textured by world position, so that slabs of any size match."""
    m = material("M_Street")
    place = node(m, "WorldPosition", -1300, 0)

    def sample(texture, size, y, kind):
        flat = node(m, "ComponentMask", -1100, y, r=True, g=True, b=False, a=False)
        edit.connect_material_expressions(place, "", flat, "")
        uv = node(m, "Divide", -950, y, const_b=size)
        edit.connect_material_expressions(flat, "", uv, "A")
        s = node(m, "TextureSample", -800, y, texture=unreal.load_asset(KIT + "Textures/" + texture), sampler_type=kind)
        edit.connect_material_expressions(uv, "", s, "UVs")
        return s

    fine = sample("T_PolishedConcrete01_BC", 420.0, -300, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    wide = sample("T_PolishedConcrete01_BC", 2900.0, 0, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    both = node(m, "Multiply", -500, -200)
    edit.connect_material_expressions(fine, "R", both, "A")
    edit.connect_material_expressions(wide, "R", both, "B")
    shade = node(m, "Power", -350, -200, const_exponent=0.7)
    edit.connect_material_expressions(both, "", shade, "Base")
    tint = node(m, "VectorParameter", -350, -400, parameter_name="Tint", default_value=unreal.LinearColor(0.085, 0.085, 0.09, 1.0))
    out = node(m, "Multiply", -150, -300)
    edit.connect_material_expressions(tint, "", out, "A")
    edit.connect_material_expressions(shade, "", out, "B")
    edit.connect_material_property(out, "", P.MP_BASE_COLOR)
    edit.connect_material_property(node(m, "ScalarParameter", -300, 50, parameter_name="Roughness", default_value=0.85), "", P.MP_ROUGHNESS)
    edit.connect_material_property(sample("T_FineConcrete01_N", 300.0, 300, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), "RGB", P.MP_NORMAL)
    return finish(m)


def water_material():
    m = material("M_ParkWater")
    m.set_editor_property("tangent_space_normal", False)
    edit.connect_material_property(node(m, "Constant3Vector", -300, -200, constant=unreal.LinearColor(0.012, 0.028, 0.020, 1.0)), "", P.MP_BASE_COLOR)
    edit.connect_material_property(node(m, "Constant", -300, 0, r=0.06), "", P.MP_ROUGHNESS)
    waves = code(m, -400, 200, """
float2 Slope = 0;
float2 Way = float2(1.0, 0.0);
float Long = 420.0;
for (int i = 0; i < 6; ++i)
{
    Slope += Way * cos(dot(Place.xy, Way) * 6.2832 / Long + Now * (1.1 + 0.35 * i)) * 0.012;
    Way = float2(Way.x * -0.62 - Way.y * 0.785, Way.x * 0.785 - Way.y * 0.62);
    Long *= 0.66;
}
return normalize(float3(-Slope, 1.0));""", unreal.CustomMaterialOutputType.CMOT_FLOAT3, Place=node(m, "WorldPosition", -700, 200), Now=node(m, "Time", -700, 350))
    edit.connect_material_property(waves, "", P.MP_NORMAL)
    return finish(m)


def backdrop_material():
    """Far buildings that nobody can reach: a grid of windows by world position."""
    m = material("M_CityBackdrop")
    out = code(m, -500, 0, """
float Side = abs(Normal.x) > abs(Normal.y) ? Place.y : Place.x;
float2 At = float2(Side / 320.0, Place.z / 380.0);
float2 In = frac(At);
float2 Blur = max(fwidth(At), 0.02);
float2 Open = smoothstep(0.16 - Blur, 0.16 + Blur, In) * smoothstep(0.16 - Blur, 0.16 + Blur, 1.0 - In);
float Window = abs(Normal.z) > 0.5 ? 0.0 : Open.x * Open.y;
float3 Wall = lerp(float3(0.30, 0.27, 0.23), lerp(float3(0.20, 0.09, 0.06), float3(0.33, 0.34, 0.35), step(0.6, Pick)), step(0.3, Pick)) * (0.45 + 0.5 * frac(Pick * 7.0));
return float4(lerp(Wall, float3(0.03, 0.04, 0.05), Window), Window);""", unreal.CustomMaterialOutputType.CMOT_FLOAT4,
               Place=node(m, "WorldPosition", -800, 0), Normal=node(m, "VertexNormalWS", -800, 150), Pick=node(m, "PerInstanceRandom", -800, 300))
    color = node(m, "ComponentMask", -250, -100, r=True, g=True, b=True, a=False)
    edit.connect_material_expressions(out, "", color, "")
    window = node(m, "ComponentMask", -250, 100, r=False, g=False, b=False, a=True)
    edit.connect_material_expressions(out, "", window, "")
    rough = node(m, "LinearInterpolate", -100, 100, const_a=0.85, const_b=0.2)
    edit.connect_material_expressions(window, "", rough, "Alpha")
    edit.connect_material_property(color, "", P.MP_BASE_COLOR)
    edit.connect_material_property(rough, "", P.MP_ROUGHNESS)
    return finish(m)


def instance(name, parent, tint, rough=None):
    path = f"{CITY}/Materials/{name}"
    i = unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name, CITY + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(i, parent)
    edit.set_material_instance_vector_parameter_value(i, "Tint", unreal.LinearColor(*tint, 1.0))
    if rough is not None:
        edit.set_material_instance_scalar_parameter_value(i, "Roughness", rough)
    edit.update_material_instance(i)
    assets.save_loaded_asset(i)
    return i


def park_ground():
    """Lawn and mega material of the arena's own, so that the shared surfaces stay as they are."""
    lawn = CITY + "/Materials/MI_ParkLawn"
    grass = unreal.load_asset(lawn) if assets.does_asset_exist(lawn) else tools.create_asset("MI_ParkLawn", CITY + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(grass, unreal.load_asset(SURFACES + "Materials/MI_Voxel_MeadowTurf"))
    # The meadow's albedo is dry straw. This turns it into a watered lawn.
    edit.set_material_instance_vector_parameter_value(grass, "AlbedoTint", unreal.LinearColor(0.27, 0.40, 0.17, 1.0))
    edit.set_material_instance_scalar_parameter_value(grass, "MacroVariationStrength", 0.45)
    edit.update_material_instance(grass)
    assets.save_loaded_asset(grass)
    kind = CITY + "/Materials/VST_ParkLawn"
    surface = unreal.load_asset(kind) if assets.does_asset_exist(kind) else assets.duplicate_asset(SURFACES + "SurfaceTypes/VST_Env_MeadowTurf", kind)
    surface.set_editor_property("material", grass)
    assets.save_loaded_asset(surface)
    mega = CITY + "/Materials/VMM_ParkArena"
    blend = unreal.load_asset(mega) if assets.does_asset_exist(mega) else assets.duplicate_asset(SURFACES + "VMM_ColossusEnv", mega)
    blend.set_editor_property("surface_types", [surface] + [unreal.load_asset(SURFACES + "SurfaceTypes/" + n) for n in ("VST_Env_WastelandSand", "VST_Env_WastelandMud")])
    # Voxel draws this version of the ground into the textures that the tree trunks blend with.
    blend.set_editor_property("NonNaniteMaterialType", unreal.VoxelMegaMaterialGenerationType.GENERATED)
    assets.save_loaded_asset(blend)
    return surface, blend


def slab(label, x0, x1, y0, y1, top, look, folder="Streets"):
    actor = spawn(unreal.StaticMeshActor, label, folder, ((x0 + x1) / 2, (y0 + y1) / 2, top - 50))
    component = actor.static_mesh_component
    component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
    component.set_material(0, look)
    actor.set_actor_scale3d(V((x1 - x0) / 100, (y1 - y0) / 100, 1))
    return actor


def scatter(label, folder, mesh, places, look=None, tags=(), shadow=True):
    """One actor that draws many copies of a mesh, without collision."""
    actor = spawn(unreal.Actor, label, folder, tags=tags)
    root = subobjects.k2_gather_subobject_data_for_instance(actor)[0]
    handle, why = subobjects.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent))
    part = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobjects.k2_find_subobject_data_from_handle(handle))
    if not part:
        raise RuntimeError("No instances for %s: %s" % (label, why))
    part.set_editor_property("static_mesh", unreal.load_asset(mesh))
    part.set_collision_profile_name("NoCollision")
    part.set_editor_property("cast_shadow", shadow)
    if look:
        part.set_material(0, look)
    part.add_instances([unreal.Transform(V(*at), unreal.Rotator(roll=0, pitch=0, yaw=yaw), V(*size)) for at, yaw, size in places], False, True)
    return actor


def ball(label, location, radius, scale, surface, hole, tags=()):
    actor = spawn(unreal.VoxelStampActor, label, "Park", location, tags=tags)
    unreal.ColossusTestCity.set_ball_stamp(actor, radius, surface, 150.0, 1, hole)
    actor.set_actor_scale3d(V(*scale))


def path(index, a, b, width=520):
    length = math.dist(a, b)
    actor = spawn(unreal.VoxelStampActor, "Path%02d" % index, "Park/Paths", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -44), (0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), ("ParkPath",))
    unreal.ColossusTestCity.set_box_stamp(actor, V(length + width * 0.4, width, 100), unreal.load_asset(SURFACES + "SurfaceTypes/VST_Env_WastelandSand"))


def segment_distance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


POND = (-5000, 9700)
HILLS = [(4900, 9900), (5000, -9900), (-5000, -9800)]
SPAWNS = [(0, -10800, 90), (0, 10800, -90)]


def build_park():
    grass, blend = park_ground()
    voxels = spawn(unreal.VoxelWorld, "ParkVoxelWorld", "Park")
    voxels.set_editor_property("mega_material", blend)
    # 20 m deep, twice the depth of bedrock. Its rounded rim lies hidden under the sidewalk.
    soil = spawn(unreal.VoxelStampActor, "ParkSoil", "Park", (0, 0, -1000))
    unreal.ColossusTestCity.set_box_stamp(soil, V(2 * PARK[0] + 600, 2 * PARK[1] + 600, 2000), grass)
    for i, (x, y) in enumerate(HILLS):
        ball("Hill%d" % i, (x, y, -250), 2400, (1.0, 1.05, 0.26 + 0.05 * i), grass, False, ("ParkHill",))
    ball("PondBed", (*POND, 0), 2200, (1.0, 0.72, 0.13), unreal.load_asset(SURFACES + "SurfaceTypes/VST_Env_WastelandMud"), True, ("ParkPond",))
    water = spawn(unreal.StaticMeshActor, "PondWater", "Park", (*POND, -55), tags=("ParkPond",))
    water.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cylinder"))
    water.static_mesh_component.set_material(0, water_material())
    water.static_mesh_component.set_collision_profile_name("NoCollision")
    water.set_actor_scale3d(V(42, 30.5, 0.01))

    loop = [(4700 * math.cos(math.tau * i / 28), 7300 * math.sin(math.tau * i / 28)) for i in range(28)]
    lines = [(loop[i], loop[(i + 1) % 28]) for i in range(28)]
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        lines.append(((4700 * sx, 7300 * sy), ((PARK[0] - 100) * sx, (PARK[1] - 100) * sy)))
    for i, (a, b) in enumerate(lines):
        path(i, a, b)

    craters = spawn(unreal.VoxelSculptVolume, "ParkCraters", "Park")
    terrain = spawn(unreal.ColossusSectorTerrain, "ParkTerrain", "Park")
    terrain.set_editor_property("sculpt_volume", craters)
    # Craters must not open the edge of the park: behind it there is only the underside of the street.
    for label, side in (("West", (-1, 0)), ("East", (1, 0)), ("South", (0, -1)), ("North", (0, 1))):
        guard = spawn(unreal.ColossusProtectedArea, "ParkEdge" + label, "Park/Guards", (side[0] * (PARK[0] + 500), side[1] * (PARK[1] + 500), 0))
        guard.box.set_box_extent(V(500 if side[0] else PARK[0] + 1000, 500 if side[1] else PARK[1] + 1000, 3000))
    for i, (x, y, yaw) in enumerate(SPAWNS):
        spawn(unreal.PlayerStart, "PlayerStart%d" % i, "Game", (x, y, 430), (0, 0, yaw))
        guard = spawn(unreal.ColossusProtectedArea, "SpawnGuard%d" % i, "Park/Guards", (x, y, 0), tags=("ParkClear",))
        guard.box.set_box_extent(V(700, 700, 3000))

    dice = random.Random(12)
    large = [TREES + "Beech/SM_BF_TreeBeechLarge_" + c for c in "ABCD"] + [TREES + "Oak/SM_BF_TreeOakLarge_" + c for c in "ABCD"]
    small = [TREES + "Beech/SM_BF_TreeBeechMedium_" + c for c in "ABC"] + [TREES + "Oak/SM_BF_TreeOakMedium_" + c for c in "ABC"]
    kept, places = [], {}

    def plant(x, y, big):
        size = dice.uniform(0.55, 0.85) if big else dice.uniform(1.0, 1.5)
        mesh = dice.choice(large if big else small)
        z = -15.0
        for i, (hx, hy) in enumerate(HILLS):
            inside = 1.0 - ((x - hx) / 2400) ** 2 - ((y - hy) / 2520) ** 2
            if inside > 0.0:
                z = max(z, -265.0 + 2400 * (0.26 + 0.05 * i) * math.sqrt(inside))
        places.setdefault(mesh, []).append(((x, y, z), dice.uniform(0, 360), (size, size, size)))
        kept.append((x, y))

    # An avenue of trees along the streets, then groves in the corners. The lawn inside the loop stays open for the fight.
    for side in (-1, 1):
        for i in range(17):
            y = -PARK[1] + 900 + i * (2 * PARK[1] - 1800) / 16
            if abs(y) > 900:
                plant(side * (PARK[0] - 650) + dice.uniform(-120, 120), y + dice.uniform(-200, 200), True)
        for i in range(10):
            x = -PARK[0] + 1700 + i * (2 * PARK[0] - 3400) / 9
            if abs(x) > 900:
                plant(x + dice.uniform(-200, 200), side * (PARK[1] - 650) + dice.uniform(-120, 120), True)
    for _ in range(4000):
        p = (dice.uniform(-PARK[0] + 900, PARK[0] - 900), dice.uniform(-PARK[1] + 900, PARK[1] - 900))
        big = dice.random() < 0.4
        if (p[0] / 5300) ** 2 + (p[1] / 7900) ** 2 < 1.0 or len(kept) > 190 or any(segment_distance(p, a, b) < 550 for a, b in lines):
            continue
        if ((p[0] - POND[0]) / 2500) ** 2 + ((p[1] - POND[1]) / 1900) ** 2 < 1.0 or any(math.dist(p, s[:2]) < 1500 for s in SPAWNS):
            continue
        if all(math.dist(p, q) > (900 if big else 480) for q in kept):
            plant(*p, big)
    trees = []
    for i, (mesh, where) in enumerate(sorted(places.items())):
        trees.append(scatter("Trees_" + mesh.rsplit("_", 1)[0].split("Tree")[-1] + "_" + mesh[-1], "Park/Trees", mesh, where, tags=("ParkTree",)))
    terrain_blend.setup_level(*GROUND_CAPTURE, folder="ParkArena/Park")
    terrain_blend.blend_actors(trees)
    bounds = spawn(unreal.TriggerBox, "ParkBounds", "Park", (0, 0, 0), tags=("ParkBounds",))
    bounds.set_actor_enable_collision(False)
    bounds.get_component_by_class(unreal.BoxComponent).set_box_extent(V(PARK[0], PARK[1], 1500))


def build_streets():
    street = street_material()
    asphalt = instance("MI_Asphalt", street, (0.075, 0.075, 0.08), 0.8)
    paving = instance("MI_Paving", street, (0.36, 0.35, 0.33), 0.85)
    paint = instance("MI_RoadPaint", street, (1.1, 1.08, 1.0), 0.6)
    far = 60000
    slab("RoadEast", PARK[0], far, -far, far, 0, asphalt)
    slab("RoadWest", -far, -PARK[0], -far, far, 0, asphalt)
    slab("RoadNorth", -PARK[0], PARK[0], PARK[1], far, 0, asphalt)
    slab("RoadSouth", -PARK[0], PARK[0], -far, -PARK[1], 0, asphalt)
    for s, name in ((1, "East"), (-1, "West")):
        x = sorted((s * PARK[0], s * (PARK[0] + WALK)))
        slab("ParkWalk" + name, *x, -PARK[1] - WALK, PARK[1] + WALK, 15, paving)
        for t, end in ((1, "North"), (-1, "South")):
            slab("Lot" + end + name, *sorted((s * BLOCK_X[0], s * BLOCK_X[1])), *sorted((t * BLOCK_Y[0], t * BLOCK_Y[1])), 15, paving)
    for t, name in ((1, "North"), (-1, "South")):
        slab("ParkWalk" + name, -PARK[0], PARK[0], *sorted((t * PARK[1], t * (PARK[1] + WALK))), 15, paving)

    cube = "/Engine/BasicShapes/Cube"
    marks = []
    middle = PARK[0] + WALK + ROAD / 2
    for s in (-1, 1):
        for y in range(-13000, 13001, 900):
            if abs(y) > 1700:
                marks.append(((s * middle, y, 1), 0, (0.15, 3.5, 0.02)))
        for x in range(int(BLOCK_X[0]) + 700, int(BLOCK_X[1]) - 300, 900):
            marks.append(((s * x, 0, 1), 0, (3.5, 0.15, 0.02)))
        for x in range(-7600, 7601, 900):
            marks.append(((x, s * (PARK[1] + WALK + ROAD / 2), 1), 0, (3.5, 0.15, 0.02)))
        for t in (-1, 1):
            for i in range(14):   # crossings to the park gate and over the cross street
                marks.append(((s * (PARK[0] + WALK + 120 + i * 135), t * 0 + 750 * t, 1), 0, (0.6, 3.0, 0.02)))
                marks.append(((s * (BLOCK_X[0] + 250), -910 + i * 140, 1), 0, (3.0, 0.6, 0.02)))
    scatter("RoadMarks", "Streets", cube, marks, paint, shadow=False)

    metal = unreal.load_asset(KIT + "M_BuildingMetal")
    posts, arms = [], []
    for s in (-1, 1):
        for y in range(-12500, 12501, 2500):
            for x, reach in ((PARK[0] + WALK - 70, 1), (BLOCK_X[0] + 70, -1)):
                if abs(y) > 100:
                    posts.append(((s * x, y, 415), 0, (0.16, 0.16, 8.0)))
                    arms.append(((s * (x + reach * 110), y, 815), 0, (2.4, 0.22, 0.12)))
    scatter("LampPosts", "Streets", "/Engine/BasicShapes/Cylinder", posts, metal)
    scatter("LampArms", "Streets", cube, arms, metal)

    # The end of the arena. Not climbable, because it is not of the static kind.
    for label, x, y, sx, sy in (("West", -EDGE[0] - 100, 0, 2, 400), ("East", EDGE[0] + 100, 0, 2, 400), ("South", 0, -EDGE[1] - 100, 400, 2), ("North", 0, EDGE[1] + 100, 400, 2)):
        wall = spawn(unreal.StaticMeshActor, "ArenaEdge" + label, "Game", (x, y, 10000))
        wall.static_mesh_component.set_static_mesh(unreal.load_asset(cube))
        wall.static_mesh_component.set_collision_profile_name("InvisibleWallDynamic")
        wall.static_mesh_component.set_editor_property("cast_shadow", False)
        wall.set_actor_hidden_in_game(True)
        wall.set_is_temporarily_hidden_in_editor(True)
        wall.set_actor_scale3d(V(sx, sy, 200))

    dice = random.Random(5)
    skyline = []
    for gx in range(-7, 8):
        for gy in range(-7, 8):
            x, y = gx * 6600.0, gy * 6200.0
            if abs(x) < EDGE[0] + 3000 and abs(y) < EDGE[1] + 3000:
                continue
            for ox, oy in ((-1400, -1300), (1400, -1300), (-1400, 1300), (1400, 1300)):
                w, d = dice.uniform(18, 26), dice.uniform(17, 24)
                h = dice.uniform(14, 45) if dice.random() < 0.7 else dice.uniform(50, 110)
                skyline.append(((x + ox, y + oy, h * 50), 0, (w, d, h)))
    scatter("Skyline", "Backdrop", cube, skyline, backdrop_material())


def build_sky():
    sun = spawn(unreal.DirectionalLight, "Sun", "Sky", (0, 0, 5000), (0, -36, -152))
    sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    sun.light_component.set_intensity(8.0)
    spawn(unreal.SkyAtmosphere, "Atmosphere", "Sky")
    spawn(unreal.VolumetricCloud, "Clouds", "Sky")
    sky = spawn(unreal.SkyLight, "SkyLight", "Sky")
    sky.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture", True)
    fog = spawn(unreal.ExponentialHeightFog, "Haze", "Sky")
    fog.component.set_editor_property("fog_density", 0.005)
    fog.component.set_editor_property("fog_height_falloff", 0.08)
    look = spawn(unreal.PostProcessVolume, "Look", "Sky")
    look.set_editor_property("unbound", True)
    settings = look.get_editor_property("settings")
    for key, value in (("auto_exposure_bias", -0.6), ("bloom_intensity", 0.35), ("color_saturation", unreal.Vector4(1.12, 1.12, 1.12, 1.0)), ("color_contrast", unreal.Vector4(1.1, 1.1, 1.1, 1.0))):
        settings.set_editor_property("override_" + key, True)
        settings.set_editor_property(key, value)
    look.set_editor_property("settings", settings)


def plan_buildings():
    """Every building with its place, its rotation and a mark that changes with its recipe."""
    plans = []
    for block, rows in BLOCKS.items():
        s, t = (1 if block[1] == "E" else -1), (1 if block[0] == "N" else -1)
        inner = BLOCK_X[0] + WALK
        for row, line in enumerate(rows):
            free = (BLOCK_Y[1] - BLOCK_Y[0] - 2 * WALK) - sum(b[0] * BAY for b in line)
            gap = free / max(1, len(line) - 1)
            along = BLOCK_Y[0] + WALK
            # The back row stands with its back line on the far sidewalk.
            for column, spec in enumerate(line):
                depth = spec[1] * BAY
                x = inner + depth / 2 if row == 0 else BLOCK_X[1] - 100 - depth / 2
                y = along + spec[0] * BAY / 2
                along += spec[0] * BAY + gap
                seed = 100 + len(plans)
                mark = hashlib.md5(json.dumps([spec, STYLES[spec[6]][2:], BAY, seed, "v2"]).encode()).hexdigest()[:10]
                # The front of a building faces -Y before it is turned. The back row looks at the back street.
                facing = -90 if (s > 0) == (row == 0) else 90
                plans.append({"name": "%s_%s%d" % (block, "FB"[row], column), "spec": spec, "at": (s * x, t * y, 15), "yaw": facing, "seed": seed, "mark": "Recipe_" + mark})
    return plans


def start_building(plan):
    bays, deep, storeys, footprint, podium, setback, style = plan["spec"]
    base, tint, windows, width, bottom, top, pane = STYLES[style]
    g = spawn(unreal.WWSBuildingGenerator, plan["name"], "Buildings", plan["at"], (0, 0, plan["yaw"]))
    for key, value in (("Seed", plan["seed"]), ("BaysX", bays), ("BaysY", deep), ("Storeys", storeys), ("BayCm", BAY), ("BayVariation", 0.0), ("SetbackChance", setback),
                       ("Footprint", footprint), ("PodiumStoreys", podium), ("WindowShare", windows)):
        if not g.set_shape(key, value):
            raise RuntimeError("The building graph has no parameter " + key)
    shell = g.get_editor_property("shell")
    for key, value in (("wall", plan["look"]), ("window_width", width), ("window_bottom", bottom), ("window_top", top), ("pane_cm", pane), ("seed", plan["seed"]),
                       ("wall_chunk_square_metres", 6.0), ("whole_windows", True)):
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
    plans = plan_buildings()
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
    looks = {name: instance("MI_Facade_" + name, unreal.load_asset(KIT + s[0]), s[1]) for name, s in STYLES.items()}
    build_streets()
    build_park()
    build_sky()
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", unreal.ColossusTitanTestGameMode)
    todo = [p for p in plans if "done" not in p]
    for p in todo:
        p["look"] = looks[p["spec"][6]]
    unreal.log("PARK ARENA %d buildings to build, %d kept" % (len(todo), len(plans) - len(todo)))
    state = {"started": time.time(), "busy": None}

    def finish_all():
        used = set()
        for p in plans:
            used.add(p["done"].get_component_by_class(unreal.GeometryCollectionComponent).get_editor_property("rest_collection").get_path_name().split(".")[0])
        assets.save_directory(BUILDINGS, True, True)
        if not levels.save_current_level():
            raise RuntimeError("Could not save " + LEVEL)
        for old in assets.list_assets(BUILDINGS):
            if old.split(".")[0] not in used:
                assets.delete_asset(old)
        unreal.log("PARK ARENA saved after %.0f s" % (time.time() - state["started"]))

    def tick(_):
        try:
            if state["busy"]:
                plan, g, since = state["busy"]
                result = g.get_editor_property("result")
                building = g.get_editor_property("building")
                if building:
                    bays, deep, storeys = plan["spec"][:3]
                    building.set_editor_property("value", bays * deep * storeys * (BAY / 100.0) ** 2 * DOLLARS_PER_SQUARE_METRE)
                    building.tags = [TAG, plan["mark"], "ParkBuilding"]
                    building.set_actor_label("Building_" + plan["name"])
                    building.set_folder_path("ParkArena/Buildings")
                    plan["done"] = building
                    unreal.log("PARK ARENA %s: %s" % (plan["name"], result))
                    actors.destroy_actor(g)
                    state["busy"] = None
                elif result != "Generating" or time.time() - since > 120:
                    raise RuntimeError("%s: %s" % (plan["name"], result))
            elif todo:
                plan = todo.pop(0)
                state["busy"] = (plan, start_building(plan), time.time())
            elif "saved" not in state:
                state["saved"] = math.inf   # saving calls this function again
                finish_all()
                state["saved"] = time.time()
            elif time.time() - state["saved"] > 25:
                # Until then Voxel puts together the ground material in the background. A game cannot do that itself: it crashes without it.
                unreal.unregister_slate_post_tick_callback(state["handle"])
                unreal.log("PARK ARENA done")
                unreal.SystemLibrary.quit_editor()
        except Exception as error:
            unreal.log_error("PARK ARENA failed: %r" % error)
            unreal.unregister_slate_post_tick_callback(state["handle"])
            unreal.SystemLibrary.quit_editor()

    state["handle"] = unreal.register_slate_post_tick_callback(tick)


try:
    main()
except Exception as error:
    unreal.log_error("PARK ARENA failed: %r" % error)
    unreal.SystemLibrary.quit_editor()
    raise
