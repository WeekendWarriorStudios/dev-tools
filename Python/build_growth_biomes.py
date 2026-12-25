"""Build the PCGEx growth graphs in /Game/Environment/PCG/Growth:

  PCG_Growth_BroadleafForest  (MW Broadleaf Forest)      PCG_Growth_SandstoneDesert  (Sandstone Desert)

Drop a PCG volume over voxel terrain, assign a graph and press Generate. Every layer samples the voxel terrain, which gives
each point the weight of the ground material under it, and then grows from the layer before it:

  Forest: old trees stand in groves, and oak and beech hold their own patches. Younger trees fill in around them, saplings
  crowd the light gaps, dead wood and litter lie under the crowns, herbs prefer shade and grass prefers open ground.
  Desert: outcrops shed boulders, boulders shed slabs. Shrubs stand far apart, and seedlings, annuals and grass cluster in
  the shelter of shrubs and rocks. The dry wash carries its own gravel and tufts.

Clumps come from noise with a chosen coverage (the share of ground a layer may use) and a soft edge. Spacing comes from
self-pruning. Actors tagged with one of AVOID_TAGS keep all growth out of their collision shapes.

Rerunning rebuilds both graphs in place; edit the layer tables here rather than the graphs if you want to keep changes.
"""

import math
import random
import sys
from pathlib import Path

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_terrain_rvt as terrain_rvt  # noqa: E402

FOLDER = "/Game/Environment/PCG/Growth"
COLLECTIONS = f"{FOLDER}/Collections"
STACK = "/Voxel/Default/DefaultStack"
HEIGHT_LAYER = "/Voxel/Default/DefaultHeightLayer"
AVOID_TAGS = ("GrowthExclude", "ParkPath", "ParkPond", "ParkClear")
FOREST_GROUND = ("ForestLeafLitter", "ForestMoss", "ForestDirt", "ForestStones")
DESERT_GROUND = ("SandstoneGround", "SandstoneGravel", "Sandstone")

BF = "/Game/MWBroadleafForest/Meshes"
MS = "/Game/Megascans_2K"

assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
registry = unreal.AssetRegistryHelpers.get_asset_registry()


# ---------------------------------------------------------------- mesh collections

def meshes(folder, *patterns):
    """Meshes under a folder whose name contains one of the patterns, in name order."""
    query = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "StaticMesh")], package_paths=[folder], recursive_paths=True)
    found = sorted(str(a.package_name) for a in registry.get_assets(query))
    hits = [p for p in found if any(pattern in p for pattern in patterns)]
    if not hits:
        raise RuntimeError(f"no meshes matching {patterns} in {folder}")
    return hits


def ground_blend(entry, name):
    """Have PCGEx spawn this mesh with the materials that blend into the terrain (build_terrain_rvt.py)."""
    slots = []
    for index, material in terrain_rvt.blend_overrides(entry.get_editor_property("static_mesh"), name).items():
        slot = unreal.PCGExMaterialOverrideEntry()
        slot.set_editor_property("slot_index", index)
        slot.set_editor_property("material", material)
        slots.append(slot)
    if slots:
        variant = unreal.PCGExMaterialOverrideCollection()
        variant.set_editor_property("overrides", slots)
        entry.set_editor_property("material_variants", unreal.PCGExMaterialVariantsMode.MULTI)
        entry.set_editor_property("material_override_variants_list", [variant])


def collection(name, *groups):
    """A weighted PCGEx mesh collection. Each group is (weight of the whole group, mesh paths)."""
    path = f"{COLLECTIONS}/{name}"
    asset = unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name, COLLECTIONS, unreal.PCGExMeshCollection, None)
    entries = []
    for weight, paths in groups:
        for mesh in paths:
            entry = unreal.PCGExMeshCollectionEntry()
            entry.set_editor_property("static_mesh", unreal.load_asset(mesh))
            entry.set_editor_property("weight", max(1, round(100 * weight / len(paths))))
            if name in terrain_rvt.PROFILES:
                ground_blend(entry, name)
            entries.append(entry)
    asset.set_editor_property("entries", entries)
    asset.call_method("EDITOR_RebuildStagingData")
    assets.save_loaded_asset(asset)
    return asset


