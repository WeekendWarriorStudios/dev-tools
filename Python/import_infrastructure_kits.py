"""Imports the Port, Nuclear and Damage kits from the Blender library, then break_kits.py makes them destructible.

    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound
INFRA_KITS sets the library folder. TRANSPORT_SHARD="0/4" and TRANSPORT_REFRESH=1 work as in import_transport_kits.py.
Colours: the Port and Damage kits list theirs in their Blender scripts. The Nuclear kit has no such list, so its
colours follow the material names. Port liveries are vertex colours, which M_KitLivery multiplies in.
Left out: fracture chunks, field and collision proxies (the engine breaks the meshes itself), overlays and skinned pieces.
"""

import ast
import glob
import json
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["KITS_AS_MODULE"] = "1"
import import_transport_kits as kits

INFRA = os.environ.get("INFRA_KITS", r"C:\Users\pruss\My Drive\BlenderAssets\InfrustructureKits")
SKIP_DAMAGE = {"FractureChunks", "FieldProxies", "CollisionProxies", "Overlays", "SkeletalDamage"}
SOURCES = (
    ("Port", "PortKit/FBX", "manifest_asbuilt.json", set()),
    ("Nuclear", "PowerKit/NuclearKit/FBX", "NuclearKit_manifest.json", set()),
    ("Damage", "DamageKit/FBX", "DamageKit_asbuilt_manifest.json", SKIP_DAMAGE),
)
# The first word found in a Nuclear material's name decides: colour, roughness, metalness, opacity, glow.
NAMED = (
    ("Glass_Tinted", (0.10, 0.16, 0.18), 0.05, 0.0, 0.35, 0.0), ("Glass", (0.55, 0.70, 0.75), 0.05, 0.0, 0.3, 0.0),
    ("Cherenkov", (0.05, 0.45, 1.0), 0.3, 0.0, 1.0, 6.0), ("Sodium", (1.0, 0.55, 0.15), 0.5, 0.0, 1.0, 8.0),
    ("Fluorescent", (0.85, 0.92, 1.0), 0.5, 0.0, 1.0, 6.0), ("AlarmRed", (1.0, 0.04, 0.02), 0.4, 0.0, 1.0, 5.0),
    ("StatusAmber", (1.0, 0.5, 0.02), 0.4, 0.0, 1.0, 4.0), ("StatusGreen", (0.05, 0.9, 0.15), 0.4, 0.0, 1.0, 4.0),
    ("Screen", (0.05, 0.25, 0.3), 0.2, 0.0, 1.0, 1.5), ("Annunciator", (0.55, 0.5, 0.35), 0.5, 0.0, 1.0, 0.0),
    ("Water", (0.02, 0.12, 0.16), 0.05, 0.0, 0.6, 0.0), ("Containment", (0.52, 0.50, 0.45), 0.9, 0.0, 1.0, 0.0),
    ("CoolingTower", (0.45, 0.44, 0.41), 0.9, 0.0, 1.0, 0.0), ("Weathered", (0.30, 0.29, 0.26), 0.95, 0.0, 1.0, 0.0),
    ("Concrete", (0.40, 0.39, 0.37), 0.9, 0.0, 1.0, 0.0), ("Precast", (0.55, 0.52, 0.46), 0.9, 0.0, 1.0, 0.0),
    ("Brick", (0.45, 0.30, 0.18), 0.9, 0.0, 1.0, 0.0), ("Gravel", (0.22, 0.21, 0.19), 1.0, 0.0, 1.0, 0.0),
    ("Riprap", (0.42, 0.40, 0.32), 1.0, 0.0, 1.0, 0.0), ("Sealant", (0.05, 0.05, 0.05), 0.8, 0.0, 1.0, 0.0),
    ("Copper", (0.72, 0.36, 0.18), 0.35, 1.0, 1.0, 0.0), ("Ceramic", (0.35, 0.16, 0.08), 0.2, 0.0, 1.0, 0.0),
    ("Rust", (0.28, 0.10, 0.04), 0.8, 0.5, 1.0, 0.0), ("Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 1.0, 0.0),
    ("Galvanized", (0.50, 0.52, 0.55), 0.4, 0.9, 1.0, 0.0), ("AluJacket", (0.70, 0.71, 0.72), 0.3, 1.0, 1.0, 0.0),
    ("Reflective", (0.75, 0.76, 0.78), 0.2, 1.0, 1.0, 0.0), ("ChainLink", (0.40, 0.42, 0.44), 0.45, 0.9, 1.0, 0.0),
    ("Grating", (0.22, 0.23, 0.25), 0.5, 0.8, 1.0, 0.0), ("Steel_Black", (0.03, 0.03, 0.035), 0.5, 0.7, 1.0, 0.0),
    ("Siding_Slate", (0.16, 0.20, 0.24), 0.55, 0.4, 1.0, 0.0), ("Siding_Tan", (0.50, 0.42, 0.28), 0.55, 0.4, 1.0, 0.0),
    ("DoorGrey", (0.22, 0.24, 0.26), 0.5, 0.0, 1.0, 0.0), ("GeneratorBlue", (0.03, 0.14, 0.40), 0.4, 0.2, 1.0, 0.0),
    ("InteriorWhite", (0.72, 0.71, 0.67), 0.7, 0.0, 1.0, 0.0), ("White", (0.80, 0.80, 0.78), 0.5, 0.0, 1.0, 0.0),
    ("PipeGreen", (0.05, 0.28, 0.10), 0.45, 0.2, 1.0, 0.0), ("RadMagenta", (0.55, 0.02, 0.35), 0.45, 0.0, 1.0, 0.0),
    ("SafetyRed", (0.55, 0.03, 0.02), 0.45, 0.0, 1.0, 0.0), ("SafetyYellow", (0.90, 0.62, 0.02), 0.45, 0.0, 1.0, 0.0),
    ("SignBlue", (0.02, 0.09, 0.38), 0.4, 0.0, 1.0, 0.0), ("StructuralGrey", (0.28, 0.30, 0.32), 0.5, 0.3, 1.0, 0.0),
    ("TransformerGrey", (0.34, 0.37, 0.36), 0.45, 0.3, 1.0, 0.0), ("Seafoam", (0.22, 0.45, 0.38), 0.35, 0.3, 1.0, 0.0),
    ("ContainmentTent", (0.85, 0.65, 0.05), 0.4, 0.0, 0.7, 0.0), ("Carpet", (0.08, 0.10, 0.14), 1.0, 0.0, 1.0, 0.0),
    ("EpoxyGreen", (0.07, 0.22, 0.12), 0.2, 0.0, 1.0, 0.0), ("VinylTile", (0.45, 0.43, 0.38), 0.35, 0.0, 1.0, 0.0),
    ("Roof", (0.09, 0.09, 0.09), 0.85, 0.0, 1.0, 0.0), ("Board", (0.55, 0.53, 0.48), 0.85, 0.0, 1.0, 0.0),
    ("Rubber", (0.015, 0.015, 0.015), 0.85, 0.0, 1.0, 0.0), ("Wood", (0.38, 0.23, 0.11), 0.8, 0.0, 1.0, 0.0),
)


def literal(path, name):
    """A dictionary written out in one of the kit's scripts, read without running the script."""
    with open(path, encoding="utf-8") as handle:
        for node in ast.parse(handle.read()).body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == name:
                return ast.literal_eval(node.value)
    raise RuntimeError(name + " is not in " + path)


def looks(slots):
    port = literal(os.path.join(INFRA, "PortKit", "pk_core.py"), "MAT_DEFS")
    liveries = literal(os.path.join(INFRA, "PortKit", "pk_core.py"), "LIVERY_MATS")
    damage = literal(os.path.join(INFRA, "DamageKit", "dm_core.py"), "MATERIALS")
    out = {}
    for slot in slots:
        short = slot[5:]
        if slot.startswith("M_PK_") and short in port:
            one, two, rough, metal = port[short][:4]
            colour = [0.5 * (a + b) for a, b in zip(one, two)]
            if short in liveries:
                colour = [1.0, 1.0, 1.0]  # The vertex colour carries the livery.
            out[slot] = (colour, rough, metal, 0.3 if "Glass" in short else 1.0, 0.0, short in liveries)
        elif slot.startswith("M_DM_") and short in damage:
            colour, metal, rough, alpha, glow = damage[short]
            out[slot] = (list(colour), rough, metal, alpha, 0.0, False)
            if glow:
                out[slot] = (list(glow[0]) if isinstance(glow[0], (tuple, list)) else list(colour), rough, metal, alpha, 4.0, False)
        else:
            found = next((n for n in NAMED if n[0] in slot), None)
            if not found:
                unreal.log_warning("INFRA no colour for %s, using grey" % slot)
                found = ("", (0.4, 0.4, 0.4), 0.6, 0.0, 1.0, 0.0)
            _, colour, rough, metal, alpha, glow = found
            out[slot] = (list(colour), rough, metal, alpha, glow, False)
    return out


def livery_master():
    """M_Kit with the vertex colour multiplied into the base colour."""
    mat = kits.master("M_KitLivery")
    mel = kits.mel
    colour = mel.get_material_property_input_node(mat, kits.prop.MP_BASE_COLOR)
    vertex = mel.create_material_expression(mat, unreal.MaterialExpressionVertexColor, -600, -200)
    mix = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, -150)
    mel.connect_material_expressions(colour, "", mix, "A")
    mel.connect_material_expressions(vertex, "", mix, "B")
    kits.wire(mix, "", kits.prop.MP_BASE_COLOR)
    mel.recompile_material(mat)
    kits.assets.save_loaded_asset(mat)
    return mat


