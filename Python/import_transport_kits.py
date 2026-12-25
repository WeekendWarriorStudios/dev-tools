"""Imports the transportation kits (trains, airport, road vehicles, motorcycles, ATVs) from the Blender library.

    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound
TRANSPORT_KITS sets the library folder. TRANSPORT_REFRESH=1 imports meshes again that are already there.
TRANSPORT_SHARD="0/4" takes every fourth mesh, to run four at once. The materials must be there already: run once without it first.
TRANSPORT_ONLY="/Vehicles/" then takes only folders that contain it.
Materials: transport_kit_materials.json holds the colours read out of the kits' .blend files, because Blender's
procedural materials do not travel through FBX. TrainKit_v2 also has baked textures, and those are used.
Left out on purpose: room-sized interiors and hand props (a titan is 12 m tall), loose vehicle components, skinned copies
of road vehicles, and the Covenant and Veyrion pieces, which belong to another setting.
"""

import glob
import json
import os

import unreal

KITS = os.environ.get("TRANSPORT_KITS", r"C:\Users\pruss\My Drive\BlenderAssets\TransportationKits")
REFRESH = os.environ.get("TRANSPORT_REFRESH") == "1"
SHARD = os.environ.get("TRANSPORT_SHARD")
ONLY = os.environ.get("TRANSPORT_ONLY", "")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/Game/ColossusRising/Kits"
SKIP_AIRPORT = {"Cabin", "Retail", "CheckIn", "Luggage", "BOH", "Interior", "Staff", "Security", "Seating", "Furniture", "Baggage"}
SKIP_TRAIN = {"Covenant", "Concourse", "Circulation"}
SOURCES = (
    ("Train", "TrainKit_v2/FBX", "TrainKit_manifest.json", lambda p: p["category"] not in SKIP_TRAIN and "Veyrion" not in p["name"]),
    ("Airport", "AirportKit/FBX", "AirportKit_manifest.json", lambda p: p["category"] not in SKIP_AIRPORT),
    ("Vehicles", "VehicleKit/FBX", "VehicleKit_manifest.json", lambda p: p["name"].endswith("_Static") or p["category"] == "Damage"),
    ("Motorcycles", "MotorCycleKit/FBX", "MotorcycleKit_manifest.json", lambda p: p["name"].endswith("_Static") or p["category"] == "Damage"),
    ("ATVs", "ATVKit/FBX", "ATVQuadKit_manifest.json", lambda p: p["name"].endswith("_Static") or p["category"] == "Damage"),
)

tools = unreal.AssetToolsHelpers.get_asset_tools()
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
prop = unreal.MaterialProperty


def fill(target, **values):
    for name, value in values.items():
        target.set_editor_property(name, value)
    return target


def make(name, folder, cls, factory):
    path = folder + "/" + name
    return unreal.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name, folder, cls, factory)


def scalar(mat, name, value, y):
    return fill(mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, y), parameter_name=name, default_value=value)


def wire(node, output, target):
    if not mel.connect_material_property(node, output, target):
        raise RuntimeError("could not connect " + str(target))


def master(name, glass=False, textured=False):
    mat = make(name, ROOT + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    colour = fill(mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, 0), parameter_name="Color",
                  default_value=unreal.LinearColor(0.5, 0.5, 0.5, 1.0))
    glow = scalar(mat, "Glow", 0.0, 500)
    light = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, 450)
    mel.connect_material_expressions(colour, "", light, "A")
    mel.connect_material_expressions(glow, "", light, "B")
    wire(light, "", prop.MP_EMISSIVE_COLOR)
    wire(scalar(mat, "Metallic", 0.0, 200), "", prop.MP_METALLIC)
    if textured:
        def sample(param, kind, default, y):
            return fill(mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -600, y), parameter_name=param,
                        sampler_type=kind, texture=unreal.load_asset(default))
        kind = unreal.MaterialSamplerType
        wire(sample("BaseColorMap", kind.SAMPLERTYPE_COLOR, "/Engine/EngineResources/DefaultTexture", 700), "RGB", prop.MP_BASE_COLOR)
        wire(sample("NormalMap", kind.SAMPLERTYPE_NORMAL, "/Engine/EngineMaterials/DefaultNormal", 950), "RGB", prop.MP_NORMAL)
        packed = sample("PackedMap", kind.SAMPLERTYPE_MASKS, TEX["mask"], 1200)
        wire(packed, "R", prop.MP_ROUGHNESS)
        wire(packed, "G", prop.MP_AMBIENT_OCCLUSION)
    else:
        wire(colour, "", prop.MP_BASE_COLOR)
        wire(scalar(mat, "Roughness", 0.5, 300), "", prop.MP_ROUGHNESS)
    if glass:
        fill(mat, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE)
        wire(scalar(mat, "Opacity", 0.4, 600), "", prop.MP_OPACITY)
    mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_GEOMETRY_COLLECTIONS)  # Every piece is broken into one.
    mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_SPLINE_MESH)
    mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    if not glass:
        mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_NANITE)
    mel.recompile_material(mat)
    assets.save_loaded_asset(mat)
    return mat