# ---------------------------------------------------------------- graph helpers

def threshold(coverage, soft):
    """Noise value that `coverage` of the ground exceeds, for fractal noise blended with `soft` parts of white noise."""
    rng = random.Random(1)
    values = sorted((rng.gauss(0.5, NOISE_DEVIATION) + soft * rng.random()) / (1 + soft) for _ in range(40000))
    return values[min(39999, int((1 - coverage) * 40000))]


NOISE_DEVIATION = 0.089  # standard deviation of PCGEx FBM noise with 3 octaves, measured from its Perlin table


class Graph:
    """Lays nodes out in columns, one row of the graph per layer."""

    def __init__(self, name):
        path = f"{FOLDER}/{name}"
        self.asset = unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name, FOLDER, unreal.PCGGraph, unreal.PCGGraphFactory())
        for old in list(self.asset.get_editor_property("nodes")):
            self.asset.remove_node(old)
        self.row = 0
        self.avoid = None

    def node(self, cls, title, x, y=0, **properties):
        node, settings = self.asset.add_node_of_type(cls)
        settings.set_editor_properties(properties)
        node.set_editor_property("node_title", title)
        node.set_node_position(int(x), int(self.row * 900 + y))
        return node

    def link(self, source, source_pin, target, target_pin):
        self.asset.add_edge(source, source_pin, target, target_pin)

    def filter_node(self, cls, struct, title, y, **config):
        settings_config = struct()
        for name, value in config.items():
            settings_config.set_editor_property(name, value)
        return self.node(cls, title, 500, y, config=settings_config)

    def save(self):
        self.asset.modify()
        assets.save_loaded_asset(self.asset)


def selector(name):
    """Reads an attribute, or a point property when the name starts with $."""
    value = unreal.PCGAttributePropertyInputSelector()
    value.import_text(f"PCGBegin({name})PCGEnd")
    if name not in value.export_text():
        raise RuntimeError(f"selector did not take {name}: {value.export_text()}")
    return value


def number(value):
    shorthand = unreal.PCGExInputShorthandSelectorDouble()
    shorthand.set_editor_property("input", unreal.PCGExInputValueType.CONSTANT)
    shorthand.set_editor_property("constant", float(value))
    return shorthand


C = unreal.PCGExComparison


def add_avoidance(graph):
    """Collision shapes of every actor carrying one of the avoid tags."""
    merge = graph.node(unreal.PCGUnionSettings, "Keep clear", -900, 0)
    for index, tag in enumerate(AVOID_TAGS):
        choose = unreal.PCGActorSelectorSettings()
        choose.set_editor_property("actor_filter", unreal.PCGActorFilter.ALL_WORLD_ACTORS)
        choose.set_editor_property("actor_selection", unreal.PCGActorSelection.BY_TAG)
        choose.set_editor_property("actor_selection_tag", tag)
        choose.set_editor_property("select_multiple", True)
        choose.set_editor_property("must_overlap_self", True)
        source = graph.node(unreal.PCGDataFromActorSettings, f"Actors tagged {tag}", -1300, index * 170,
                            actor_selector=choose, mode=unreal.PCGGetDataFromActorMode.PARSE_ACTOR_COMPONENTS)
        graph.link(source, "Out", merge, "In")
    graph.avoid = merge
    graph.pick = graph.node(unreal.PCGExSelectorClassicFactoryProviderSettings, "Weighted random mesh", 2400, 0)


