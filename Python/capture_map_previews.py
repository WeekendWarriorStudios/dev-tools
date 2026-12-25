"""Takes the card picture of every map in the catalog and imports it as /Game/ColossusRising/UI/Maps/T_Map_<name>.

From a terminal, one editor per map, all or those named by MapId:
    python dev-tools/Python/capture_map_previews.py [OilRig Airport ...]
The level is opened and looked at from above one corner. It is not saved.
"""

import math
import os
import re
import subprocess
import sys
import time

try:
    import unreal
except ImportError:
    unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
EDITOR = os.environ.get("UE_EDITOR", r"A:\GE\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe")
FOLDER = "/Game/ColossusRising/UI/Maps"
SHOTS = os.path.join(ROOT, "Saved", "MapPreviews")
SIZE = (640, 360)
SETTLE_SECONDS = 45   # Voxel ground, shaders and textures arrive in the background.


def catalog():
    """MapId to level, picture asset name and the longer side in cm."""
    with open(os.path.join(ROOT, "Config", "DefaultGame.ini"), encoding="utf-8") as handle:
        rows = [r for r in handle if r.startswith("+Maps=(MapId=")]
    out = {}
    for row in rows:
        field = lambda name: re.search(name + r'="([^"]*)"', row).group(1)
        sides = [int(n) for n in re.findall(r"(\d+) m", field("SizeLabel"))]
        out[field("MapId")] = (field("Level").split(".")[0], field("Preview").split(".")[-1], 100 * max(sides))
    return out


def launch(names):
    maps = catalog()
    failed = []
    for name in names or maps:
        level = maps[name][0]
        if not os.path.exists(os.path.join(ROOT, "Content", level.replace("/Game/", "") + ".umap")):
            print(name, "has no level yet")
            failed.append(name)
            continue
        log = os.path.join(ROOT, "Saved", "Logs", "Preview_%s.log" % name)
        subprocess.run([EDITOR, os.path.join(ROOT, "ColossusRising.uproject"), "-ExecCmds=py %s" % os.path.abspath(__file__).replace("\\", "/"),
                        "-RenderOffscreen", "-unattended", "-nosplash", "-nosound", "-abslog=" + log], env=dict(os.environ, PREVIEW=name), timeout=1800)
        with open(log, encoding="utf-8", errors="replace") as handle:
            done = "PREVIEW %s done" % name in handle.read()
        print(name, "pictured" if done else "FAILED, see " + log, flush=True)
        if not done:
            failed.append(name)
    return 1 if failed else 0


if unreal is None:
    sys.exit(launch(sys.argv[1:]))

NAME = os.environ["PREVIEW"]
LEVEL, PICTURE, SIDE = catalog()[NAME]


def main():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    target = unreal.RenderingLibrary.create_render_target2d(world, SIZE[0], SIZE[1], unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    out, up = 0.62 * SIDE, 0.42 * SIDE
    at = unreal.Vector(-out, -out, up)
    look = unreal.Rotator(roll=0, pitch=-math.degrees(math.atan2(up, math.hypot(out, out))), yaw=45)
    camera = actors.spawn_actor_from_class(unreal.SceneCapture2D, at, look)
    eye = camera.get_component_by_class(unreal.SceneCaptureComponent2D)
    for key, value in (("texture_target", target), ("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR), ("fov_angle", 60.0),
                       ("capture_every_frame", True), ("always_persist_rendering_state", True)):
        eye.set_editor_property(key, value)
    state = {"started": time.time()}

    def tick(_):
        try:
            if time.time() - state["started"] < SETTLE_SECONDS or "shot" in state:
                return
            state["shot"] = True
            eye.capture_scene()
            os.makedirs(SHOTS, exist_ok=True)
            unreal.RenderingLibrary.export_render_target(world, target, SHOTS, PICTURE + ".png")
            task = unreal.AssetImportTask()
            for key, value in (("filename", os.path.join(SHOTS, PICTURE + ".png")), ("destination_path", FOLDER), ("destination_name", PICTURE),
                               ("automated", True), ("replace_existing", True), ("save", False)):
                task.set_editor_property(key, value)
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            texture = unreal.load_asset(FOLDER + "/" + PICTURE)
            texture.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
            if not unreal.EditorAssetLibrary.save_loaded_asset(texture):
                raise RuntimeError("Could not save " + PICTURE)
            unreal.log("PREVIEW %s done" % NAME)
            unreal.unregister_slate_post_tick_callback(state["handle"])
            unreal.SystemLibrary.quit_editor()
        except Exception as error:
            unreal.log_error("PREVIEW %s failed: %r" % (NAME, error))
            unreal.unregister_slate_post_tick_callback(state["handle"])
            unreal.SystemLibrary.quit_editor()

    state["handle"] = unreal.register_slate_post_tick_callback(tick)


try:
    main()
except Exception as error:
    unreal.log_error("PREVIEW %s failed: %r" % (NAME, error))
    unreal.SystemLibrary.quit_editor()
    raise
