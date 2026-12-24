"""Makes the two materials that show poison and bleeding on monsters. Run with the editor closed:
    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound
Safe to run again. UColossusStatusLookComponent drives the parameters.
"""

import unreal

FOLDER = "/Game/ColossusRising/Titans/Simple/Shared"
mel = unreal.MaterialEditingLibrary
assets = unreal.EditorAssetLibrary
prop = unreal.MaterialProperty


def start(name):
    path = FOLDER + "/" + name
    mat = unreal.load_asset(path) if assets.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, FOLDER, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    return mat


def node(mat, cls, **values):
    made = mel.create_material_expression(mat, cls, -400, 0)
    for key, value in values.items():
        made.set_editor_property(key, value)
    return made


def join(source, target, pin):
    if not mel.connect_material_expressions(source, "", target, pin):
        raise RuntimeError("Could not connect " + pin)


def finish(mat, usage, outputs):
    for source, target in outputs:
        if not mel.connect_material_property(source, "", target):
            raise RuntimeError("Could not connect " + str(target))
    mel.set_base_material_usage(mat, usage)
    mel.recompile_material(mat)
    if not assets.save_loaded_asset(mat):
        raise RuntimeError("Could not save " + mat.get_name())


# A see-through layer over the whole monster, strongest at its edges.
glow = start("M_StatusGlow")
glow.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
colour = node(glow, unreal.MaterialExpressionVectorParameter, parameter_name="Color", default_value=unreal.LinearColor(0, 0, 0, 1))
strength = node(glow, unreal.MaterialExpressionScalarParameter, parameter_name="Strength", default_value=0.0)
edge = node(glow, unreal.MaterialExpressionFresnel, exponent=2.0, base_reflect_fraction=0.3)
opacity = node(glow, unreal.MaterialExpressionMultiply)
join(edge, opacity, "A")
join(strength, opacity, "B")
finish(glow, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH, ((colour, prop.MP_EMISSIVE_COLOR), (opacity, prop.MP_OPACITY)))

drop = start("M_StatusDrop")
colour = node(drop, unreal.MaterialExpressionVectorParameter, parameter_name="Color", default_value=unreal.LinearColor(1, 1, 1, 1))
finish(drop, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES, ((colour, prop.MP_EMISSIVE_COLOR),))
unreal.log("STATUS MATERIALS done")
