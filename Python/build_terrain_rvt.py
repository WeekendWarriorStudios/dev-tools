"""Blend rocks, logs and tree bases into Voxel terrain with runtime virtual textures (RVT).

How it works
  1. The ground material (build_voxel_ninja_surfaces.py) writes its dry colour, normal, roughness, a mask and its height
     into two virtual textures. A VoxelWorld draws into them once setup_level() has run on its map.
  2. MF_Env_TerrainBlend compares each mesh pixel's height with the captured ground. Near the ground it fades to the
     ground's own surface with a noisy edge; on upward faces it settles a little ground material higher up.
  3. Copies of the packs' parent materials and instances use that function. The packs themselves are not changed.
     build_growth_biomes.py swaps the copies in when it scatters; blend_actors() does it for meshes placed by hand.

Where there is no RVT volume, or no terrain under a mesh, the mask reads 0 and the material looks like the original.
Thin plants, grass and leaf litter are left out: they are too small or too see-through for a ground blend to help.

To use it on another map: run setup_level() with the map open, then select meshes and run blend_actors().
"""

import sys
from pathlib import Path

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_voxel_ninja_surfaces as ground  # noqa: E402

FOLDER = "/Game/Environment/TextureLibrary/TerrainBlend"
MATERIALS = f"{FOLDER}/Materials"
SURFACE_RVT = f"{FOLDER}/RVT_Env_GroundSurface"
HEIGHT_RVT = f"{FOLDER}/RVT_Env_GroundHeight"
FUNCTION = f"{FOLDER}/MF_Env_TerrainBlend"
# A material may read two parameter collections. The Broadleaf pack uses one for its wind, so its version of the function
# follows the weather's wetness, dust and snow but not Fluid Ninja's.
FUNCTION_NO_FLUID = f"{FOLDER}/MF_Env_TerrainBlend_NoFluid"
NOISE = ground.MACRO_NOISE_PATH

# Pack parent material -> (our copy, whether it can follow Fluid Ninja)
PARENTS = {
    "/Game/Megascans_2K/Master_Materials/Standard_MasterMaterial": (f"{FOLDER}/M_Blend_MegascansRock", True),
    "/Game/MWCommon/_Legacy2/Materials/MASTER/MTL_MW_General_Winter_MASTER": (f"{FOLDER}/M_Blend_BroadleafSolid", False),
}

# Mesh collection -> (height of the blend above the ground in cm, how much ground material settles on top, 0 to 1)
PROFILES = {
    "MC_Desert_Outcrops": (45, 0.55),
    "MC_Desert_Boulders": (24, 0.5),
    "MC_Desert_Slabs": (6, 0.35),
    "MC_Desert_Stones": (4, 0.25),
    "MC_Forest_Boulders": (28, 0.3),
    "MC_Forest_DeadWood": (14, 0.25),
    "MC_Forest_OakOld": (45, 0.0),
    "MC_Forest_BeechOld": (45, 0.0),
    "MC_Forest_OakYoung": (20, 0.0),
    "MC_Forest_BeechYoung": (20, 0.0),
}

assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
MT = unreal.RuntimeVirtualTextureMaterialType


def _asset(path, cls, factory):
    folder, name = path.rsplit("/", 1)
    return unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name, folder, cls, factory)


def build_textures():
    """Tiles are 256 texels. Over 512 m the surface gets 0.4 cm per texel and the height, which changes slowly, 6 cm.
    Only the parts on screen are kept in memory, so the size sets sharpness rather than cost."""
    made = []
    for path, kind, tiles in ((SURFACE_RVT, MT.BASE_COLOR_NORMAL_SPECULAR_MASK_Y_CO_CG, 9), (HEIGHT_RVT, MT.WORLD_HEIGHT, 5)):
        texture = _asset(path, unreal.RuntimeVirtualTexture, None)
        for name, value in (("material_type", kind), ("tile_count", tiles), ("tile_size", 2), ("tile_border_size", 2)):
            texture.set_editor_property(name, value)
        ground._save(texture)
        made.append(texture)
    return made


