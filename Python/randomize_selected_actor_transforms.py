"""Preview or apply deterministic yaw and uniform-scale variation to selected actors.

Only selected actors with a Static Mesh Component are considered. Set APPLY_CHANGES
to True after reviewing the plan printed in the Output Log.
"""

import random

import unreal


RANDOM_SEED = 1337
YAW_OFFSET_MIN = -180.0
YAW_OFFSET_MAX = 180.0
SCALE_MULTIPLIER_MIN = 0.92
SCALE_MULTIPLIER_MAX = 1.08
APPLY_CHANGES = False


def run():
    actor_subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    selected = list(actor_subsystem.get_selected_level_actors())
    if not selected:
        unreal.log_warning("Actor variation: nothing is selected in the level.")
        return

    selected.sort(key=lambda actor: actor.get_path_name())
    randomizer = random.Random(RANDOM_SEED)
    plan = []

    for actor in selected:
        mesh_components = actor.get_components_by_class(unreal.StaticMeshComponent)
        if not mesh_components:
            continue

        old_rotation = actor.get_actor_rotation()
        old_scale = actor.get_actor_scale3d()
        yaw_offset = randomizer.uniform(YAW_OFFSET_MIN, YAW_OFFSET_MAX)
        scale_multiplier = randomizer.uniform(SCALE_MULTIPLIER_MIN, SCALE_MULTIPLIER_MAX)
        new_rotation = unreal.Rotator(
            pitch=old_rotation.pitch,
            yaw=old_rotation.yaw + yaw_offset,
            roll=old_rotation.roll,
        )
        new_scale = unreal.Vector(
            old_scale.x * scale_multiplier,
            old_scale.y * scale_multiplier,
            old_scale.z * scale_multiplier,
        )
        plan.append((actor, old_rotation, old_scale, new_rotation, new_scale, yaw_offset, scale_multiplier))

    ignored = len(selected) - len(plan)
    unreal.log("Actor variation: %d selected, %d static-mesh actors planned, %d ignored." % (len(selected), len(plan), ignored))
    for actor, old_rotation, old_scale, new_rotation, new_scale, yaw_offset, scale_multiplier in plan:
        unreal.log(
            "  %s | yaw %+0.1f -> %0.1f | scale x%0.3f (%0.3f,%0.3f,%0.3f) -> (%0.3f,%0.3f,%0.3f)"
            % (
                actor.get_actor_label(),
                old_rotation.yaw,
                new_rotation.yaw,
                scale_multiplier,
                old_scale.x,
                old_scale.y,
                old_scale.z,
                new_scale.x,
                new_scale.y,
                new_scale.z,
            )
        )

    if not plan or not APPLY_CHANGES:
        if plan:
            unreal.log("Actor variation: preview only; set APPLY_CHANGES = True to apply this plan.")
        return

    with unreal.ScopedEditorTransaction("Randomize Selected Actor Transforms"):
        for actor, _old_rotation, _old_scale, new_rotation, new_scale, _yaw_offset, _scale_multiplier in plan:
            actor.set_actor_rotation(new_rotation, False)
            actor.set_actor_scale3d(new_scale)

    unreal.log("Actor variation: applied %d transforms. The level has not been saved." % len(plan))


run()
