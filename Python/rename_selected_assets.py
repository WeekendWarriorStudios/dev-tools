"""Preview or rename selected Content Browser assets.

Configure the name operations below, then run this file from the Unreal Editor.
Unreal's EditorAssetLibrary performs the rename so asset references are updated.
"""

import unreal


# Edit these values for the batch. Operations apply in this order:
# remove/replace FIND_TEXT, then add PREFIX and SUFFIX.
PREFIX = ""
SUFFIX = ""
FIND_TEXT = ""
REPLACE_TEXT = ""
PREVIEW_ONLY = True

INVALID_NAME_CHARS = set("/\\.:*?\"<>|'")


def transform_name(name):
    result = name
    if FIND_TEXT:
        result = result.replace(FIND_TEXT, REPLACE_TEXT)
    return PREFIX + result + SUFFIX


def package_path(asset):
    # get_path_name() returns an object path such as /Game/Foo/Asset.Asset.
    return asset.get_path_name().rsplit(".", 1)[0]


def run():
    assets = list(unreal.EditorUtilityLibrary.get_selected_assets())
    if not assets:
        unreal.log_warning("Rename selected assets: nothing is selected in the Content Browser.")
        return

    plans = []
    errors = []
    destination_keys = {}
    source_paths = {package_path(asset).casefold() for asset in assets}

    for asset in assets:
        source = package_path(asset)
        folder = source.rsplit("/", 1)[0]
        old_name = asset.get_name()
        new_name = transform_name(old_name)
        destination = folder + "/" + new_name

        if not new_name.strip():
            errors.append("empty asset name for " + source)
        elif any(char in INVALID_NAME_CHARS for char in new_name):
            errors.append("invalid character in proposed name: " + destination)
        elif destination.casefold() in destination_keys:
            errors.append("two selected assets would become " + destination)
        elif destination.casefold() != source.casefold():
            # Treat destinations occupied by another selected asset as collisions too.
            # This avoids rename-order surprises when names are being swapped.
            if destination.casefold() in source_paths or unreal.EditorAssetLibrary.does_asset_exist(destination):
                errors.append("destination already exists: " + destination)
            else:
                destination_keys[destination.casefold()] = source
        plans.append((source, destination))

    unreal.log("Rename selected assets: %d selected." % len(assets))
    for source, destination in plans:
        unreal.log("  %s -> %s%s" % (source, destination, " (unchanged)" if source.casefold() == destination.casefold() else ""))

    if errors:
        for error in errors:
            unreal.log_error("Rename batch blocked: " + error)
        return

    changes = [(source, destination) for source, destination in plans if source.casefold() != destination.casefold()]
    if not changes:
        unreal.log("Rename selected assets: no names changed by the current settings.")
        return
    if PREVIEW_ONLY:
        unreal.log("Rename selected assets: preview only; set PREVIEW_ONLY = False to apply this batch.")
        return

    failed = []
    for source, destination in changes:
        if not unreal.EditorAssetLibrary.rename_asset(source, destination):
            failed.append("rename failed: %s -> %s" % (source, destination))
            break

    if failed:
        for error in failed:
            unreal.log_error(error)
        unreal.log_error("Rename batch stopped after an Unreal rename failure. Review the Output Log and Content Browser.")
    else:
        unreal.log("Rename selected assets: renamed %d assets." % len(changes))


run()
