"""Build M_Env_VoxelNinjaSurface_POM, 8 core Voxel terrain MaterialInstances,
matching VoxelSurfaceTypeAssets, and a starter VoxelMegaMaterial.

Combines:
  - World-space macro-variation UV breakup (anti-tiling)
  - Parallax Occlusion / Height Offset driven by Megascans 4K Displacement
  - Dedicated Ambient Occlusion & Roughness control
  - Fluid Ninja Live RT_VelocityDensity wetness / darkening / roughness response

After running this, open a voxel map once in the full editor. Voxel keeps generated copies of these materials
(MegaMaterialCache) and only the editor can rebuild them: with stale copies, starting with -game crashes.
"""

import json
from pathlib import Path
import unreal

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_PATH = PROJECT_ROOT / "dev-tools" / "voxel_ninja_surface_report.json"

MASTER_FOLDER = "/Game/Environment/TextureLibrary/MasterMaterials"
MASTER_NAME = "M_Env_VoxelNinjaSurface_POM"
VOXEL_ROOT = "/Game/Environment/TextureLibrary/VoxelSurfaces"
VOXEL_MI_FOLDER = f"{VOXEL_ROOT}/Materials"
VOXEL_ST_FOLDER = f"{VOXEL_ROOT}/SurfaceTypes"

FLUID_RT_PATH = "/Game/FluidNinjaLive/Textures/TempRenderTargets/RT_VelocityDensity"
MACRO_NOISE_PATH = "/Game/FluidNinjaLive/Core/Assets/T_NoiseTemplate1"
UDW_MPC_PATH = "/Game/UltraDynamicSky/Materials/Weather/UltraDynamicWeather_Parameters"

