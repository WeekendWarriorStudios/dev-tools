"""Build Alterant master-material instances from selected texture sets.

Supported input maps follow common suffix conventions and the WWS_ArtCore master
material contract. The script creates new assets only; it skips existing outputs.
"""

import re

import unreal


MASTER_PATH = "/WWS_ArtCore/Materials/M_WWS_Master_Opaque"
OUTPUT_FOLDER = "/Game/Art/Materials/Generated"

ROLE_SUFFIXES = {
    "BaseColorMap": (
        ("base", "color"),
        ("basecolor",),
        ("albedo",),
        ("diffuse",),
        ("diff",),
        ("bc",),
        ("d",),
    ),
    "NormalMap": (
        ("normal", "map"),
        ("normal",),
        ("nrm",),
        ("n",),
    ),
    "ORMMap": (("orm",),),
}


def split_texture_name(asset_name):
    tokens = asset_name.split("_")
    lowered = [token.lower() for token in tokens]

    # Names such as T_Manny_N_LOD0 still resolve to the Normal role.
    while len(lowered) > 1 and re.fullmatch(r"lod\d+", lowered[-1]):
        lowered.pop()
        tokens.pop()

    for role, suffixes in ROLE_SUFFIXES.items():
        for suffix in sorted(suffixes, key=len, reverse=True):
            if len(lowered) > len(suffix) and tuple(lowered[-len(suffix):]) == suffix:
                group_tokens = tokens[:-len(suffix)]
                group_name = "_".join(group_tokens)
                if group_name.startswith("T_"):
                    group_name = group_name[2:]
                if group_name:
                    return role, group_name
    return None, None


def report(message):
    unreal.log("Texture material builder: " + message)


def run():
    selected = list(unreal.EditorUtilityLibrary.get_selected_assets())
    if not selected:
        unreal.log_warning("Texture material builder: select texture assets in the Content Browser first.")
        return

    groups = {}
    for asset in selected:
        if not isinstance(asset, unreal.Texture2D):
            report("ignored non-Texture2D asset: " + asset.get_path_name())
            continue
        role, group_name = split_texture_name(asset.get_name())
        if role is None:
            report("ignored unrecognized texture suffix: " + asset.get_path_name())
            continue
        groups.setdefault(group_name, {}).setdefault(role, []).append(asset)

    if not groups:
        unreal.log_warning("Texture material builder: no selected textures had supported suffixes.")
        return

    master = unreal.load_asset(MASTER_PATH)
    if not isinstance(master, unreal.Material):
        unreal.log_error("Texture material builder: required master material is missing: " + MASTER_PATH)
        return

    unreal.EditorAssetLibrary.make_directory(OUTPUT_FOLDER)
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    material_library = unreal.MaterialEditingLibrary
    created = 0
    skipped = 0
    failed = 0

    for group_name in sorted(groups):
        roles = groups[group_name]
        output_name = "MI_" + group_name
        output_path = OUTPUT_FOLDER + "/" + output_name

        duplicates = [role for role, textures in roles.items() if len(textures) > 1]
        if duplicates:
            report("skipped ambiguous set %s; multiple textures for %s" % (group_name, ", ".join(sorted(duplicates))))
            skipped += 1
            continue
        if "BaseColorMap" not in roles:
            report("skipped %s; no base-color texture was selected" % group_name)
            skipped += 1
            continue
        if unreal.EditorAssetLibrary.does_asset_exist(output_path):
            report("kept existing output: " + output_path)
            skipped += 1
            continue

        instance = None
        created_by_this_run = False
        try:
            instance = asset_tools.create_asset(
                output_name,
                OUTPUT_FOLDER,
                unreal.MaterialInstanceConstant,
                unreal.MaterialInstanceConstantFactoryNew(),
            )
            if not instance:
                raise RuntimeError("AssetTools could not create the material instance")
            created_by_this_run = True
            instance.set_editor_property("parent", master)

            for parameter_name, textures in roles.items():
                texture = textures[0]
                if not material_library.set_material_instance_texture_parameter_value(instance, parameter_name, texture):
                    raise RuntimeError("master material has no usable parameter named " + parameter_name)

            if not unreal.EditorAssetLibrary.save_loaded_asset(instance):
                raise RuntimeError("could not save " + output_path)
            report("created %s from %s" % (
                output_path,
                ", ".join("%s=%s" % (role, roles[role][0].get_name()) for role in sorted(roles)),
            ))
            created += 1
        except Exception as error:
            if created_by_this_run and unreal.EditorAssetLibrary.does_asset_exist(output_path):
                unreal.EditorAssetLibrary.delete_asset(output_path)
            unreal.log_error("Texture material builder: failed %s: %s" % (output_path, error))
            failed += 1

    report("finished: %d created, %d skipped, %d failed" % (created, skipped, failed))


run()