def layer(graph, title, spacing, keep=None, avoid_ground=None, on_ground=None, slope=None, near=None, far=None, prune=None):
    """Sample the terrain, keep the points where this layer can grow, and space them out. Returns (node, pin).

    spacing      cm between candidate points
    keep         (clump size in cm, coverage 0-1, edge softness, noise seed)
    avoid_ground {surface: highest weight allowed}      on_ground  {surface: lowest weight allowed}
    slope        steepest ground in degrees
    near / far   (node, distance): stay within / stay out of this distance of the earlier layer's points
    prune        half the closest distance between two points of this layer, in cm
    """
    stack = unreal.VoxelStackLayer()
    stack.set_editor_property("stack", unreal.load_asset(STACK))
    stack.set_editor_property("layer", unreal.load_asset(HEIGHT_LAYER))
    points = graph.node(unreal.PCGVoxelSamplerSettings, f"{title}: ground", 0, layer=stack, cell_size=float(spacing),
                        points_per_squared_meter=10000.0 / spacing ** 2, looseness=1.0)
    graph.link(graph.asset.get_input_node(), "In", points, "Bounding Shape")

    filters = []
    for ground, limit, comparison, word in (
            [(g, w, C.EQUAL_OR_SMALLER, "not on") for g, w in (avoid_ground or {}).items()]
            + [(g, w, C.EQUAL_OR_GREATER, "only on") for g, w in (on_ground or {}).items()]):
        filters.append(graph.filter_node(unreal.PCGExNumericCompareFilterProviderSettings, unreal.PCGExNumericCompareFilterConfig,
                                         f"{word} {ground}", 150 + 110 * len(filters), operand_a=selector(f"VST_Env_{ground}"),
                                         comparison=comparison, operand_b_value=number(limit)))
    if slope:
        up = unreal.PCGExInputShorthandSelectorDirection()
        up.set_editor_property("input", unreal.PCGExInputValueType.CONSTANT)
        up.set_editor_property("constant", unreal.Vector(0, 0, 1))
        compare = unreal.PCGExDotComparisonDetails()
        for name, value in (("domain", unreal.PCGExAngularDomain.SCALAR), ("comparison", C.EQUAL_OR_GREATER), ("dot_constant", math.cos(math.radians(slope)))):
            compare.set_editor_property(name, value)
        filters.append(graph.filter_node(unreal.PCGExDotFilterProviderSettings, unreal.PCGExDotFilterConfig, f"slope under {slope} deg",
                                         150 + 110 * len(filters), operand_a=UP_AXIS, transform_operand_a=False, operand_b_value=up,
                                         transform_operand_b=False, dot_comparison_details=compare))
    if keep:
        size, coverage, soft, seed = keep
        compare = unreal.PCGExCompareSelectorDouble()
        for name, value in (("comparison", C.EQUAL_OR_GREATER), ("input", unreal.PCGExInputValueType.CONSTANT), ("constant", threshold(coverage, soft / 2))):
            compare.set_editor_property(name, value)
        y = 150 + 110 * len(filters)
        noise = graph.filter_node(unreal.PCGExNoiseFilterProviderSettings, unreal.PCGExNoiseFilterConfig, f"clumps, {coverage:.0%} of ground", y, comparison=compare)
        for index, (cls, struct, name, values) in enumerate((
                (unreal.PCGExNoise3DFBMProviderSettings, unreal.PCGExNoiseConfigFBM, f"clumps of ~{size / 100:g} m",
                 {"frequency": 1.0 / size, "octaves": 3, "weight_factor": 1.0, "seed": seed}),
                (unreal.PCGExNoise3DWhiteProviderSettings, unreal.PCGExNoiseConfigWhite, "ragged edge",
                 {"frequency": 1.0, "weight_factor": max(soft / 2, 0.001), "seed": seed + 1}))):
            config = struct()
            for key, value in values.items():
                config.set_editor_property(key, value)
            source = graph.node(cls, name, 100, y + 110 * index, config=config)
            source.get_settings().set_editor_property("priority", index)
            graph.link(source, "Noise", noise, "Noises")
        filters.append(noise)
    for rules, comparison, word in ((near, C.EQUAL_OR_SMALLER, "within"), (far, C.EQUAL_OR_GREATER, "at least")):
        for targets, distance in ([rules] if isinstance(rules, tuple) else rules or []):
            rule = graph.filter_node(unreal.PCGExDistanceFilterProviderSettings, unreal.PCGExDistanceFilterConfig,
                                     f"{word} {distance / 100:g} m of {targets.label}", 150 + 110 * len(filters),
                                     comparison=comparison, distance_threshold_value=number(distance))
            for node, pin in targets.outputs:
                graph.link(node, pin, rule, "Targets")
            filters.append(rule)

    grow = graph.node(unreal.PCGExUberFilterSettings, f"{title}: where it can grow", 900)
    graph.link(points, "Out", grow, "In")
    for rule in filters:
        graph.link(rule, "Filter", grow, "Filters")
    clear = graph.node(unreal.PCGDifferenceSettings, "leave clear areas empty", 1200, density_function=unreal.PCGDifferenceDensityFunction.BINARY,
                       mode=unreal.PCGDifferenceMode.DISCRETE)
    graph.link(grow, "Inside", clear, "Source")
    graph.link(graph.avoid, "Out", clear, "Differences")
    extent = prune or spacing * 0.2
    size_node = graph.node(unreal.PCGBoundsModifierSettings, "room it needs", 1500, mode=unreal.PCGBoundsModifierMode.SET,
                           bounds_min=unreal.Vector(-extent, -extent, -100), bounds_max=unreal.Vector(extent, extent, 100))
    graph.link(clear, "Out", size_node, "In")
    last = size_node
    if prune:
        last = graph.node(unreal.PCGExSelfPruningSettings, f"at least {2 * prune / 100:g} m apart", 1800, random_range=1.0)
        graph.link(size_node, "Out", last, "In")
    return Targets(title.lower(), [(last, "Out")])