CORE_SURFACES = [
    {
        "key": "MeadowTurf",
        "albedo": "/Game/MegascansMeadowPack/Showcase/Ground_Material/oilpg_4K_Albedo",
        "normal": "/Game/MegascansMeadowPack/Showcase/Ground_Material/oilpg_4K_Normal",
        "roughness": "/Game/MegascansMeadowPack/Showcase/Ground_Material/oilpg_4K_Roughness",
        "displacement": None,
        "tiling": 0.004,
        "pom_height": 0.025,
    },
    {
        "key": "WastelandMud",
        "albedo": "/Game/Megascans_4k/Surface/04_Soil_Mud_pkbch0/pkbch0_4K_Albedo",
        "normal": "/Game/Megascans_4k/Surface/04_Soil_Mud_pkbch0/pkbch0_4K_Normal",
        "roughness": "/Game/Megascans_4k/Surface/04_Soil_Mud_pkbch0/pkbch0_4K_Roughness",
        "displacement": "/Game/Megascans_4k/Surface/04_Soil_Mud_pkbch0/pkbch0_4K_Displacement",
        "tiling": 0.0035,
        "pom_height": 0.04,
    },
    {
        "key": "WastelandClay",
        "albedo": "/Game/Megascans_4k/Surface/010_Soil_Clay_pjDvY0/pjDvY0_4K_Albedo",
        "normal": "/Game/Megascans_4k/Surface/010_Soil_Clay_pjDvY0/pjDvY0_4K_Normal",
        "roughness": "/Game/Megascans_4k/Surface/010_Soil_Clay_pjDvY0/pjDvY0_4K_Roughness",
        "displacement": "/Game/Megascans_4k/Surface/010_Soil_Clay_pjDvY0/pjDvY0_4K_Displacement",
        "tiling": 0.0035,
        "pom_height": 0.035,
    },
    {
        "key": "WastelandDirt",
        "albedo": "/Game/Megascans_4k/Surface/01_Soil_Dirt_pjEvh20/pjEvh20_4K_Albedo",
        "normal": "/Game/Megascans_4k/Surface/01_Soil_Dirt_pjEvh20/pjEvh20_4K_Normal",
        "roughness": "/Game/Megascans_4k/Surface/01_Soil_Dirt_pjEvh20/pjEvh20_4K_Roughness",
        "displacement": "/Game/Megascans_4k/Surface/01_Soil_Dirt_pjEvh20/pjEvh20_4K_Displacement",
        "tiling": 0.0035,
        "pom_height": 0.03,
    },
    {
        "key": "WastelandSand",
        "albedo": "/Game/Megascans_4k/Surface/13_Soil_Sand_pkbgK20/pkbgK20_4K_Albedo",
        "normal": "/Game/Megascans_4k/Surface/13_Soil_Sand_pkbgK20/pkbgK20_4K_Normal",
        "roughness": "/Game/Megascans_4k/Surface/13_Soil_Sand_pkbgK20/pkbgK20_4K_Roughness",
        "displacement": "/Game/Megascans_4k/Surface/13_Soil_Sand_pkbgK20/pkbgK20_4K_Displacement",
        "tiling": 0.003,
        "pom_height": 0.02,
    },
    {
        "key": "WastelandRoughSoil",
        "albedo": "/Game/Megascans_4k/Surface/14_Soil_Rough_pjEvh0/pjEvh0_4K_Albedo",
        "normal": "/Game/Megascans_4k/Surface/14_Soil_Rough_pjEvh0/pjEvh0_4K_Normal",
        "roughness": "/Game/Megascans_4k/Surface/14_Soil_Rough_pjEvh0/pjEvh0_4K_Roughness",
        "displacement": "/Game/Megascans_4k/Surface/14_Soil_Rough_pjEvh0/pjEvh0_4K_Displacement",
        "tiling": 0.0035,
        "pom_height": 0.04,
    },
    {
        "key": "Sandstone",
        "albedo": "/Game/Megascans_4k/3D_Asset/01_Rock_Sandstone_ogyvN/ogyvN_4K_Albedo",
        "normal": "/Game/Megascans_4k/3D_Asset/01_Rock_Sandstone_ogyvN/ogyvN_4K_NormalLOD0",
        "roughness": "/Game/Megascans_4k/3D_Asset/01_Rock_Sandstone_ogyvN/ogyvN_4K_Roughness",
        "displacement": "/Game/Megascans_4k/3D_Asset/01_Rock_Sandstone_ogyvN/ogyvN_4K_Displacement",
        "tiling": 0.0025,
        "pom_height": 0.045,
    },
    {
        "key": "GraniteRock",
        "albedo": "/Game/Megascans_4k/3D_Asset/010_Granite_Rock_pdcgj/pdcgj_4K_Albedo",
        "normal": "/Game/Megascans_4k/3D_Asset/010_Granite_Rock_pdcgj/pdcgj_4K_NormalLOD0",
        "roughness": "/Game/Megascans_4k/3D_Asset/010_Granite_Rock_pdcgj/pdcgj_4K_Roughness",
        "displacement": "/Game/Megascans_4k/3D_Asset/010_Granite_Rock_pdcgj/pdcgj_4K_Displacement",
        "tiling": 0.0025,
        "pom_height": 0.045,
    },
]


def _make_expr(mat, cls, x, y):
    return unreal.MaterialEditingLibrary.create_material_expression(mat, cls, x, y)


def _connect(src, src_pin, dst, dst_pin):
    unreal.MaterialEditingLibrary.connect_material_expressions(src, src_pin, dst, dst_pin)


def _rgb(mat, src, x, y):
    """Drop the alpha of a collection colour, which cannot be blended with a texture's three channels."""
    mask = _make_expr(mat, unreal.MaterialExpressionComponentMask, x, y)
    for channel in ("r", "g", "b"):
        mask.set_editor_property(channel, True)
    mask.set_editor_property("a", False)
    _connect(src, "", mask, "")
    return mask


