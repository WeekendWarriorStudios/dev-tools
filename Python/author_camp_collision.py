"""Run in Unreal Editor after reimporting Camp and Studio foliage kits. Saves shared mesh assets."""
from collections import Counter

import unreal as ue


ROOTS = ("/Game/StateOfRuin/CampKits/Meshes", "/WWS_ArtCore/Environment/Foliage/Kit/Meshes")
DECKS = {"SM_SOR_Deck_Grate_2x2", "SM_SOR_Slab_Concrete_4x4"}


def author(mesh, editor):
    body = mesh.get_editor_property("body_setup")
    flags = ue.CollisionTraceFlag
    name = mesh.get_name()
    tree = name.startswith("SM_Tree_") and "Sapling" not in name
    if name not in DECKS and not tree and editor.get_simple_collision_count(mesh) > 0:
        return "existing"
    mesh.modify()
    body.modify()
    if name in DECKS or mesh.get_path_name().startswith(ROOTS[1]):
        editor.remove_collisions(mesh)
        if editor.add_simple_collisions(mesh, ue.ScriptingCollisionShapeType.BOX) < 0:
            raise RuntimeError(name)
        body = mesh.get_editor_property("body_setup")
        if tree:
            geometry = body.get_editor_property("agg_geom")
            box = geometry.get_editor_property("box_elems")[0]
            height = box.get_editor_property("z")
            width = max(12, min(65, height * 0.034))
            base = mesh.get_bounding_box().min.z
            box.set_editor_property("center", ue.Vector(0, 0, base + height * 0.32))
            box.set_editor_property("x", width)
            box.set_editor_property("y", width)
            box.set_editor_property("z", height * 0.64)
            geometry.set_editor_property("box_elems", [box])
            body.set_editor_property("agg_geom", geometry)
        mode = flags.CTF_USE_SIMPLE_AND_COMPLEX
        kind = "trunk" if tree else "box"
    else:
        # Keep doorways, rail gaps and container interiors open.
        mode = flags.CTF_USE_COMPLEX_AS_SIMPLE
        kind = "surface"
    body.set_editor_property("collision_trace_flag", mode)
    if not ue.EditorAssetLibrary.save_loaded_asset(mesh, False):
        raise RuntimeError(mesh.get_path_name())
    return kind


if __name__ == "__main__":
    subsystem = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    counts = Counter()
    for root in ROOTS:
        for path in ue.EditorAssetLibrary.list_assets(root, True, False):
            asset = ue.EditorAssetLibrary.load_asset(path)
            if isinstance(asset, ue.StaticMesh):
                counts[author(asset, subsystem)] += 1
    ue.log(str(counts))