class Targets:
    """Points that later layers can grow around."""

    def __init__(self, label, outputs):
        self.label, self.outputs = label, outputs

    def __add__(self, other):
        return Targets(f"{self.label} or {other.label}", self.outputs + other.outputs)


def split(graph, targets, size, seed):
    """Divide a layer into two species that each hold their own patches."""
    compare = unreal.PCGExCompareSelectorDouble()
    for name, value in (("comparison", C.EQUAL_OR_GREATER), ("input", unreal.PCGExInputValueType.CONSTANT), ("constant", threshold(0.52, 0.125))):
        compare.set_editor_property(name, value)
    rule = graph.node(unreal.PCGExNoiseFilterProviderSettings, "species patches", 1900, 350)
    config = unreal.PCGExNoiseFilterConfig()
    config.set_editor_property("comparison", compare)
    rule.get_settings().set_editor_property("config", config)
    for index, (cls, struct, frequency, weight) in enumerate((
            (unreal.PCGExNoise3DFBMProviderSettings, unreal.PCGExNoiseConfigFBM, 1.0 / size, 1.0),
            (unreal.PCGExNoise3DWhiteProviderSettings, unreal.PCGExNoiseConfigWhite, 1.0, 0.125))):
        noise = struct()
        noise.set_editor_property("frequency", frequency)
        noise.set_editor_property("weight_factor", weight)
        noise.set_editor_property("seed", seed + index)
        source = graph.node(cls, "species noise", 1600, 350 + 130 * index, config=noise)
        graph.link(source, "Noise", rule, "Noises")
    fork = graph.node(unreal.PCGExUberFilterSettings, "which species", 2100, 0)
    for node, pin in targets.outputs:
        graph.link(node, pin, fork, "In")
    graph.link(rule, "Filter", fork, "Filters")
    return Targets(targets.label, [(fork, "Inside")]), Targets(targets.label, [(fork, "Outside")])