TEX = {}


def import_textures(names):
    """The baked TrainKit_v2 sets, held to 1024 px."""
    folder = ROOT + "/Train/Textures"
    tasks = []
    for name in names:
        for part in ("BC", "N", "RAH"):
            path = "%s/T_TK_%s_%s" % (folder, name, part)
            if not assets.does_asset_exist(path):
                tasks.append(fill(unreal.AssetImportTask(), filename=os.path.join(KITS, "TrainKit_v2", "Textures", "T_TK_%s_%s.png" % (name, part)),
                                  destination_path=folder, automated=True, replace_existing=True, save=False))
    if tasks:
        tools.import_asset_tasks(tasks)
    comp = unreal.TextureCompressionSettings
    for name in names:
        for part in ("BC", "N", "RAH"):
            tex = unreal.load_asset("%s/T_TK_%s_%s" % (folder, name, part))
            if not tex:
                raise RuntimeError("texture missing: %s_%s" % (name, part))
            wanted = {"BC": comp.TC_DEFAULT, "N": comp.TC_NORMALMAP, "RAH": comp.TC_MASKS}[part]
            if tex.get_editor_property("compression_settings") != wanted or tex.get_editor_property("max_texture_size") != 1024:
                # Blender writes normals the OpenGL way up.
                fill(tex, compression_settings=wanted, srgb=part == "BC", max_texture_size=1024, flip_green_channel=part == "N")
                assets.save_loaded_asset(tex)
            TEX[(name, part)] = tex
    first = sorted(names)[0]
    TEX["mask"] = "%s/T_TK_%s_RAH" % (folder, first)


