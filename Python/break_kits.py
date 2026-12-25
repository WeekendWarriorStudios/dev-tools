"""Makes every imported kit piece destructible: a Geometry Collection (GC_) and a kit piece (DA_) next to each mesh.

    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound -nullrhi
KITS_ONLY="Train/Bridge" takes only paths that contain it. KITS_SHARD="0/3" takes every third piece, to run three at once.
KITS_REFRESH=1 breaks pieces again that are already broken.
Tiers follow StructuralDestruction.md: what is 15 m or longer and not flat falls in parts, by its support graph; flat things that lie
on the ground give way when the ground is dug out; the rest breaks as one. Rolling stock, vehicles and aircraft stand on
wheels, so digging never undermines them.
"""

import os

import unreal

ROOT = "/Game/ColossusRising/Kits"
ONLY = os.environ.get("KITS_ONLY", "")
SHARD, SHARDS = (int(x) for x in os.environ.get("KITS_SHARD", "0/1").split("/"))
REFRESH = os.environ.get("KITS_REFRESH") == "1"
LANDMARK_CM = 1500.0
FLAT_CM = 120.0
MOBILE = ("/Rolling/", "/Aircraft/", "/Vehicles/", "/Motorcycles/", "/ATVs/", "/GSE/", "/Vessel/", "/VesselComponent/", "/YardVehicle/", "/VehicleDamage/")
DOLLARS_PER_CUBIC_METRE = 1500.0  # Of the box around it. An untested starting value.

assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def is_clear(mesh):
    """Nanite cannot draw see-through materials."""
    for slot in mesh.get_editor_property("static_materials"):
        material = slot.get_editor_property("material_interface")
        base = material.get_base_material() if material else None
        if base and base.get_editor_property("blend_mode") not in (unreal.BlendMode.BLEND_OPAQUE, unreal.BlendMode.BLEND_MASKED):
            return True
    return False


def break_mesh(path):
    mesh = unreal.load_asset(path)
    folder, name = path.rsplit("/", 1)
    stem = name[3:] if name.startswith("SM_") else name
    box = mesh.get_bounding_box()
    size = box.max - box.min
    longest, area = max(size.x, size.y, size.z), size.x * size.y
    mobile = any(part in path for part in MOBILE)
    flat = size.z <= FLAT_CM and max(size.x, size.y) > 2.0 * size.z
    tier = unreal.ColossusKitTier.PROP
    if longest >= LANDMARK_CM and not flat:
        tier = unreal.ColossusKitTier.LANDMARK
    elif flat and not mobile:
        tier = unreal.ColossusKitTier.GROUND

    rules = unreal.WWSBreakRules()
    rules.set_editor_property("chunk_cm", min(400.0, max(60.0, longest / 6.0)))
    rules.set_editor_property("max_chunks_per_mesh", 48 if tier == unreal.ColossusKitTier.LANDMARK else 10)
    rules.set_editor_property("nanite", not is_clear(mesh))
    if tier != unreal.ColossusKitTier.LANDMARK:
        rules.set_editor_property("part_cm", unreal.Vector(1e6, 1e6, 1e6))  # One part.
    # Out: the asset, the parts and the reason if there is none.
    kit, parts, error = unreal.WWSKitBreaker.break_assembly("%s/GC_%s" % (folder, stem), [mesh], [unreal.Transform()], rules)
    return write_piece(kit, parts, error, folder, stem, tier, mobile, box.min, box.max)


def write_piece(kit, parts, error, folder, stem, tier, mobile, low, high):
    """The kit piece asset for a broken Geometry Collection, filling low to high around its pivot."""
    if not kit:
        return error or "no reason given"

    nodes = []
    for part in parts:
        support = unreal.WWSSupportGraphNode()
        support.set_editor_property("dependent_nodes", part.get_editor_property("holds"))
        support.set_editor_property("geometry_collection_item", part.get_editor_property("cluster"))
        node = unreal.ColossusStructureNode()
        node.set_editor_property("support", support)
        node.set_editor_property("local_bounds", part.get_editor_property("bounds"))
        nodes.append(node)
    target = "%s/DA_%s" % (folder, stem)
    piece = unreal.load_asset(target) if assets.does_asset_exist(target) else None
    if not piece:
        factory = unreal.DataAssetFactory()
        factory.set_editor_property("data_asset_class", unreal.ColossusKitPiece)
        piece = tools.create_asset("DA_" + stem, folder, unreal.ColossusKitPiece, factory)
    piece.set_editor_property("collection", kit)
    piece.set_editor_property("nodes", nodes)
    piece.set_editor_property("tier", tier)
    size = high - low
    piece.set_editor_property("foundation_half_extent_cm", unreal.Vector2D() if mobile else unreal.Vector2D(0.5 * size.x, 0.5 * size.y))
    piece.set_editor_property("foundation_center_cm", unreal.Vector2D(0.5 * (low.x + high.x), 0.5 * (low.y + high.y)))
    piece.set_editor_property("value_dollars", max(1000.0, round(size.x * size.y * size.z * 1e-6 * DOLLARS_PER_CUBIC_METRE, -3)))
    assets.save_loaded_asset(kit)
    assets.save_loaded_asset(piece)
    return check(kit, piece, tier)


def check(kit, piece, tier):
    """The rules that every piece must keep."""
    nodes = piece.get_editor_property("nodes")
    if not nodes:
        return "has no parts"
    if tier != unreal.ColossusKitTier.LANDMARK and len(nodes) != 1:
        return "should break as one, but has %d parts" % len(nodes)
    clusters = [n.get_editor_property("support").get_editor_property("geometry_collection_item") for n in nodes]
    if min(clusters) < 0 or len(set(clusters)) != len(clusters):
        return "has parts without their own chunks"
    return None


def main():
    found = sorted(p.split(".")[0] for p in assets.list_assets(ROOT, recursive=True))
    done = set(found)
    todo = [p for p in found if p.rsplit("/", 1)[1].startswith("SM_") and ONLY in p][SHARD::SHARDS]
    bad = made = 0
    for index, path in enumerate(todo):
        if REFRESH or path.replace("/SM_", "/DA_") not in done:
            made += 1
            try:
                problem = break_mesh(path)
            except Exception as error:  # One bad piece must not stop the others.
                problem = repr(error)
            if problem:
                bad += 1
                unreal.log_error("KITBREAK %s: %s" % (path, problem))
        if index % 25 == 24:
            unreal.log("KITBREAK %d of %d" % (index + 1, len(todo)))
            unreal.SystemLibrary.collect_garbage()
    unreal.log("KITBREAK done: %d pieces, %d broken now, %d with problems" % (len(todo), made, bad))


if not os.environ.get("KITS_AS_MODULE"):
    main()