def plant(graph, targets, meshes_asset, scale, sink=(0, 0), upright=None, cull=0, shadow=True, collision=False, y=0):
    """Pick a mesh for every point, vary it, and spawn it. `upright` is the largest lean in degrees; None follows the ground."""
    lean = upright if upright is not None else 6
    vary = graph.node(unreal.PCGTransformPointsSettings, "size and turn", 2400, y,
                      rotation_min=unreal.Rotator(roll=-lean, pitch=-lean, yaw=-180), rotation_max=unreal.Rotator(roll=lean, pitch=lean, yaw=180),
                      absolute_rotation=upright is not None, scale_min=unreal.Vector(scale[0], scale[0], scale[0]),
                      scale_max=unreal.Vector(scale[1], scale[1], scale[1]), uniform_scale=True,
                      offset_min=unreal.Vector(0, 0, -sink[1]), offset_max=unreal.Vector(0, 0, -sink[0]))
    for node, pin in targets.outputs:
        graph.link(node, pin, vary, "In")
    source = unreal.PCGExInputShorthandNameSoftObjectPath()
    source.set_editor_property("input", unreal.PCGExInputValueType.CONSTANT)
    source.set_editor_property("constant", unreal.SoftObjectPath(meshes_asset.get_path_name()))
    fit = unreal.PCGExScaleToFitDetails()
    fit.set_editor_property("scale_to_fit_mode", unreal.PCGExFitMode.NONE)
    flat = unreal.PCGExJustificationDetails()
    for axis in "xyz":
        flat.set_editor_property(f"do_justify_{axis}", False)
    blends = meshes_asset.get_name() in terrain_rvt.PROFILES
    modes = unreal.PCGExStagingOutputMode
    pick = graph.node(unreal.PCGExAssetStagingSettings, f"pick from {meshes_asset.get_name()}", 2700, y, source_collection=source,
                      selector_mode=unreal.PCGExSelectorMode.EXTERNAL, output_mode=modes.COLLECTION_MAP if blends else modes.ATTRIBUTES, asset_path_attribute_name="AssetPath", scale_to_fit=fit, justification=flat)
    graph.link(vary, "Out", pick, "In")
    graph.link(graph.pick, "Selector", pick, "Selector")
    spawn = graph.node(unreal.PCGStaticMeshSpawnerSettings, "spawn", 3000, y)
    settings = spawn.get_settings()
    # PCGEx's own selector brings each entry's blended materials along; the plain one only knows the mesh.
    settings.set_mesh_selector_type(unreal.PCGExMeshSelectorStaged if blends else unreal.PCGMeshSelectorByAttribute)
    choose = settings.get_editor_property("mesh_selector_parameters")
    if not blends:
        choose.set_editor_property("attribute_name", "AssetPath")
    look = choose.get_editor_property("template_descriptor")
    # Voxel draws hilltops up to a metre low beyond about 65 m, so small things there would hover if they were drawn.
    look.set_editor_property("instance_start_cull_distance", int(cull * 0.8))
    look.set_editor_property("instance_end_cull_distance", int(cull))
    look.set_editor_property("cast_shadow", shadow)
    look.set_editor_property("use_default_collision", collision)
    if not collision:
        body = look.get_editor_property("body_instance")
        body.set_editor_property("collision_profile_name", "NoCollision")
        look.set_editor_property("body_instance", body)
        look.set_editor_property("can_ever_affect_navigation", False)
    choose.set_editor_property("template_descriptor", look)
    graph.link(pick, "Out", spawn, "In")
    if blends:
        graph.link(pick, "Map", spawn, "Overrides")


UP_AXIS = None  # set in run(): reads each point's own up direction


# ---------------------------------------------------------------- the two biomes

