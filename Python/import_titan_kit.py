"""Imports the base-body modular titan kit and builds its part assets and library.

Reads SourceArt/Titans/_Kit/Base/kit_manifest.json (made by base_export.py). Run with the editor closed:
    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound
Safe to run again: meshes are reimported in place and data assets are refilled.
Set TITAN_ONLY=Scorpion,Ape to reimport the meshes of those body types only; data assets are always rebuilt.
"""

import json
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import limb_physics

KIT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt", "Titans", "_Kit", "Base")
ROOT = "/Game/ColossusRising/Titans"
DEST = ROOT + "/Base"
FAMILY = {
    "Torso": unreal.ColossusNodeFamily.TORSO,
    "Head": unreal.ColossusNodeFamily.HEAD,
    "Arm": unreal.ColossusNodeFamily.ARM,
    "Leg": unreal.ColossusNodeFamily.LEG,
    "TailBack": unreal.ColossusNodeFamily.TAIL_BACK,
    "Wing": unreal.ColossusNodeFamily.WING,
}
BUILD = {"Organic": unreal.ColossusConstruction.ORGANIC, "Mech": unreal.ColossusConstruction.MECH}

tools = unreal.AssetToolsHelpers.get_asset_tools()
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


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


def master_material():
    """Plain colour, metal or matte, with a glow for eyes."""
    mat = make("M_TitanBase", DEST + "/Shared", unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    colour = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -500, 0)
    fill(colour, parameter_name="Color", default_value=unreal.LinearColor(0.2, 0.2, 0.2, 1.0))
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -500, 250)
    fill(rough, parameter_name="Roughness", default_value=0.5)
    metal = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -500, 450)
    fill(metal, parameter_name="Metallic", default_value=0.0)
    glow = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -500, 350)
    fill(glow, parameter_name="Glow", default_value=0.0)
    light = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, 300)
    mel.connect_material_expressions(colour, "", light, "A")
    mel.connect_material_expressions(glow, "", light, "B")
    prop = unreal.MaterialProperty
    for node, target in ((colour, prop.MP_BASE_COLOR), (rough, prop.MP_ROUGHNESS), (metal, prop.MP_METALLIC), (light, prop.MP_EMISSIVE_COLOR)):
        if not mel.connect_material_property(node, "", target):
            raise RuntimeError("M_TitanBase: could not connect " + str(target))
    mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    mel.recompile_material(mat)
    assets.save_loaded_asset(mat)
    return mat