class Nodes:
    """Small helper to write a material function as expressions."""

    def __init__(self, owner):
        self.owner, self.count = owner, 0

    def new(self, cls, **props):
        self.count += 1
        node = ground._make_expr(self.owner, getattr(unreal, "MaterialExpression" + cls), -2600 + 220 * (self.count % 12), 160 * (self.count // 12))
        for name, value in props.items():
            node.set_editor_property(name, value)
        return node

    def link(self, source, target, pin):
        node, output = source if isinstance(source, tuple) else (source, "")
        if not lib.connect_material_expressions(node, output, target, pin):
            raise RuntimeError(f"could not connect {node.get_name()}.{output} to {target.get_name()}.{pin}")
        return target

    def value(self, x):
        return self.new("Constant", r=float(x)) if isinstance(x, (int, float)) else x

    def op(self, cls, a, b):
        node = self.new(cls)
        self.link(self.value(a), node, "A")
        return self.link(self.value(b), node, "B")

    def add(self, a, b): return self.op("Add", a, b)
    def sub(self, a, b): return self.op("Subtract", a, b)
    def mul(self, a, b): return self.op("Multiply", a, b)
    def div(self, a, b): return self.op("Divide", a, b)
    def max(self, a, b): return self.op("Max", a, b)

    def sat(self, a): return self.link(a, self.new("Saturate"), "")

    def lerp(self, a, b, alpha):
        return self.link(alpha, self.op("LinearInterpolate", a, b), "Alpha")

    def mask(self, a, channels):
        return self.link(a, self.new("ComponentMask", **{c: c in channels for c in "rgba"}), "")

    def scalar(self, name, default, group, tip, sort):
        return self.new("ScalarParameter", parameter_name=name, default_value=float(default), group=group, desc=tip, sort_priority=sort)

    def collection(self, path, name):
        return self.new("CollectionParameter", collection=unreal.load_asset(path), parameter_name=name)


def _weather(n, colour, rough, position, follow_fluid):
    """The live wetness, dust and snow of the ground material, with the same strengths, on top of the captured dry ground."""
    wet = n.value(0.0)
    if follow_fluid:
        uv, inside = ground._ninja_uv(n.owner, n.mask(position, "rg"))
        fluid = n.new("TextureSampleParameter2D", parameter_name="FluidVelocityDensityMap", texture=unreal.load_asset(ground.FLUID_RT_PATH),
                      sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        n.link(uv, fluid, "UVs")
        wet = n.mul(n.mul(n.sat(n.max((fluid, "B"), (fluid, "A"))), inside), 0.75)
    weather = ground.UDW_MPC_PATH
    has_weather = assets.does_asset_exist(weather)
    if has_weather:
        wet = n.max(wet, n.collection(weather, "Wet"))
    wet = n.sat(wet)
    colour = n.lerp(colour, n.mul(colour, 0.55), wet)
    rough = n.lerp(rough, n.collection(weather, "Water Roughness") if has_weather else 0.12, wet)
    if has_weather:
        dust = n.sat(n.mul(n.collection(weather, "Dusty"), 0.65))
        snow = n.sat(n.mul(n.collection(weather, "Snowy"), 0.85))
        colour = n.lerp(colour, n.mask(n.collection(weather, "Dust Color"), "rgb"), dust)
        colour = n.lerp(colour, n.mask(n.collection(weather, "Snow Color"), "rgb"), snow)
        rough = n.lerp(rough, 0.35, snow)
    return colour, rough


def build_function(path, surface, height, follow_fluid):
    function = _asset(path, unreal.MaterialFunction, unreal.MaterialFunctionFactoryNew())
    for _ in range(40):  # one call leaves some behind, and a stray output breaks every material that uses the function
        if not lib.get_num_material_expressions_in_function(function):
            break
        lib.delete_all_material_expressions_in_function(function)
    if lib.get_num_material_expressions_in_function(function):
        raise RuntimeError(f"could not clear {path}")
    function.set_editor_property("description", "Fades a mesh into the Voxel terrain captured in the ground virtual textures.")
    n = Nodes(function)
    group = "Terrain Blend"
    amount = n.scalar("BlendAmount", 1, group, "0 turns the blend off", 1)
    blend_height = n.scalar("BlendHeight", 25, group, "Height above the ground, in cm, where the mesh is fully itself", 2)
    sharpness = n.scalar("BlendSharpness", 1.6, group, "Higher gives a harder edge", 3)
    noise_amount = n.scalar("BlendNoise", 0.75, group, "How ragged the edge is, 0 to 1", 4)
    noise_tiling = n.scalar("BlendNoiseTiling", 0.006, group, "Size of the ragged edge: 1 / width in cm", 5)
    settle = n.scalar("SettledAmount", 0.3, group, "Ground material lying on upward faces", 6)
    settle_reach = n.scalar("SettledHeight", 160, group, "Height, in cm, above which none settles", 7)
    settle_slope = n.scalar("SettledSlope", 0.72, group, "How flat a face must be to hold it, 0 to 1", 8)
    normal_amount = n.scalar("BlendNormal", 0.85, group, "How far shading follows the ground's normal", 9)
    fade_start = n.scalar("BlendFadeStart", 5000, group, "Distance, in cm, where the blend starts to fade out", 10)
    fade_length = n.scalar("BlendFadeLength", 2000, group, "Distance, in cm, over which it fades. Voxel lowers far hilltops, so keep it near", 11)

    position = n.new("WorldPosition")
    samples = []
    for name, texture in (("GroundSurfaceRVT", surface), ("GroundHeightRVT", height)):
        samples.append(n.new("RuntimeVirtualTextureSampleParameter", parameter_name=name, group=group, virtual_texture=texture,
                             material_type=texture.get_editor_property("material_type"), single_physical_space=texture.get_editor_property("single_physical_space")))
    captured, captured_height = samples
    above = n.sub(n.mask(position, "b"), (captured_height, "WorldHeight"))

    # Shifting by height keeps the noise from smearing into vertical streaks on steep faces.
    noise_uv = n.mul(n.add(n.mask(position, "rg"), n.mask(position, "b")), noise_tiling)
    noise = n.new("TextureSampleParameter2D", parameter_name="BlendNoiseMap", group=group, texture=unreal.load_asset(NOISE))
    n.link(noise_uv, noise, "UVs")
    ragged = n.lerp(1.0, n.mul((noise, "R"), 2.0), noise_amount)

    contact = n.sat(n.sub(1.0, n.div(above, n.max(n.mul(blend_height, ragged), 0.5))))
    power = n.link(contact, n.new("Power"), "Base")
    contact = n.link(sharpness, power, "Exp")

    facing = n.mask(n.new("VertexNormalWS"), "b")
    lying = n.sat(n.div(n.sub(facing, settle_slope), n.max(n.sub(1.0, settle_slope), 0.01)))
    low = n.sat(n.sub(1.0, n.div(above, n.max(settle_reach, 1.0))))
    settled = n.sat(n.mul(n.mul(n.mul(lying, low), ragged), settle))

    # The capture looks straight down, so it is stretched on cliffs.
    ground_normal = (captured, "Normal")
    gentle = n.sat(n.div(n.sub(n.mask(ground_normal, "b"), 0.3), 0.3))
    camera = n.new("CameraPositionWS")
    distance = n.link(position, n.link(camera, n.new("Distance"), "A"), "B")
    near = n.sub(1.0, n.sat(n.div(n.sub(distance, fade_start), n.max(fade_length, 1.0))))
    alpha = n.mul(n.max(contact, settled), n.mul(n.mul(n.sat((captured, "Mask")), gentle), n.mul(near, amount)))
    alpha = n.sat(alpha)

    colour, rough = _weather(n, (captured, "BaseColor"), (captured, "Roughness"), position, follow_fluid)
    local = n.new("Transform", transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
                  transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
    n.link(ground_normal, local, "")
    for index, (name, source) in enumerate((("BaseColor", colour), ("Roughness", rough), ("Normal", local), ("Alpha", alpha), ("NormalAlpha", n.mul(alpha, normal_amount)))):
        n.link(source, n.new("FunctionOutput", output_name=name, sort_priority=index), "")
    lib.update_material_function(function)
    ground._save(function)
    return function


def _insert_blend(material, function):
    """Put the blend between a parent material's result and its outputs."""
    n = Nodes(material)
    P = unreal.MaterialProperty
    call = n.new("MaterialFunctionCall")
    call.set_material_function(function)
    if material.get_editor_property("use_material_attributes"):
        source = lib.get_material_property_input_node(material, P.MP_MATERIAL_ATTRIBUTES)
        output = lib.get_material_property_input_node_output_name(material, P.MP_MATERIAL_ATTRIBUTES)
        captured = n.new("MakeMaterialAttributes")
        for pin in ("BaseColor", "Roughness", "Normal"):
            n.link((call, pin), captured, pin)
        # Vertex animation stays the mesh's own.
        blend = n.new("BlendMaterialAttributes", vertex_attribute_blend_type=unreal.MaterialAttributeBlend.USE_A)
        n.link((source, output), blend, "A")
        n.link(captured, blend, "B")
        n.link((call, "Alpha"), blend, "Alpha")
        lib.connect_material_property(blend, "", P.MP_MATERIAL_ATTRIBUTES)
        return
    for prop, pin, alpha in ((P.MP_BASE_COLOR, "BaseColor", "Alpha"), (P.MP_ROUGHNESS, "Roughness", "Alpha"), (P.MP_NORMAL, "Normal", "NormalAlpha")):
        source = (lib.get_material_property_input_node(material, prop), lib.get_material_property_input_node_output_name(material, prop))
        lib.connect_material_property(n.lerp(source, (call, pin), (call, alpha)), "", prop)
    metal = lib.get_material_property_input_node(material, P.MP_METALLIC)
    if metal:
        source = (metal, lib.get_material_property_input_node_output_name(material, P.MP_METALLIC))
        lib.connect_material_property(n.lerp(source, 0.0, (call, "Alpha")), "", P.MP_METALLIC)


def build_parents(functions):
    """Copy the pack parents afresh each time: rebuilding a function drops the links of materials that use it.
    The instances keep their own settings, and blended() gives them the new parent."""
    for original, (copy, follow_fluid) in PARENTS.items():
        if assets.does_asset_exist(copy) and not assets.delete_asset(copy):
            raise RuntimeError(f"could not replace {copy}; close other Unreal processes that use this project")
        material = assets.duplicate_asset(original, copy)
        _insert_blend(material, functions[follow_fluid])
        material.set_editor_property("used_with_instanced_static_meshes", True)
        material.set_editor_property("used_with_nanite", True)
        lib.recompile_material(material)
        ground._save(material)


def blended(material):
    """Our copy of a pack material, made on first use, or None when its parent is not one we blend."""
    path = material.get_path_name().split(".")[0]
    if path in PARENTS:
        return unreal.load_asset(PARENTS[path][0])
    if not isinstance(material, unreal.MaterialInstanceConstant):
        return None
    if path.startswith(FOLDER):
        return material
    parent = blended(material.get_editor_property("parent"))
    if not parent:
        return None
    copy = f"{MATERIALS}/{material.get_name()}_Blend"
    instance = unreal.load_asset(copy) if assets.does_asset_exist(copy) else assets.duplicate_asset(path, copy)
    if instance.get_editor_property("parent") != parent:
        lib.set_material_instance_parent(instance, parent)
        ground._save(instance)
    return instance


def blend_overrides(mesh, profile=None):
    """{slot index: blended material} for the slots of a mesh that can blend."""
    slots = {}
    for index, slot in enumerate(mesh.get_editor_property("static_materials")):
        material = slot.get_editor_property("material_interface")
        instance = blended(material) if material else None
        if not instance:
            continue
        slots[index] = instance
        if profile in PROFILES and isinstance(instance, unreal.MaterialInstanceConstant):
            height, settled = PROFILES[profile]
            lib.set_material_instance_scalar_parameter_value(instance, "BlendHeight", height)
            lib.set_material_instance_scalar_parameter_value(instance, "SettledAmount", settled)
            lib.update_material_instance(instance)
            ground._save(instance)
    return slots


def blend_actors(chosen=None):
    """Swap the blended materials onto placed static meshes: the given actors, or the current selection."""
    chosen = chosen or unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_selected_level_actors()
    changed = 0
    for actor in chosen:
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh = component.get_editor_property("static_mesh")
            for index, material in (blend_overrides(mesh) if mesh else {}).items():
                component.set_material(index, material)
                changed += 1
    unreal.log_warning(f"TerrainBlend: {changed} material slots now blend with the terrain")
    return changed


def setup_level(centre, size, folder="Terrain"):
    """Make every VoxelWorld in the open map draw into the virtual textures, and place the two volumes that cover it.
    centre and size are in cm. Terrain outside the box is not captured, so meshes there keep their normal look."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    textures = [unreal.load_asset(SURFACE_RVT), unreal.load_asset(HEIGHT_RVT)]
    present = {}
    for actor in actors.get_all_level_actors():
        if isinstance(actor, unreal.VoxelWorld):
            others = [t for t in actor.get_editor_property("runtime_virtual_textures") if t and t not in textures]
            actor.set_editor_property("runtime_virtual_textures", others + textures)
            mega = actor.get_editor_property("mega_material")
            if mega and mega.get_editor_property("NonNaniteMaterialType") != unreal.VoxelMegaMaterialGenerationType.GENERATED and not mega.get_editor_property("CustomNonNaniteMaterial"):
                unreal.log_warning(f"TerrainBlend: {mega.get_name()} has no non-Nanite material, so its ground will not be captured. "
                                   "Set its Non Nanite Material Type to Generated, save it, and open the map once in the full editor.")
        elif isinstance(actor, unreal.RuntimeVirtualTextureVolume):
            present[actor.get_actor_label()] = actor
    for texture in textures:
        label = texture.get_name() + "_Volume"
        volume = present.get(label) or actors.spawn_actor_from_class(unreal.RuntimeVirtualTextureVolume, unreal.Vector())
        volume.set_actor_label(label)
        volume.set_folder_path(folder)
        # The volume is a unit box that starts at its actor's corner.
        volume.set_actor_transform(unreal.Transform(location=[c - s / 2 for c, s in zip(centre, size)], scale=list(size)), False, True)
        component = volume.get_component_by_class(unreal.RuntimeVirtualTextureComponent)
        component.set_editor_property("virtual_texture", texture)
        component.set_editor_property("hide_primitives", False)


def run():
    for folder in (FOLDER, MATERIALS):
        assets.make_directory(folder)
    surface, height = build_textures()
    build_parents({fluid: build_function(path, surface, height, fluid) for path, fluid in ((FUNCTION, True), (FUNCTION_NO_FLUID, False))})
    made = 0
    for name in PROFILES:
        meshes = unreal.load_asset(f"/Game/Environment/PCG/Growth/Collections/{name}")
        for entry in meshes.get_editor_property("entries") if meshes else []:
            made += len(blend_overrides(entry.get_editor_property("static_mesh"), name))
    unreal.log_warning(f"TerrainBlend: {made} mesh slots have a blended material, {len(assets.list_assets(MATERIALS))} instances")


if __name__ == "__main__":
    run()