def build_forest():
    oak = collection("MC_Forest_OakOld", (1, meshes(f"{BF}/Trees/Oak", "OakLarge_A", "OakLarge_B", "OakLarge_C")))
    beech = collection("MC_Forest_BeechOld", (1, meshes(f"{BF}/Trees/Beech", "BeechLarge")))
    oak_mid = collection("MC_Forest_OakYoung", (3, meshes(f"{BF}/Trees/Oak", "OakMedium")), (1, meshes(f"{BF}/Trees/Oak", "OakLarge_D")))
    beech_mid = collection("MC_Forest_BeechYoung", (1, meshes(f"{BF}/Trees/Beech", "BeechMedium")))
    sapling = collection("MC_Forest_Saplings", (3, meshes(f"{BF}/Trees", "Sapling")), (2, meshes(f"{BF}/Trees/Oak", "Seedling")))
    dead = collection("MC_Forest_DeadWood", (2, meshes(f"{BF}/Debris", "FallenTree", "Trunk")), (2, meshes(f"{BF}/Debris", "Stump")))
    litter = collection("MC_Forest_Litter", (6, meshes(f"{BF}/Cover", "CoverLeaves")), (3, meshes(f"{BF}/Cover", "CoverTwig")), (1, meshes(f"{BF}/Cover", "CoverBranches")))
    herbs = collection("MC_Forest_Herbs", (3, meshes(f"{BF}/Plants", "PlantGround2")), (4, meshes(f"{BF}/Plants", "PlantsGround")))
    grass = collection("MC_Forest_Grass", (5, meshes(f"{BF}/Plants", "PlantsGrassA", "PlantsGrassB")), (1, meshes(f"{BF}/Plants", "PlantsGrassSeed")))
    boulders = collection("MC_Forest_Boulders", (5, meshes(f"{BF}/Rocks", "Rock_", "RockStone")), (1, meshes(f"{BF}/Rocks", "RockLarge")))
    pebbles = collection("MC_Forest_Pebbles", (1, meshes(f"{BF}/Cover", "CoverStones")))

    g = Graph("PCG_Growth_BroadleafForest")
    add_avoidance(g)
    off_desert = {k: 0.3 for k in DESERT_GROUND}
    soil = {**off_desert, "ForestStones": 0.3}

    g.row = 1
    old = layer(g, "Old trees", 280, keep=(4800, 0.5, 0.2, 11), avoid_ground=soil, slope=24, prune=330)
    oaks, beeches = split(g, old, 6000, 71)
    plant(g, oaks, oak, (0.85, 1.15), sink=(10, 30), upright=2.5, collision=True)
    plant(g, beeches, beech, (0.8, 1.08), sink=(10, 30), upright=2.0, collision=True, y=350)
    g.row = 2
    young = layer(g, "Young trees", 200, keep=(2600, 0.36, 0.3, 13), avoid_ground=soil, slope=28, near=(old, 1500), far=(old, 430), prune=150)
    oaks, beeches = split(g, young, 6000, 71)
    plant(g, oaks, oak_mid, (0.7, 1.05), sink=(5, 15), upright=4, collision=True)
    plant(g, beeches, beech_mid, (0.8, 1.35), sink=(3, 10), upright=5, collision=True, y=350)
    trees = old + young
    g.row = 3
    saplings = layer(g, "Saplings", 110, keep=(850, 0.17, 0.15, 17), avoid_ground=soil, slope=30, near=(old, 1800), far=[(old, 300), (young, 130)], prune=34)
    plant(g, saplings, sapling, (0.7, 1.3), sink=(0, 4), upright=7, cull=16000)
    g.row = 4
    wood = layer(g, "Dead wood", 800, keep=(3000, 0.3, 0.8, 19), avoid_ground=off_desert, slope=20, near=(old, 1300), far=(trees, 330), prune=330)
    plant(g, wood, dead, (0.8, 1.1), sink=(6, 16), collision=True)
    g.row = 5
    stones = layer(g, "Stream boulders", 260, keep=(1500, 0.42, 0.5, 23), avoid_ground=off_desert, on_ground={"ForestStones": 0.45}, prune=115)
    plant(g, stones, boulders, (0.45, 1.05), sink=(12, 35), collision=True)
    g.row = 6
    lone = layer(g, "Woodland boulders", 700, keep=(2600, 0.12, 0.3, 29), avoid_ground=soil, slope=30, far=(trees, 260), prune=140)
    plant(g, lone, boulders, (0.4, 1.0), sink=(15, 45), collision=True)
    rocks = stones + lone
    g.row = 7
    small = layer(g, "Pebbles", 48, keep=(420, 0.5, 0.5, 31), avoid_ground=off_desert, near=(rocks, 330))
    plant(g, small, pebbles, (0.6, 1.5), sink=(1, 5), cull=6000, shadow=False)
    g.row = 8
    cover = layer(g, "Litter", 105, keep=(700, 0.5, 0.5, 37), avoid_ground=soil, slope=32, near=(trees, 850), far=(trees, 60))
    plant(g, cover, litter, (0.7, 1.25), sink=(0, 2), cull=7000, shadow=False)
    g.row = 9
    shade = layer(g, "Shade herbs", 58, keep=(620, 0.27, 0.3, 41), avoid_ground=soil, slope=32, near=(old, 1150), far=[(trees, 75), (rocks, 70)])
    plant(g, shade, herbs, (0.7, 1.35), sink=(0, 3), upright=9, cull=9000)
    g.row = 10
    open_grass = layer(g, "Grass", 42, keep=(1200, 0.4, 0.35, 43), avoid_ground={**soil, "ForestDirt": 0.6}, slope=34, far=[(old, 480), (rocks, 60)])
    plant(g, open_grass, grass, (0.7, 1.3), sink=(0, 3), upright=9, cull=8000)
    g.save()
    return g.asset