def build_master_material():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat_lib = unreal.MaterialEditingLibrary
    master_path = f"{MASTER_FOLDER}/{MASTER_NAME}"

    if unreal.EditorAssetLibrary.does_asset_exist(master_path):
        mat = unreal.load_asset(master_path)
        mat_lib.delete_all_material_expressions(mat)
    else:
        unreal.EditorAssetLibrary.make_directory(MASTER_FOLDER)
        mat = asset_tools.create_asset(
            MASTER_NAME,
            MASTER_FOLDER,
            unreal.Material,
            unreal.MaterialFactoryNew(),
        )

    # Default textures
    white_tex = unreal.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    default_normal = unreal.load_asset("/Engine/EngineMaterials/DefaultNormal")
    fluid_rt = unreal.load_asset(FLUID_RT_PATH) or white_tex
    macro_tex = unreal.load_asset(MACRO_NOISE_PATH) or white_tex

    # World-space XY coordinates (anti-tiling base for Voxel surfaces)
    world_pos = _make_expr(mat, unreal.MaterialExpressionWorldPosition, -1600, -100)
    wp_mask = _make_expr(mat, unreal.MaterialExpressionComponentMask, -1400, -100)
    wp_mask.set_editor_property("r", True)
    wp_mask.set_editor_property("g", True)
    _connect(world_pos, "", wp_mask, "")

    tiling_scale = _make_expr(mat, unreal.MaterialExpressionScalarParameter, -1400, 60)
    tiling_scale.set_editor_property("parameter_name", "TilingScale")
    tiling_scale.set_editor_property("default_value", 0.0035)

    uv_mult = _make_expr(mat, unreal.MaterialExpressionMultiply, -1200, -40)
    _connect(wp_mask, "", uv_mult, "A")
    _connect(tiling_scale, "", uv_mult, "B")

    # Macro-variation noise UV breakup (anti-tiling)
    macro_scale = _make_expr(mat, unreal.MaterialExpressionScalarParameter, -1400, 260)
    macro_scale.set_editor_property("parameter_name", "MacroTilingScale")
    macro_scale.set_editor_property("default_value", 0.00025)

    macro_uv = _make_expr(mat, unreal.MaterialExpressionMultiply, -1200, 200)
    _connect(wp_mask, "", macro_uv, "A")
    _connect(macro_scale, "", macro_uv, "B")

    macro_sample = _make_expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -980, 200)
    macro_sample.set_editor_property("parameter_name", "MacroNoiseMap")
    macro_sample.set_editor_property("texture", macro_tex)
    _connect(macro_uv, "", macro_sample, "UVs")

    macro_strength = _make_expr(mat, unreal.MaterialExpressionScalarParameter, -980, 420)
    macro_strength.set_editor_property("parameter_name", "MacroVariationStrength")
    macro_strength.set_editor_property("default_value", 0.28)

    # Parallax occlusion / BumpOffset driven by DisplacementMap
    disp_param = _make_expr(mat, unreal.MaterialExpressionTextureObjectParameter, -1200, -320)
    disp_param.set_editor_property("parameter_name", "DisplacementMap")
    disp_param.set_editor_property("texture", white_tex)

    disp_sample_uv = _make_expr(mat, unreal.MaterialExpressionTextureSample, -980, -320)
    _connect(disp_param, "", disp_sample_uv, "Tex")
    _connect(uv_mult, "", disp_sample_uv, "UVs")

    pom_height = _make_expr(mat, unreal.MaterialExpressionScalarParameter, -980, -140)
    pom_height.set_editor_property("parameter_name", "POMHeightRatio")
    pom_height.set_editor_property("default_value", 0.035)

    bump = _make_expr(mat, unreal.MaterialExpressionBumpOffset, -760, -220)
    bump.set_editor_property("reference_plane", 0.5)
    _connect(uv_mult, "", bump, "Coordinate")
    _connect(disp_sample_uv, "R", bump, "Height")
    _connect(pom_height, "", bump, "HeightRatioInput")

    # Albedo (sampled at POM-offset UV, modulated by macro variation)
    albedo = _make_expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -520, -340)
    albedo.set_editor_property("parameter_name", "AlbedoMap")
    albedo.set_editor_property("texture", white_tex)
    _connect(bump, "", albedo, "UVs")

    # Macro tint lerp: lerp(1.0, 0.72 + macro.r * 0.56, MacroVariationStrength)
    const_one = _make_expr(mat, unreal.MaterialExpressionConstant, -760, 120)
    const_one.set_editor_property("r", 1.0)
    macro_range = _make_expr(mat, unreal.MaterialExpressionLinearInterpolate, -760, 220)
    const_lo = _make_expr(mat, unreal.MaterialExpressionConstant, -980, 520)
    const_lo.set_editor_property("r", 0.65)
    const_hi = _make_expr(mat, unreal.MaterialExpressionConstant, -980, 600)
    const_hi.set_editor_property("r", 1.25)
    _connect(const_lo, "", macro_range, "A")
    _connect(const_hi, "", macro_range, "B")
    _connect(macro_sample, "R", macro_range, "Alpha")

    macro_factor = _make_expr(mat, unreal.MaterialExpressionLinearInterpolate, -520, 180)
    _connect(const_one, "", macro_factor, "A")
    _connect(macro_range, "", macro_factor, "B")
    _connect(macro_strength, "", macro_factor, "Alpha")

    albedo_macro = _make_expr(mat, unreal.MaterialExpressionMultiply, -280, -260)
    _connect(albedo, "RGB", albedo_macro, "A")
    _connect(macro_factor, "", albedo_macro, "B")

    # Fluid Ninja Live RT_VelocityDensity wetness overlay (world-scaled)
    fluid_scale = _make_expr(mat, unreal.MaterialExpressionScalarParameter, -980, 740)
    fluid_scale.set_editor_property("parameter_name", "FluidWorldScale")
    fluid_scale.set_editor_property("default_value", 0.0001)

    fluid_uv = _make_expr(mat, unreal.MaterialExpressionMultiply, -760, 680)
    _connect(wp_mask, "", fluid_uv, "A")
    _connect(fluid_scale, "", fluid_uv, "B")

    fluid_sample = _make_expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -520, 640)
    fluid_sample.set_editor_property("parameter_name", "FluidVelocityDensityMap")
    fluid_sample.set_editor_property("texture", fluid_rt)
    fluid_sample.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    _connect(fluid_uv, "", fluid_sample, "UVs")

    wet_strength = _make_expr(mat, unreal.MaterialExpressionScalarParameter, -520, 880)
    wet_strength.set_editor_property("parameter_name", "FluidWetnessStrength")
    wet_strength.set_editor_property("default_value", 0.75)

    wet_mask = _make_expr(mat, unreal.MaterialExpressionMultiply, -280, 640)
    _connect(fluid_sample, "B", wet_mask, "A")
    _connect(wet_strength, "", wet_mask, "B")

    # Combine Fluid Ninja Live wetness with Ultra Dynamic Weather (MPC)
    udw_mpc = unreal.load_asset(UDW_MPC_PATH)
    if udw_mpc:
        udw_wet = _make_expr(mat, unreal.MaterialExpressionCollectionParameter, -520, 1020)
        udw_wet.set_editor_property("collection", udw_mpc)
        udw_wet.set_editor_property("parameter_name", "Wet")

        udw_wet_str = _make_expr(mat, unreal.MaterialExpressionScalarParameter, -520, 1140)
        udw_wet_str.set_editor_property("parameter_name", "UDWWetnessStrength")
        udw_wet_str.set_editor_property("default_value", 1.0)

        udw_wet_scaled = _make_expr(mat, unreal.MaterialExpressionMultiply, -280, 1020)
        _connect(udw_wet, "", udw_wet_scaled, "A")
        _connect(udw_wet_str, "", udw_wet_scaled, "B")

        combined_wet = _make_expr(mat, unreal.MaterialExpressionMax, -200, 760)
        _connect(wet_mask, "", combined_wet, "A")
        _connect(udw_wet_scaled, "", combined_wet, "B")

        wet_clamp = _make_expr(mat, unreal.MaterialExpressionClamp, -60, 760)
        _connect(combined_wet, "", wet_clamp, "")

        # UDW Water Roughness
        wet_rough = _make_expr(mat, unreal.MaterialExpressionCollectionParameter, -120, 440)
        wet_rough.set_editor_property("collection", udw_mpc)
        wet_rough.set_editor_property("parameter_name", "Water Roughness")
    else:
        wet_clamp = _make_expr(mat, unreal.MaterialExpressionClamp, -120, 640)
        _connect(wet_mask, "", wet_clamp, "")
        wet_rough = _make_expr(mat, unreal.MaterialExpressionScalarParameter, -120, 440)
        wet_rough.set_editor_property("parameter_name", "FluidWetRoughness")
        wet_rough.set_editor_property("default_value", 0.12)

    # Wet albedo darkening
    wet_darken = _make_expr(mat, unreal.MaterialExpressionConstant, -280, -80)
    wet_darken.set_editor_property("r", 0.55)
    wet_albedo_dark = _make_expr(mat, unreal.MaterialExpressionMultiply, -120, -140)
    _connect(albedo_macro, "", wet_albedo_dark, "A")
    _connect(wet_darken, "", wet_albedo_dark, "B")

    wet_albedo = _make_expr(mat, unreal.MaterialExpressionLinearInterpolate, 80, -220)
    _connect(albedo_macro, "", wet_albedo, "A")
    _connect(wet_albedo_dark, "", wet_albedo, "B")
    _connect(wet_clamp, "", wet_albedo, "Alpha")

    # UDW Snow & Dust overlays on albedo + roughness
    final_albedo = wet_albedo
    rough_pre_snow = None
    if udw_mpc:
        udw_snow = _make_expr(mat, unreal.MaterialExpressionCollectionParameter, 80, -520)
        udw_snow.set_editor_property("collection", udw_mpc)
        udw_snow.set_editor_property("parameter_name", "Snowy")

        udw_snow_color = _make_expr(mat, unreal.MaterialExpressionCollectionParameter, 80, -400)
        udw_snow_color.set_editor_property("collection", udw_mpc)
        udw_snow_color.set_editor_property("parameter_name", "Snow Color")

        udw_snow_str = _make_expr(mat, unreal.MaterialExpressionScalarParameter, 80, -640)
        udw_snow_str.set_editor_property("parameter_name", "UDWSnowStrength")
        udw_snow_str.set_editor_property("default_value", 0.85)

        snow_mask_raw = _make_expr(mat, unreal.MaterialExpressionMultiply, 260, -520)
        _connect(udw_snow, "", snow_mask_raw, "A")
        _connect(udw_snow_str, "", snow_mask_raw, "B")

        snow_mask = _make_expr(mat, unreal.MaterialExpressionClamp, 400, -520)
        _connect(snow_mask_raw, "", snow_mask, "")

        # Dust overlay
        udw_dust = _make_expr(mat, unreal.MaterialExpressionCollectionParameter, 80, -820)
        udw_dust.set_editor_property("collection", udw_mpc)
        udw_dust.set_editor_property("parameter_name", "Dusty")

        udw_dust_color = _make_expr(mat, unreal.MaterialExpressionCollectionParameter, 80, -720)
        udw_dust_color.set_editor_property("collection", udw_mpc)
        udw_dust_color.set_editor_property("parameter_name", "Dust Color")

        udw_dust_str = _make_expr(mat, unreal.MaterialExpressionScalarParameter, 80, -940)
        udw_dust_str.set_editor_property("parameter_name", "UDWDustStrength")
        udw_dust_str.set_editor_property("default_value", 0.65)

        dust_mask_raw = _make_expr(mat, unreal.MaterialExpressionMultiply, 260, -820)
        _connect(udw_dust, "", dust_mask_raw, "A")
        _connect(udw_dust_str, "", dust_mask_raw, "B")

        dust_mask = _make_expr(mat, unreal.MaterialExpressionClamp, 400, -820)
        _connect(dust_mask_raw, "", dust_mask, "")

        dust_albedo = _make_expr(mat, unreal.MaterialExpressionLinearInterpolate, 280, -260)
        _connect(wet_albedo, "", dust_albedo, "A")
        _connect(_rgb(mat, udw_dust_color, 180, -720), "", dust_albedo, "B")
        _connect(dust_mask, "", dust_albedo, "Alpha")

        snow_albedo = _make_expr(mat, unreal.MaterialExpressionLinearInterpolate, 500, -260)
        _connect(dust_albedo, "", snow_albedo, "A")
        _connect(_rgb(mat, udw_snow_color, 180, -400), "", snow_albedo, "B")
        _connect(snow_mask, "", snow_albedo, "Alpha")

        final_albedo = snow_albedo
        rough_pre_snow = snow_mask

    # Normal (sampled at POM-offset UV)
    normal = _make_expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -520, -60)
    normal.set_editor_property("parameter_name", "NormalMap")
    normal.set_editor_property("texture", default_normal)
    normal.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    _connect(bump, "", normal, "UVs")

    # Roughness (sampled at POM-offset UV, lerped glossy when wet, powdery when snowy)
    rough = _make_expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -520, 380)
    rough.set_editor_property("parameter_name", "RoughnessMap")
    rough.set_editor_property("texture", white_tex)
    _connect(bump, "", rough, "UVs")

    wet_rough_lerp = _make_expr(mat, unreal.MaterialExpressionLinearInterpolate, 80, 340)
    _connect(rough, "R", wet_rough_lerp, "A")
    _connect(wet_rough, "", wet_rough_lerp, "B")
    _connect(wet_clamp, "", wet_rough_lerp, "Alpha")

    if rough_pre_snow is not None:
        snow_rough_const = _make_expr(mat, unreal.MaterialExpressionConstant, 220, 460)
        snow_rough_const.set_editor_property("r", 0.35)
        final_rough = _make_expr(mat, unreal.MaterialExpressionLinearInterpolate, 440, 340)
        _connect(wet_rough_lerp, "", final_rough, "A")
        _connect(snow_rough_const, "", final_rough, "B")
        _connect(rough_pre_snow, "", final_rough, "Alpha")
    else:
        final_rough = wet_rough_lerp

    # Dedicated Ambient Occlusion (AOMap modulated by AOStrength)
    ao = _make_expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, -280, 220)
    ao.set_editor_property("parameter_name", "AOMap")
    ao.set_editor_property("texture", white_tex)
    _connect(bump, "", ao, "UVs")

    ao_strength = _make_expr(mat, unreal.MaterialExpressionScalarParameter, -280, 420)
    ao_strength.set_editor_property("parameter_name", "AOStrength")
    ao_strength.set_editor_property("default_value", 1.0)

    final_ao = _make_expr(mat, unreal.MaterialExpressionLinearInterpolate, 80, 140)
    _connect(const_one, "", final_ao, "A")
    _connect(ao, "R", final_ao, "B")
    _connect(ao_strength, "", final_ao, "Alpha")

    # Wire outputs
    mat_lib.connect_material_property(final_albedo, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mat_lib.connect_material_property(normal, "RGB", unreal.MaterialProperty.MP_NORMAL)
    mat_lib.connect_material_property(final_rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mat_lib.connect_material_property(final_ao, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)

    # Recompile and save
    mat_lib.layout_material_expressions(mat)
    mat_lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def create_voxel_material_instances(master_mat):
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat_lib = unreal.MaterialEditingLibrary
    unreal.EditorAssetLibrary.make_directory(VOXEL_MI_FOLDER)
    created_mis = {}

    for spec in CORE_SURFACES:
        name = f"MI_Voxel_{spec['key']}"
        path = f"{VOXEL_MI_FOLDER}/{name}"
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            mi = unreal.load_asset(path)
        else:
            mi = asset_tools.create_asset(
                name,
                VOXEL_MI_FOLDER,
                unreal.MaterialInstanceConstant,
                unreal.MaterialInstanceConstantFactoryNew(),
            )
        mi.set_editor_property("parent", master_mat)

        for param, asset_path in (
            ("AlbedoMap", spec["albedo"]),
            ("NormalMap", spec["normal"]),
            ("RoughnessMap", spec["roughness"]),
            ("DisplacementMap", spec["displacement"]),
        ):
            if asset_path:
                tex = unreal.load_asset(asset_path)
                if tex:
                    mat_lib.set_material_instance_texture_parameter_value(mi, param, tex)

        mat_lib.set_material_instance_scalar_parameter_value(mi, "TilingScale", spec["tiling"])
        mat_lib.set_material_instance_scalar_parameter_value(mi, "POMHeightRatio", spec["pom_height"])
        mat_lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
        created_mis[spec["key"]] = mi

    return created_mis


def discover_voxel_classes():
    names = {}
    for attr in dir(unreal):
        if "Voxel" in attr and ("SurfaceType" in attr or "MegaMaterial" in attr or "SurfaceGraph" in attr):
            obj = getattr(unreal, attr, None)
            if isinstance(obj, type):
                names[attr] = obj
    return names


def create_voxel_surface_assets(created_mis):
    voxel_classes = discover_voxel_classes()
    report = {
        "discovered_voxel_classes": sorted(voxel_classes.keys()),
        "surface_types_created": [],
        "mega_material_created": None,
        "notes": [],
    }

    st_cls = voxel_classes.get("VoxelSurfaceTypeAsset")
    mm_cls = voxel_classes.get("VoxelMegaMaterial")
    if not st_cls:
        report["notes"].append("VoxelSurfaceTypeAsset class not exposed in Python; inspect discovered_voxel_classes.")
        return report

    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    unreal.EditorAssetLibrary.make_directory(VOXEL_ST_FOLDER)
    created_sts = []

    for key, mi in created_mis.items():
        st_name = f"VST_Env_{key}"
        st_path = f"{VOXEL_ST_FOLDER}/{st_name}"
        if unreal.EditorAssetLibrary.does_asset_exist(st_path):
            st = unreal.load_asset(st_path)
        else:
            st = asset_tools.create_asset(st_name, VOXEL_ST_FOLDER, st_cls, None)
        if st:
            for gprop in ("guid", "Guid"):
                try:
                    cur_guid = st.get_editor_property(gprop)
                    if not cur_guid or str(cur_guid) in ("00000000000000000000000000000000", ""):
                        st.set_editor_property(gprop, unreal.Guid.new_guid())
                    break
                except Exception:
                    pass
            for prop in ("material", "Material"):
                try:
                    st.set_editor_property(prop, mi)
                    break
                except Exception:
                    pass
            unreal.EditorAssetLibrary.save_loaded_asset(st)
            created_sts.append(st)
            report["surface_types_created"].append(st_path)

    if mm_cls:
        mm_name = "VMM_ColossusEnv"
        mm_path = f"{VOXEL_ROOT}/{mm_name}"
        if unreal.EditorAssetLibrary.does_asset_exist(mm_path):
            mm = unreal.load_asset(mm_path)
        else:
            mm = asset_tools.create_asset(mm_name, VOXEL_ROOT, mm_cls, None)
        if mm:
            for prop in ("surface_types", "SurfaceTypes"):
                try:
                    mm.set_editor_property(prop, created_sts)
                    break
                except Exception as exc:
                    report["notes"].append(f"Could not set {prop} on MegaMaterial: {exc}")
            unreal.EditorAssetLibrary.save_loaded_asset(mm)
            report["mega_material_created"] = mm_path

    return report


def inspect_udw_functions():
    udw_paths = [
        "/Game/UltraDynamicSky/Materials/Weather/Surface_Weather_Effects",
        "/Game/UltraDynamicSky/Materials/Weather/Dynamic_Landscape_Weather_Effects_V3",
        "/Game/UltraDynamicSky/Materials/Weather/UltraDynamicWeather_Parameters",
    ]
    out = {}
    for p in udw_paths:
        obj = unreal.load_asset(p)
        if not obj:
            out[p] = {"error": "not found"}
            continue
        info = {"class": obj.get_class().get_name()}
        if isinstance(obj, unreal.MaterialParameterCollection):
            info["scalar_params"] = [str(sp.get_editor_property("parameter_name")) for sp in obj.get_editor_property("scalar_parameters")]
            info["vector_params"] = [str(vp.get_editor_property("parameter_name")) for vp in obj.get_editor_property("vector_parameters")]
        out[p] = info
    return out


def run():
    master = build_master_material()
    mis = create_voxel_material_instances(master)
    voxel_report = create_voxel_surface_assets(mis)
    udw_report = inspect_udw_functions()

    report = {
        "master_material": f"{MASTER_FOLDER}/{MASTER_NAME}",
        "material_instances_created": [f"{VOXEL_MI_FOLDER}/MI_Voxel_{k}" for k in mis],
        "voxel": voxel_report,
        "udw_probe": udw_report,
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    unreal.log_warning(
        f"VoxelNinjaSurface: master={MASTER_NAME} | MIs={len(mis)} | "
        f"VSTs={len(voxel_report['surface_types_created'])} | "
        f"MM={voxel_report['mega_material_created']} | "
        f"classes={len(voxel_report['discovered_voxel_classes'])}"
    )


run()
