"""Gives every limb, head, tail and wing of the base kit a physics body, so that a part that is torn off can tumble.
The FBX importer does not make them. Run with the editor closed, alone:
    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound
Safe to run again: parts that have one are skipped. import_titan_kit.py calls ensure() for new parts.
"""

import unreal

FOLDER = "/Game/ColossusRising/Titans/Base"
assets = unreal.EditorAssetLibrary


def ensure(mesh):
    """True if a body was made."""
    current = mesh.get_editor_property("physics_asset")
    if current:
        # A fresh import makes one in memory only. Without this the saved mesh points at nothing.
        if not assets.save_loaded_asset(current):
            raise RuntimeError("Could not save the physics body of " + mesh.get_name())
        return False
    path = mesh.get_path_name().split(".")[0] + "_PhysicsAsset"
    if assets.does_asset_exist(path):
        # Left by a run that could not save the mesh.
        mesh.set_editor_property("physics_asset", unreal.load_asset(path))
    else:
        made = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).create_physics_asset(mesh, True, 0)
        if not made or not assets.save_loaded_asset(made):
            raise RuntimeError("No physics body for " + mesh.get_name())
    if not mesh.get_editor_property("physics_asset") or not assets.save_loaded_asset(mesh):
        raise RuntimeError("Could not save %s. Is another Unreal using it?" % mesh.get_name())
    return True


def main():
    made = 0
    total = 0
    for path in assets.list_assets(FOLDER, recursive=True):
        name = path.split(".")[-1]
        if name.startswith("SK_") and "_Torso_" not in name and not name.endswith("_PhysicsAsset"):
            total += 1
            made += ensure(unreal.load_asset(path))
    unreal.log("LIMB PHYSICS made %d of %d" % (made, total))


if __name__ == "__main__":
    main()