def build_materials(slots):
    mel, assets, root = kits.mel, kits.assets, kits.ROOT + "/Materials"
    plain, glass, livery = unreal.load_asset(root + "/M_Kit"), unreal.load_asset(root + "/M_KitGlass"), livery_master()
    out = {}
    for slot, (colour, rough, metal, alpha, glow, painted) in sorted(looks(slots).items()):
        inst = kits.make("MI_" + slot[2:], root, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        clear = alpha < 0.9
        mel.set_material_instance_parent(inst, glass if clear else livery if painted else plain)
        mel.set_material_instance_vector_parameter_value(inst, "Color", unreal.LinearColor(colour[0], colour[1], colour[2], 1.0))
        for name, value in (("Metallic", metal), ("Roughness", rough), ("Glow", glow)):
            mel.set_material_instance_scalar_parameter_value(inst, name, value)
        if clear:
            mel.set_material_instance_scalar_parameter_value(inst, "Opacity", max(0.3, alpha))
        mel.update_material_instance(inst)
        assets.save_loaded_asset(inst)
        out[slot] = (inst, clear)
    return out


def longest(piece):
    """The longest side in metres. The bounds are right where the listed size is not."""
    bounds = piece.get("bounds_m")
    if bounds and len(bounds) == 6:
        return max(bounds[i + 3] - bounds[i] for i in range(3))
    size = piece.get("size_m") or piece.get("size_m_asbuilt")
    return max(size) if size else None


def main():
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    jobs, slots = [], set()
    for kit, base, manifest, skip in SOURCES:
        root = os.path.join(INFRA, *base.split("/"))
        files = {os.path.splitext(os.path.basename(f))[0]: f for f in glob.glob(os.path.join(glob.escape(root), "**", "*.fbx"), recursive=True)}
        with open(os.path.join(root, manifest), encoding="utf-8") as handle:
            pieces = json.load(handle)["pieces"]
        for piece in pieces:
            name = piece["name"]
            if piece["category"] in skip or not name.startswith("SM_"):
                continue
            if name not in files:
                unreal.log_warning("INFRA no file for " + name)
                continue
            mats = piece.get("materials") or []
            slots.update(mats)
            jobs.append((files[name], "%s/%s/%s" % (kits.ROOT, kit, piece["category"]), name.replace(".", "_"), False, mats, longest(piece)))  # No dots in asset names.
    if kits.SHARD:
        materials = {slot: (unreal.load_asset(kits.ROOT + "/Materials/MI_" + slot[2:]), False) for slot in slots}
        if not all(m for m, _ in materials.values()):
            raise RuntimeError("materials are missing: run once without TRANSPORT_SHARD")
        first, step = (int(x) for x in kits.SHARD.split("/"))
        jobs = jobs[first::step]
    else:
        materials = build_materials(slots)
        if os.environ.get("INFRA_MATERIALS_ONLY"):
            unreal.log("INFRA done: %d materials" % len(materials))
            return
    unreal.log("INFRA %d materials, %d meshes to do" % (len(materials), len(jobs)))
    bad = 0
    for index, (source, folder, name, skeletal, mats, size) in enumerate(jobs):
        problem = kits.import_mesh(source, folder, name, skeletal, materials, mats)
        if not problem and size:
            box = unreal.load_asset(folder + "/" + name).get_bounding_box()
            got, want = max(box.max.x - box.min.x, box.max.y - box.min.y, box.max.z - box.min.z), 100.0 * size
            if not 0.5 * want < got < 2.0 * want:
                problem = "%.0f cm long, the manifest says %.0f" % (got, want)
        if problem:
            bad += 1
            unreal.log_error("INFRA %s: %s" % (name, problem))
        if index % 50 == 49:
            unreal.log("INFRA %d of %d" % (index + 1, len(jobs)))
            unreal.SystemLibrary.collect_garbage()
    unreal.log("INFRA done: %d meshes, %d with problems" % (len(jobs), bad))


main()