def build_desert():
    rock = f"{MS}/3D_Asset"
    plants = f"{MS}/3D_Plant"
    big = collection("MC_Desert_Outcrops", (1, meshes(rock, "saiuE_LOD0", "sakbO_LOD0", "rlbx3_LOD0", "saxvy_LOD0")))
    medium = collection("MC_Desert_Boulders", (1, meshes(rock, "rkwcX_LOD0", "rkrvT_LOD0", "rkiuM_LOD0", "rkowt_LOD0", "rjmsP_LOD0", "rlbfO_LOD0")))
    slabs = collection("MC_Desert_Slabs", (1, meshes(rock, "rkuun_LOD0", "sapxs_LOD0", "rkswM_LOD0", "rjqxO_LOD0", "rkDti_LOD0", "rkkvV_LOD0", "rkvfG_LOD0", "rknfY_LOD0", "rkdau_LOD0")))
    stones = collection("MC_Desert_Stones", (1, meshes(rock, "rjuam_LOD0", "rjqxM_LOD0", "rjEun_LOD0", "rjBrt_LOD0", "rjFuh_LOD0", "rjApI_LOD0", "rkctj_LOD0")))
    acacia = meshes(f"{plants}/02_Acacia_semkO", "_LOD0")
    numbered = {p.split("/")[-1]: p for p in acacia}
    shrub = collection("MC_Desert_AcaciaShrubs", (1, [numbered[f"Var{i}_LOD0"] for i in (1, 2, 3, 9)]))
    seedling = collection("MC_Desert_AcaciaSeedlings", (3, [numbered[f"Var{i}_LOD0"] for i in (4, 5, 6, 7, 8)]), (1, [numbered[f"Var{i}_LOD0"] for i in (10, 11, 12)]))
    tufts = collection("MC_Desert_DryTufts", (1, meshes(f"{plants}/01_Dry_Plant_scxn5", "_LOD0")))
    annuals = collection("MC_Desert_Annuals", (3, meshes(f"{plants}/06_Desert_Grass_scvhd", "_LOD0")), (2, meshes(f"{plants}/04_Plant_Annual_scwhj", "_LOD0")), (2, meshes(f"{plants}/05_Desert_Plants_sconJ", "_LOD0")))
    lone = collection("MC_Desert_Forbs", (1, meshes(f"{plants}/03_Desert_Plant_scvkX", "_LOD0")))

    g = Graph("PCG_Growth_SandstoneDesert")
    add_avoidance(g)
    off_forest = {k: 0.3 for k in FOREST_GROUND}
    loose = {**off_forest, "Sandstone": 0.45}

    g.row = 1
    outcrops = layer(g, "Outcrops", 900, keep=(5500, 0.24, 0.1, 101), avoid_ground={**off_forest, "SandstoneGravel": 0.5}, slope=30, prune=560)
    plant(g, outcrops, big, (0.7, 1.25), sink=(15, 55), collision=True)
    g.row = 2
    boulders = layer(g, "Boulders", 330, keep=(1700, 0.36, 0.5, 103), avoid_ground=off_forest, near=(outcrops, 2300), far=(outcrops, 420), prune=135)
    plant(g, boulders, medium, (0.6, 1.3), sink=(6, 24), collision=True)
    rocks = outcrops + boulders
    g.row = 3
    flakes = layer(g, "Slabs", 135, keep=(800, 0.36, 0.5, 107), avoid_ground=off_forest, near=(rocks, 850), far=(boulders, 110), prune=48)
    plant(g, flakes, slabs, (0.4, 0.95), sink=(2, 8), cull=11000)
    g.row = 4
    wash = layer(g, "Wash stones", 110, keep=(650, 0.45, 0.6, 109), avoid_ground=off_forest, on_ground={"SandstoneGravel": 0.45}, prune=24)
    plant(g, wash, stones, (0.35, 1.1), sink=(1, 5), cull=9000)
    g.row = 5
    shrubs = layer(g, "Acacia", 380, keep=(3600, 0.36, 0.5, 113), avoid_ground=loose, slope=20, far=(boulders, 150), prune=230)
    plant(g, shrubs, shrub, (1.2, 2.3), sink=(1, 6), upright=8, collision=False)
    g.row = 6
    young = layer(g, "Acacia seedlings", 85, keep=(500, 0.38, 0.5, 127), avoid_ground=loose, slope=22, near=(shrubs, 420), far=(shrubs, 70), prune=26)
    plant(g, young, seedling, (0.6, 1.3), sink=(0, 3), upright=10, cull=8000)
    g.row = 7
    shelter = layer(g, "Sheltered annuals", 38, keep=(330, 0.42, 0.5, 131), avoid_ground=loose, near=(shrubs + boulders, 260), far=(boulders, 80))
    plant(g, shelter, annuals, (0.7, 1.5), sink=(0, 2), upright=10, cull=7000)
    g.row = 8
    dry = layer(g, "Dry tufts", 105, keep=(1100, 0.2, 0.35, 137), avoid_ground=loose, slope=24, far=(boulders, 90), prune=30)
    plant(g, dry, tufts, (0.5, 1.15), sink=(1, 4), upright=9, cull=8000)
    g.row = 9
    forbs = layer(g, "Open-ground forbs", 95, keep=(1500, 0.14, 0.4, 139), avoid_ground=loose, slope=24)
    plant(g, forbs, lone, (0.7, 1.4), sink=(0, 2), upright=8, cull=7000)
    g.save()
    return g.asset


def enable_instancing():
    """The Sandstone pack's two parent materials ship without this flag. The editor covers for it, but a running game
    then draws every scattered rock and plant in the grey default material."""
    for name in ("Standard_MasterMaterial", "Foliage_MasterMaterial"):
        path = f"/Game/Megascans_2K/Master_Materials/{name}"
        material = unreal.load_asset(path)
        if material.get_editor_property("used_with_instanced_static_meshes"):
            continue
        material.set_editor_property("used_with_instanced_static_meshes", True)
        unreal.MaterialEditingLibrary.recompile_material(material)
        if not unreal.EditorAssetLibrary.save_loaded_asset(material):
            raise RuntimeError(f"could not save {path}")


def run():
    enable_instancing()
    global UP_AXIS
    UP_AXIS = selector("$Rotation.Up")
    for folder in (FOLDER, COLLECTIONS):
        assets.make_directory(folder)
    for graph in (build_forest(), build_desert()):
        unreal.log_warning(f"Growth: {graph.get_name()} has {len(graph.get_editor_property('nodes'))} nodes and {len(graph.get_all_edges())} edges")


if __name__ == "__main__":
    run()