def colour_instances(body, colours, master):
    """One material per slot name, shared by every part of the body type. Mechs are metal, organics are not."""
    out = {}
    mech = body.startswith("Mech")
    for slot in ("Body", "Accent", "Eye"):
        instance = make("MI_%s_%s" % (body, slot), "%s/%s" % (DEST, body), unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(instance, master)
        red, green, blue = colours[slot.lower()]
        mel.set_material_instance_vector_parameter_value(instance, "Color", unreal.LinearColor(red, green, blue, 1.0))
        mel.set_material_instance_scalar_parameter_value(instance, "Glow", (6.0 if mech else 1.5) if slot == "Eye" else 0.0)
        mel.set_material_instance_scalar_parameter_value(instance, "Metallic", 1.0 if mech and slot != "Eye" else 0.0)
        mel.set_material_instance_scalar_parameter_value(instance, "Roughness", 0.36 if mech else 0.72)
        mel.update_material_instance(instance)
        assets.save_loaded_asset(instance)
        out[slot] = instance
    return out


def skeletal_options(skeleton):
    ui = unreal.FbxImportUI()
    fill(ui, import_mesh=True, import_as_skeletal=True, import_animations=False, import_materials=False, import_textures=False,
         create_physics_asset=True, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH, skeleton=skeleton)
    fill(ui.skeletal_mesh_import_data, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    return ui


def static_options():
    ui = unreal.FbxImportUI()
    fill(ui, import_mesh=True, import_as_skeletal=False, import_animations=False, import_materials=False, import_textures=False,
         mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH)
    fill(ui.static_mesh_import_data, combine_meshes=True, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    return ui


def slot_material(entry, colours):
    """Imported slots keep their Blender material name."""
    return colours[str(entry.get_editor_property("material_slot_name")).split("_")[0]]


def import_mesh(part, source, folder, side, refresh, colours):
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
    if static:
        for index, entry in enumerate(mesh.get_editor_property("static_materials")):
            mesh.set_material(index, slot_material(entry, colours))
    else:
        mesh.set_editor_property("materials", [
            unreal.SkeletalMaterial(slot_material(m, colours), m.get_editor_property("material_slot_name")) for m in mesh.get_editor_property("materials")])
        if part["family"] != "Torso":
            limb_physics.ensure(mesh)
        else:
            # A trunk never tumbles on its own, and the importer's unsaved body would dangle.
            mesh.set_editor_property("physics_asset", None)
    assets.save_loaded_asset(mesh)
    return mesh


def import_panels(part, source, folder, refresh, colours):
    """Armour panels are separate static meshes."""
    out = []
    for panel in part.get("panels", []):
        loaded = {}
        for side in part["sides"]:
            stem = "SM_%s_%s_%s" % (part["id"], panel["id"], side)
            path = folder + "/Panels/" + stem
            if refresh or not assets.does_asset_exist(path):
                run_import(os.path.join(source, stem + ".fbx"), folder + "/Panels", static_options())
            loaded[side] = unreal.load_asset(path)
            loaded[side].set_material(0, colours["Body"])
            assets.save_loaded_asset(loaded[side])
        entry = fill(unreal.ColossusPanelDef(), panel_id=panel["id"], bone=panel["bone"], mesh=loaded["L"], eject_direction=panel["eject"],
                     transform=unreal.Transform(panel["pos"], unreal.Rotator(), [1.0, 1.0, 1.0]))
        if "R" in loaded:
            entry.set_editor_property("mesh_right", loaded["R"])
        out.append(entry)
    return out


def socket_def(entry):
    pose = unreal.Transform(entry["pos"], unreal.Rotator(roll=0.0, pitch=entry["pitch"], yaw=entry["yaw"]), [1.0, 1.0, 1.0])
    return fill(unreal.ColossusSocketDef(), name=entry["name"], family=FAMILY[entry["family"]], bone=entry["bone"], pose=pose,
                radius_cm=entry["radius_cm"], right=entry["right"], arm_rest=entry.get("arm_rest", [0.32, 0.42, -0.55]))


def main():
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    with open(os.path.join(KIT, "kit_manifest.json"), encoding="utf-8") as handle:
        kit = json.load(handle)
    parts = kit["parts"]
    only = [name for name in os.environ.get("TITAN_ONLY", "").split(",") if name]

    master = master_material()
    colours = {body: colour_instances(body, values, master) for body, values in kit["colours"].items()}
    meshes = {}
    panels = {}
    for part in parts:
        body = part["body_type"]
        folder = "%s/%s" % (DEST, body)
        source = os.path.join(KIT, body)
        refresh = not only or body in only
        meshes[part["id"]] = [import_mesh(part, source, folder, side, refresh, colours[body]) for side in part.get("sides", [""])]
        panels[part["id"]] = import_panels(part, source, folder, refresh, colours[body])

    definitions = []
    for part in parts:
        if part.get("static"):
            continue
        asset = data_asset("DA_" + part["id"], "%s/%s" % (DEST, part["body_type"]), unreal.ColossusPartDefinition)
        fill(asset, part_id=part["id"], display_name=part.get("display", part["id"].replace("_", " ")), body_type=part["body_type"], family=FAMILY[part["family"]],
             construction=BUILD[part["construction"]], mesh=meshes[part["id"]][0], mass_kg=part["mass_kg"], local_co_g_cm=part["cog"],
             collar_radius_cm=part["collar_cm"], rest_height_cm=part["rest_cm"], sockets=[socket_def(s) for s in part["sockets"]],
             chain_bones=part["chain"], bend_profile=part["bend"], pole=part["pole"], stance_offset=part["stance"], stand_reach=part["reach"],
             ankle_height_cm=part["ankle_cm"], level_foot=part["level_foot"], curl_per_bone_degrees=part["curl"], flap_degrees=part["flap"],
             features=part.get("features", {}), ability=part.get("ability", "None"), facing_pitch_degrees=part.get("facing", 0.0), base_health=part.get("health", 0.0), base_stamina=part.get("stamina", 0.0),
             panels=panels[part["id"]], streamlining=part["streamlining"], **part["moves"])
        if len(meshes[part["id"]]) > 1:
            asset.set_editor_property("mesh_right", meshes[part["id"]][1])
        if part["family"] == "Torso":
            asset.set_editor_property("cap_mesh", meshes[part["body_type"] + "_Cap"][0])
        assets.save_loaded_asset(asset)
        definitions.append(asset)

    library = data_asset("DA_TitanLibrary", ROOT, unreal.ColossusPartLibrary)
    defaults = {}
    for body, recipe in {**kit["recipes"], **kit["mixes"]}.items():
        defaults[body] = fill(unreal.ColossusRecipe(), torso_id=recipe["torso"], attachments=[
            fill(unreal.ColossusAttachment(), socket=socket, part_id=part) for socket, part in recipe["parts"].items()])
    fill(library, parts=definitions, default_recipes=defaults)
    assets.save_loaded_asset(library)
    unreal.log("TITAN KIT: %d parts, %d default monsters" % (len(definitions), len(defaults)))
    for body, recipe in defaults.items():
        check = unreal.ColossusAssemblyResolver.resolve(recipe, library, unreal.ColossusEnvelopeLimits()).get_editor_property("validation")
        unreal.log("TITAN CHECK %s valid=%s mass=%.1ft %s" % (body, check.get_editor_property("is_valid"), check.get_editor_property("total_mass_kg") / 1000.0,
                                                           list(check.get_editor_property("hard_errors"))))


main()
