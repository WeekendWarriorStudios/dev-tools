"""Imports the modular titan kit and builds its part assets, limb-rule table and library.

Reads SourceArt/Titans/_Kit/Export/kit_manifest.json and SourceArt/Titans/_Kit/recipes.json. Run with the editor closed:
    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound
Safe to run again: meshes and textures are reimported in place and data assets are refilled.
Set TITAN_ONLY=Scorpion,Ape to reimport the art of those body types only; data assets are always rebuilt.
"""

import json
import os

import unreal

KIT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt", "Titans", "_Kit")
DEST = "/Game/ColossusRising/Titans"
FAMILY = {
    "Torso": unreal.ColossusNodeFamily.TORSO,
    "Head": unreal.ColossusNodeFamily.HEAD,
    "Arm": unreal.ColossusNodeFamily.ARM,
    "Leg": unreal.ColossusNodeFamily.LEG,
    "TailBack": unreal.ColossusNodeFamily.TAIL_BACK,
}
BUILD = {"Organic": unreal.ColossusConstruction.ORGANIC, "Mech": unreal.ColossusConstruction.MECH}

tools = unreal.AssetToolsHelpers.get_asset_tools()
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


master_ready = False


def fill(target, **values):
    for name, value in values.items():
        target.set_editor_property(name, value)
    return target


def run_import(filename, folder, options=None):
    task = fill(unreal.AssetImportTask(), filename=filename, destination_path=folder, automated=True, replace_existing=True, save=True)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    path = folder + "/" + os.path.splitext(os.path.basename(filename))[0]
    asset = unreal.load_asset(path)
    if not asset:
        raise RuntimeError("Import failed: " + filename)
    return asset


def make(name, folder, cls, factory):
    path = folder + "/" + name
    return unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name, folder, cls, factory)


def data_asset(name, folder, cls):
    return make(name, folder, cls, fill(unreal.DataAssetFactory(), data_asset_class=cls))


def master_material(textures=None):
    """Built from a real part's maps: a default texture of the wrong compression type stops the material compiling."""
    path = DEST + "/Shared/M_Titan"
    if not textures:
        return unreal.load_asset(path)
    mat = make("M_Titan", DEST + "/Shared", unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    samplers = {
        "D": unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,
        "N": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,
        "ORM": unreal.MaterialSamplerType.SAMPLERTYPE_MASKS,
    }
    nodes = {}
    for row, (name, sampler) in enumerate(samplers.items()):
        node = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -500, row * 300)
        fill(node, parameter_name=name, texture=textures[name], sampler_type=sampler)
        nodes[name] = node
    prop = unreal.MaterialProperty
    links = [("D", "RGB", prop.MP_BASE_COLOR), ("N", "RGB", prop.MP_NORMAL), ("ORM", "R", prop.MP_AMBIENT_OCCLUSION),
             ("ORM", "G", prop.MP_ROUGHNESS), ("ORM", "B", prop.MP_METALLIC)]
    for name, output, target in links:
        if not mel.connect_material_property(nodes[name], output, target):
            raise RuntimeError("M_Titan: could not connect " + name)
    mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    mel.recompile_material(mat)
    assets.save_loaded_asset(mat)
    return mat


