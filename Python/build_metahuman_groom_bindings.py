"""
Binds the MetaHuman groom library (hair, eyebrows, beards, mustaches) to the character creator's base faces.

The engine's MetaHumanCharacter plugin ships its grooms under /MetaHumanCharacter/Optional/Grooms, each bound to the
template head it was authored on. The runtime creator swaps grooms on the assembled base faces, so every groom needs a
binding to each face. This script creates them with the template head as the transfer source (same MetaHuman topology
and UVs), so roots follow our face shape and its sculpt morphs.

Output: /Game/Characters/MetaHumans/Grooms/Bindings/<Base>/<Groom>_Binding. Existing bindings are left alone unless
--rebuild is passed. Binding data itself is derived (built on load, cached in the DDC), so creation is fast.

Run as a commandlet:
  UnrealEditor-Cmd.exe Alterant.uproject -run=pythonscript -script="Tools/Python/build_metahuman_groom_bindings.py [--rebuild]" -unattended -nullrhi
"""
import os
import sys
import unreal

LIBRARY = "/MetaHumanCharacter/Optional/Grooms"
OUTPUT = "/Game/Characters/MetaHumans/Grooms/Bindings"
FACES = {
    "BaseMale": "/Game/Characters/MetaHumans/Built/BaseMale/Face/SKM_MHC_BaseMale_FaceMesh",
    "BaseFemale": "/Game/Characters/MetaHumans/Built/BaseFemale/Face/SKM_MHC_BaseFemale_FaceMesh",
}
# Groom categories each base gets. Keep in step with UAlterantAppearanceSettings' groom catalog.
CATEGORIES = {
    "BaseMale": ("Hair", "Eyebrows", "Beards", "Mustaches"),
    "BaseFemale": ("Hair", "Eyebrows"),
}
REBUILD = "--rebuild" in sys.argv


def shipped_bindings(category):
    """Maps groom path -> the plugin's own binding for it, whose source mesh is the head the groom was authored on."""
    # The asset registry doesn't index the plugin's Optional folder, so list the package files on disk instead.
    result = {}
    folder = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.engine_plugins_dir()),
                          "MetaHuman", "MetaHumanCharacter", "Content", "Optional", "Grooms", "Bindings", category)
    for file in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not file.endswith(".uasset") or file.startswith("WI_"):
            continue
        asset = unreal.load_asset(f"{LIBRARY}/Bindings/{category}/{file[:-len('.uasset')]}")
        if isinstance(asset, unreal.GroomBindingAsset):
            groom = asset.get_editor_property("groom")
            if groom:
                result[groom.get_path_name()] = asset
    return result


def main():
    created, skipped, failed = 0, 0, []
    for base, face_path in FACES.items():
        face = unreal.load_asset(face_path)
        if not face:
            failed.append(f"{base}: face mesh {face_path} is missing")
            continue
        for category in CATEGORIES[base]:
            bindings = shipped_bindings(category)
            for groom_path, shipped in sorted(bindings.items()):
                groom = shipped.get_editor_property("groom")
                source = shipped.get_editor_property("source_skeletal_mesh") or shipped.get_editor_property("target_skeletal_mesh")
                name = groom.get_name()
                package = f"{OUTPUT}/{base}/{name}_Binding"
                if unreal.EditorAssetLibrary.does_asset_exist(package) and not REBUILD:
                    skipped += 1
                    continue
                if unreal.EditorAssetLibrary.does_asset_exist(package):
                    unreal.EditorAssetLibrary.delete_asset(package)
                binding = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(package, groom, face, 100, source, 0)
                if not binding:
                    failed.append(f"{base}/{name}")
                    continue
                unreal.EditorAssetLibrary.save_loaded_asset(binding, False)
                created += 1
    unreal.log(f"GROOM BINDINGS created={created} skipped={skipped} failed={len(failed)} {failed}")


main()