def build_materials(slots):
    with open(os.path.join(HERE, "transport_kit_materials.json"), encoding="utf-8") as handle:
        look = json.load(handle)
    textured = {s[5:] for s in slots if s.startswith("M_TK_") and os.path.exists(os.path.join(KITS, "TrainKit_v2", "Textures", "T_TK_%s_BC.png" % s[5:]))
                and look[s]["alpha"] > 0.9 and look[s]["trans"] < 0.1}
    import_textures(textured)
    plain, glass, mapped = master("M_Kit"), master("M_KitGlass", glass=True), master("M_KitTextured", textured=True)
    out = {}
    for slot in sorted(slots):
        info = look.get(slot)
        if not info:
            raise RuntimeError("no colour for " + slot)
        clear = info["alpha"] < 0.9 or info["trans"] > 0.1
        has_maps = slot.startswith("M_TK_") and slot[5:] in textured
        inst = make("MI_" + slot[2:], ROOT + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(inst, glass if clear else mapped if has_maps else plain)
        lit = info["glow"] > 0.0
        rgb = info["emit"] if lit else info["color"]
        mel.set_material_instance_vector_parameter_value(inst, "Color", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
        mel.set_material_instance_scalar_parameter_value(inst, "Metallic", info["metal"])
        mel.set_material_instance_scalar_parameter_value(inst, "Glow", min(info["glow"], 12.0))
        if clear:
            mel.set_material_instance_scalar_parameter_value(inst, "Opacity", max(0.3, info["alpha"] if info["trans"] < 0.1 else 0.35))
        if has_maps:
            for param, part in (("BaseColorMap", "BC"), ("NormalMap", "N"), ("PackedMap", "RAH")):
                mel.set_material_instance_texture_parameter_value(inst, param, TEX[(slot[5:], part)])
        else:
            mel.set_material_instance_scalar_parameter_value(inst, "Roughness", info["rough"])
        mel.update_material_instance(inst)
        assets.save_loaded_asset(inst)
        out[slot] = (inst, clear)
    return out


def options(skeletal, nanite, metres):
    ui = unreal.FbxImportUI()
    kind = unreal.FBXImportType.FBXIT_SKELETAL_MESH if skeletal else unreal.FBXImportType.FBXIT_STATIC_MESH
    fill(ui, import_mesh=True, import_as_skeletal=skeletal, import_animations=False, import_materials=False, import_textures=False,
         create_physics_asset=skeletal, mesh_type_to_import=kind, automated_import_should_detect_type=False)
    if not skeletal:
        # The train kit is written in metres; the others already come in at the right size.
        fill(ui.static_mesh_import_data, convert_scene_unit=metres)
        fill(ui.static_mesh_import_data, combine_meshes=True, auto_generate_collision=True, build_nanite=nanite,
             normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    return ui


def slot_key(entry, materials, mats):
    name = str(entry.get_editor_property("material_slot_name"))
    if name in materials:
        return name
    base = name.rsplit("_", 1)[0]  # Unreal numbers a repeated name.
    if base in materials:
        return base
    # Vehicle bodies carry the plain paint slot. The manifest knows the colour.
    return next((m for m in list(mats) + sorted(materials) if m.startswith(name + "_") and m in materials), None)


def import_mesh(source, folder, name, skeletal, materials, mats):
    clear = any("Glass" in m for m in mats)
    path = folder + "/" + name
    wanted = unreal.SkeletalMesh if skeletal else unreal.StaticMesh
    if assets.does_asset_exist(path) and not isinstance(unreal.load_asset(path), wanted):
        assets.delete_asset(path)  # An earlier run took the kind from the file instead of from here.
    if REFRESH or not assets.does_asset_exist(path):
        tools.import_asset_tasks([fill(unreal.AssetImportTask(), filename=source, destination_path=folder, destination_name=name, automated=True,
                                       replace_existing=True, save=False, options=options(skeletal, not clear, "/Train/" in folder))])
    mesh = unreal.load_asset(path)
    if not isinstance(mesh, wanted):
        return "import failed"
    unknown = []
    if skeletal:
        slots = mesh.get_editor_property("materials")
        keys = [slot_key(s, materials, mats) for s in slots]
        mesh.set_editor_property("materials", [unreal.SkeletalMaterial(materials[k][0], s.get_editor_property("material_slot_name")) if k else s
                                               for s, k in zip(slots, keys)])
        assets.save_loaded_asset(mesh.get_editor_property("skeleton"))
    else:
        keys = [slot_key(s, materials, mats) for s in mesh.get_editor_property("static_materials")]
        for index, key in enumerate(keys):
            if key:
                mesh.set_material(index, materials[key][0])
    unknown = [i for i, k in enumerate(keys) if not k]
    assets.save_loaded_asset(mesh)
    return "slots without a material: %s" % unknown if unknown else None


def main():
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    jobs, slots = [], set()
    for kit, base, manifest, wanted in SOURCES:
        root = os.path.join(KITS, *base.split("/"))
        files = {os.path.splitext(os.path.basename(f))[0]: f for f in glob.glob(os.path.join(glob.escape(root), "**", "*.fbx"), recursive=True)}
        with open(os.path.join(root, manifest), encoding="utf-8") as handle:
            data = json.load(handle)
        for piece in data["pieces"] + data.get("extra_pieces", []):
            if not wanted(piece):
                continue
            name = piece["name"]
            if name not in files:
                unreal.log_warning("TRANSPORT no file for " + name)
                continue
            folder = "%s/%s/%s" % (ROOT, kit, piece["category"].replace("/Static", "").replace("Vehicles/", ""))
            mats = piece.get("materials") or next((p["materials"] for p in data["pieces"] if name == p["name"].replace("SK_", "SM_") + "_Static"), [])
            slots.update(mats)
            if name.startswith("SK_"):
                if piece["category"] == "Aircraft":
                    jobs.append((files[name], folder, name, True, mats))
                jobs.append((files[name], folder, "SM_" + name[3:], False, mats))
            else:
                jobs.append((files[name], folder, name, False, mats))
    if SHARD:
        materials = {slot: (unreal.load_asset(ROOT + "/Materials/MI_" + slot[2:]), False) for slot in slots}
        if not all(m for m, _ in materials.values()):
            raise RuntimeError("materials are missing: run once without TRANSPORT_SHARD")
        first, step = (int(x) for x in SHARD.split("/"))
        jobs = [j for j in jobs if ONLY in j[1]][first::step]
    else:
        materials = build_materials(slots)
    unreal.log("TRANSPORT %d materials, %d meshes to do" % (len(materials), len(jobs)))
    bad = 0
    for index, (source, folder, name, skeletal, mats) in enumerate(jobs):
        problem = import_mesh(source, folder, name, skeletal, materials, mats)
        if problem:
            bad += 1
            unreal.log_error("TRANSPORT %s: %s" % (name, problem))
        if index % 50 == 49:
            unreal.log("TRANSPORT %d of %d" % (index + 1, len(jobs)))
            unreal.SystemLibrary.collect_garbage()
    unreal.log("TRANSPORT done: %d meshes, %d with problems" % (len(jobs), bad))


if not os.environ.get("KITS_AS_MODULE"):
    main()