def setae_material():
    path = DEST + "/Shared/M_TitanSetae"
    if assets.does_asset_exist(path):
        return unreal.load_asset(path)
    mat = tools.create_asset("M_TitanSetae", DEST + "/Shared", unreal.Material, unreal.MaterialFactoryNew())
    colour = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    colour.set_editor_property("constant", unreal.LinearColor(0.10, 0.032, 0.012, 1.0))
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 200)
    rough.set_editor_property("r", 0.38)
    mel.connect_material_property(colour, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    mel.recompile_material(mat)
    assets.save_loaded_asset(mat)
    return mat


def textures_and_instance(part, folder, source, refresh):
    name = part["id"]
    loaded = {}
    for filename in part["textures"]:
        key = filename[:-4].rsplit("_", 1)[1]
        path = folder + "/" + filename[:-4]
        if refresh or not assets.does_asset_exist(path):
            texture = run_import(os.path.join(source, filename), folder)
            compression = {"D": unreal.TextureCompressionSettings.TC_DEFAULT, "N": unreal.TextureCompressionSettings.TC_NORMALMAP, "ORM": unreal.TextureCompressionSettings.TC_MASKS}[key]
            fill(texture, compression_settings=compression, srgb=key == "D")
            assets.save_loaded_asset(texture)
        loaded[key] = unreal.load_asset(path)
    global master_ready
    if not master_ready:
        master_material(loaded)
        master_ready = True
    instance = make("MI_" + name, folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(instance, master_material())
    for key, texture in loaded.items():
        mel.set_material_instance_texture_parameter_value(instance, key, texture)
    mel.update_material_instance(instance)
    assets.save_loaded_asset(instance)
    return instance


def skeletal_options(skeleton):
    ui = unreal.FbxImportUI()
    fill(ui, import_mesh=True, import_as_skeletal=True, import_animations=False, import_materials=False, import_textures=False,
         create_physics_asset=True, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH, skeleton=skeleton)
    fill(ui.skeletal_mesh_import_data, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS)
    return ui


def static_options():
    ui = unreal.FbxImportUI()
    fill(ui, import_mesh=True, import_as_skeletal=False, import_animations=False, import_materials=False, import_textures=False,
         mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH)
    fill(ui.static_mesh_import_data, combine_meshes=True, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS)
    return ui


def import_mesh(part, source, folder, side, refresh, instance):
    static = part.get("static", False)
    stem = ("SM_" + part["id"]) if static else "SK_%s_%s" % (part["id"], side)
    path = folder + "/" + stem
    if refresh or not assets.does_asset_exist(path):
        if static:
            mesh = run_import(os.path.join(source, stem + ".fbx"), folder, static_options())
        else:
            shared = DEST + "/Shared/SKEL_" + part["skeleton"]
            skeleton = unreal.load_asset(shared) if assets.does_asset_exist(shared) else None
            mesh = run_import(os.path.join(source, stem + ".fbx"), folder, skeletal_options(skeleton))
            if not skeleton:
                created = mesh.get_editor_property("skeleton")
                assets.rename_loaded_asset(created, shared)
                assets.save_asset(shared)
    mesh = unreal.load_asset(path)
    slots = [instance, setae_material()]
    if static:
        for index in range(len(mesh.get_editor_property("static_materials"))):
            mesh.set_material(index, slots[min(index, 1)])
    else:
        materials = mesh.get_editor_property("materials")
        mesh.set_editor_property("materials", [
            unreal.SkeletalMaterial(slots[min(i, 1)], m.get_editor_property("material_slot_name")) for i, m in enumerate(materials)])
    assets.save_loaded_asset(mesh)
    return mesh


def socket_def(entry):
    def pose(pitch):
        return unreal.Transform(entry["pos"], unreal.Rotator(roll=0.0, pitch=pitch, yaw=entry["yaw"]), [1.0, 1.0, 1.0])
    return fill(unreal.ColossusSocketDef(), name=entry["name"], family=FAMILY[entry["family"]], bone=entry["bone"], arm_pose=pose(entry["pitch"]),
                leg_pose=pose(entry["leg_pitch"]), radius_cm=entry["radius_cm"], right=entry["right"])


def main():
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    with open(os.path.join(KIT, "Export", "kit_manifest.json"), encoding="utf-8") as handle:
        parts = json.load(handle)["parts"]
    with open(os.path.join(KIT, "recipes.json"), encoding="utf-8") as handle:
        recipes = json.load(handle)
    only = [name for name in os.environ.get("TITAN_ONLY", "").split(",") if name]

    meshes = {}
    for part in parts:
        folder = "%s/%s" % (DEST, part["body_type"])
        source = os.path.join(KIT, "Export", part["id"])
        refresh = not only or part["body_type"] in only
        instance = textures_and_instance(part, folder, source, refresh)
        sides = [""] if part.get("static") else (["L", "R"] if part["family"] in ("Arm", "Leg") else ["L"])
        meshes[part["id"]] = [import_mesh(part, source, folder, side, refresh, instance) for side in sides]

    definitions = []
    for part in parts:
        if part.get("static"):
            continue
        asset = data_asset("DA_" + part["id"], "%s/%s" % (DEST, part["body_type"]), unreal.ColossusPartDefinition)
        fill(asset, part_id=part["id"], display_name=part["id"].replace("_", " "), body_type=part["body_type"], family=FAMILY[part["family"]],
             construction=BUILD[part["construction"]], mesh=meshes[part["id"]][0], mass_kg=part["mass_kg"], local_co_g_cm=part["cog"],
             collar_radius_cm=part["collar_cm"], rest_height_cm=part["rest_cm"], sockets=[socket_def(s) for s in part["sockets"]],
             chain_bones=part["chain"], bend_profile=part["bend"], pole=part["pole"], stance_offset=part["stance"], stand_reach=part["reach"],
             ankle_height_cm=part["ankle_cm"], level_foot=part["level_foot"], curl_per_bone_degrees=part["curl"])
        if len(meshes[part["id"]]) > 1:
            asset.set_editor_property("mesh_right", meshes[part["id"]][1])
        if part["family"] == "Torso":
            for suffix, prop in (("Skirt", "skirt_mesh"), ("Cap", "cap_mesh")):
                name = part["id"].replace("Torso", suffix)
                if name in meshes:
                    asset.set_editor_property(prop, meshes[name][0])
        assets.save_loaded_asset(asset)
        definitions.append(asset)

    table = make("DT_TitanLimbRules", DEST, unreal.DataTable, fill(unreal.DataTableFactory(), struct=unreal.ColossusLimbRule.static_struct()))
    rows = [{"Name": "Legs_%d_%d" % (a, b), "MinLegs": a, "MaxLegs": b, "MaxArms": arms} for a, b, arms in ((0, 0, 8), (1, 2, 4), (3, 4, 4), (5, 6, 2), (7, 8, 0))]
    if not unreal.DataTableFunctionLibrary.get_data_table_row_names(table):
        unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(table, json.dumps(rows))
    assets.save_loaded_asset(table)

    library = data_asset("DA_TitanLibrary", DEST, unreal.ColossusPartLibrary)
    known = {part["id"] for part in parts}
    defaults = {}
    for body, recipe in recipes.items():
        if recipe["torso"] not in known or any(p not in known for p in recipe["parts"].values()):
            unreal.log_warning("Skipping the %s recipe: some of its parts have not been made yet." % body)
            continue
        defaults[body] = fill(unreal.ColossusRecipe(), torso_id=recipe["torso"], attachments=[
            fill(unreal.ColossusAttachment(), socket=socket, part_id=part) for socket, part in recipe["parts"].items()])
    fill(library, parts=definitions, default_recipes=defaults, limb_rules=table)
    assets.save_loaded_asset(library)
    unreal.log("TITAN KIT: %d parts, %d default monsters" % (len(definitions), len(defaults)))
    for body, recipe in defaults.items():
        check = unreal.ColossusAssemblyResolver.resolve(recipe, library, unreal.ColossusEnvelopeLimits()).get_editor_property("validation")
        unreal.log("TITAN CHECK %s valid=%s mass=%.1ft %s" % (body, check.get_editor_property("is_valid"), check.get_editor_property("total_mass_kg") / 1000.0,
                                                           list(check.get_editor_property("hard_errors"))))


main()
