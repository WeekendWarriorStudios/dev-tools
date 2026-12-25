"""Makes the hybrid animation setup of the base titan kit: an IK Rig, a Control Rig and an Animation Blueprint for each limb skeleton.

The Animation Blueprint plays authored clips in DefaultSlot. Its Control Rig puts the pose of the gait back where no clip plays,
keeps planted feet and gripping hands on their goal under a clip, and adds look-at (heads) and recoil (torsos) on top.
The IK Rigs carry the retarget chains and goals for bringing in clips from other skeletons.

Run with the editor closed:
    UnrealEditor-Cmd.exe "<ColossusRising.uproject>" -run=pythonscript -script="<this file>" -unattended -nosplash -nosound
Safe to run again: rigs that exist are kept. Set TITAN_RIGS_REBUILD=1 to make them anew, which discards changes made to them by hand.
"""

import json
import os

import unreal

ROOT = "/Game/ColossusRising/Titans/Base"
SHARED = ROOT + "/Shared"
KIT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "SourceArt", "Titans", "_Kit", "Base", "kit_manifest.json")
REBUILD = os.environ.get("TITAN_RIGS_REBUILD") == "1"
# Skeletons without a chain in the kit take their turns on top of the clip.
SPINE = ["spine_01", "spine_02", "spine_03"]
ON_TOP = {"BaseHead": ["neck", "head"], **{"BaseTorso" + plan: SPINE for plan in ("Upright", "Quad", "Bird", "Low", "Mantis")}}

QUATS = "TArray</Script/CoreUObject.Quat>"
VECTOR = "/Script/CoreUObject.Vector"
# How a graph node names the same types: C++ name and type object.
NODE_TYPES = {
    QUATS: ("TArray<FQuat>", unreal.load_object(None, "/Script/CoreUObject.Quat")),
    VECTOR: ("FVector", unreal.load_object(None, VECTOR)),
    "float": ("float", None),
}

assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def need(value, what):
    if not value:
        raise RuntimeError(what)
    return value


def tool(toolset, name, **args):
    result = unreal.ToolsetRegistry.execute_tool("StudioMCPTools." + toolset, name, json.dumps(args))
    if result.get_editor_property("error"):
        raise RuntimeError("%s(%s): %s" % (name, args, result.get_editor_property("error")))
    answer = json.loads(result.get_editor_property("value"))
    answer = answer.get("returnValue", answer)
    if not answer.get("bSuccess", False):
        raise RuntimeError("%s(%s): %s" % (name, args, json.dumps(answer)[:900]))
    return answer


def fresh(name):
    """Path of an asset to make, or None if it is there already."""
    path = "%s/%s" % (SHARED, name)
    if assets.does_asset_exist(path):
        if not REBUILD:
            return None
        need(assets.delete_asset(path), "Could not delete " + path)
    return path


def ik_rig(skeleton, chain, mesh, limb):
    name = "IK_" + skeleton
    if not fresh(name):
        return
    rig = need(tools.create_asset(name, SHARED, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory()), name)
    controller = unreal.IKRigController.get_controller(rig)
    need(controller.set_skeletal_mesh(mesh), name + " mesh")
    need(controller.set_retarget_root("root"), name + " root")
    goal = ""
    if limb:
        goal = controller.add_new_goal("Tip", chain[-1])
        solver = controller.add_solver("/Script/IKRig.IKRigFullBodyIKSolver")
        need(solver >= 0, name + " solver")
        need(controller.set_start_bone("root", solver), name + " start bone")
        need(controller.connect_goal_to_solver(goal, solver), name + " goal")
    if skeleton in ("BaseWing", "BaseElytra"):
        controller.add_retarget_chain("Arm", chain[0], chain[1], "")
        for finger in chain[2:]:
            controller.add_retarget_chain("Finger_" + finger, finger, finger, "")
    else:
        controller.add_retarget_chain("Chain", chain[0], chain[-1], goal)
    need(assets.save_loaded_asset(rig), "Could not save " + name)


def control_rig(skeleton, chain, mesh, limb):
    name = "CR_" + skeleton
    path = "%s/%s" % (SHARED, name)
    if not fresh(name):
        return path
    rig = need(tools.create_asset(name, SHARED, unreal.ControlRigBlueprint, unreal.ControlRigBlueprintFactory()), name)
    need(rig.get_hierarchy_controller().import_bones_from_asset(mesh.get_path_name(), "None", True, False, False), name + " bones")
    rig.set_preview_mesh(mesh)
    wanted = [("Turns", QUATS), ("Weight", "float")] + ([("Goal", VECTOR), ("GoalWeight", "float")] if limb else [])
    for variable, kind in wanted:
        need(str(rig.add_member_variable(variable, kind, True, False, "")) != "None", "%s variable %s" % (name, variable))
    graph = rig.get_controller()
    at = unreal.Vector2D
    start = None
    for node in graph.get_graph().get_nodes():
        if "BeginExecution" in str(node.get_node_path()):
            start = node
    start = start or graph.add_unit_node_from_struct_path("/Script/ControlRig.RigUnit_BeginExecution", "Execute", at(0, 0), "BeginExecution", False)
    items = "(%s)" % ",".join('(Type=Bone,Name="%s")' % bone for bone in chain)

    def unit(struct, title, x, inputs):
        node = need(graph.add_unit_node_from_struct_path("/Script/ColossusRising.RigUnit_" + struct, "Execute", at(x, 0), title, False), "%s %s" % (name, struct))
        need(graph.set_pin_default_value(title + ".Items", items, True, False), "%s %s items" % (name, struct))
        for row, (pin, variable) in enumerate(inputs):
            getter = need(graph.add_variable_node(variable, *NODE_TYPES[dict(wanted)[variable]], True, "", at(x - 260, 220 + 90 * row), "Get" + variable), name + " " + variable)
            need(graph.add_link("%s.Value" % getter.get_name(), "%s.%s" % (title, pin), False), "%s link %s" % (name, pin))
        return node

    def execute_pin(node):
        for pin in node.get_pins():
            if pin.is_execute_context():
                return pin.get_pin_path()
        raise RuntimeError("No execute pin on " + str(node.get_node_path()))

    turn = unit("ColossusTurnChain", "Turn", 400, [("Turns", "Turns"), ("Weight", "Weight")])
    if skeleton in ON_TOP:
        need(graph.set_pin_default_value("Turn.bOnTop", "True", True, False), name + " on top")
    need(graph.add_link(execute_pin(start), execute_pin(turn), False), name + " start")
    if limb:
        reach = unit("ColossusReach", "Reach", 1000, [("Goal", "Goal"), ("Weight", "GoalWeight")])
        need(graph.add_link(execute_pin(turn), execute_pin(reach), False), name + " order")
    unreal.BlueprintEditorLibrary.compile_blueprint(rig)
    need(assets.save_loaded_asset(rig), "Could not save " + name)
    return path


def anim_blueprint(skeleton, rig, limb):
    name = "ABP_" + skeleton
    path = "%s/%s" % (SHARED, name)
    if not fresh(name):
        return path
    factory = unreal.AnimBlueprintFactory()
    factory.set_editor_property("target_skeleton", need(unreal.load_asset("%s/SKEL_%s" % (SHARED, skeleton)), "SKEL_" + skeleton))
    factory.set_editor_property("parent_class", unreal.ColossusPartAnimInstance)
    need(tools.create_asset(name, SHARED, unreal.AnimBlueprint, factory), name)
    graph = "AnimGraph"

    def node(cls, x, *properties):
        return tool("StudioMCPAssetAuthoringToolset", "AddBlueprintGraphNode", BlueprintPath=path, GraphName=graph, NodeClassPath=cls, PositionX=x, PositionY=0, Properties=list(properties))["nodeGuid"]

    def connect(source, out, target, into):
        tool("StudioMCPToolset", "ConnectBlueprintPins", BlueprintPath=path, GraphName=graph, FromNodeGuid=source, FromPinName=out, ToNodeGuid=target, ToPinName=into, bApply=True)

    info = tool("StudioMCPToolset", "InspectBlueprintGraphs", AssetPath=path, GraphName=graph, MaxNodes=50)
    root = [n["nodeGuid"] for g in info["graphs"] for n in g["nodes"] if n["classPath"].endswith("AnimGraphNode_Root")][0]
    rest = node("/Script/AnimGraph.AnimGraphNode_LocalRefPose", -900)
    slot = node("/Script/AnimGraph.AnimGraphNode_Slot", -650, 'Node=(SlotName="DefaultSlot")')
    pose = node("/Script/ControlRigDeveloper.AnimGraphNode_ControlRig", -300,
                "Node=(ControlRigAssetReference=(BlueprintRigClass=\"/Script/RigVMDeveloper.RigVMBlueprintGeneratedClass'%s.%s_C'\"),bSetRefPoseFromSkeleton=True)" % (rig, rig.split("/")[-1]))
    # Look-at and recoil stay on under a clip.
    pins = [("Turns", "ChainTurns")] + ([] if skeleton in ON_TOP else [("Weight", "CodeWeight")]) + ([("Goal", "Goal"), ("GoalWeight", "GoalWeight")] if limb else [])
    if skeleton in ON_TOP:
        pins.append(("Weight", "LayerWeight"))
    tool("StudioMCPAssetAuthoringToolset", "ExposeAnimNodeVariablePins", BlueprintPath=path, GraphName=graph, NodeGuid=pose, VariableNames=[pin for pin, _ in pins])
    connect(rest, "Pose", slot, "Source")
    connect(slot, "Pose", pose, "Source")
    connect(pose, "Pose", root, "Result")
    for row, (pin, variable) in enumerate(pins):
        getter = tool("StudioMCPAssetAuthoringToolset", "AddBlueprintVariableGetNode", BlueprintPath=path, GraphName=graph, VariableName=variable, PositionX=-600, PositionY=180 + 70 * row)["nodeGuid"]
        connect(getter, variable, pose, pin)
    tool("StudioMCPToolset", "CompileBlueprint", AssetPath=path)
    need(assets.save_asset(path, only_if_is_dirty=False), "Could not save " + name)
    return path


def main():
    with open(KIT, encoding="utf-8") as handle:
        parts = [part for part in json.load(handle)["parts"] if not part.get("static")]
    made = {}
    for part in parts:
        skeleton = part["skeleton"]
        if skeleton in made:
            continue
        chain = ON_TOP.get(skeleton) or part["chain"]
        limb = part["family"] in ("Arm", "Leg")
        mesh = need(unreal.load_asset("%s/%s/SK_%s_%s" % (ROOT, part["body_type"], part["id"], part["sides"][0])), part["id"])
        ik_rig(skeleton, chain, mesh, limb)
        made[skeleton] = anim_blueprint(skeleton, control_rig(skeleton, chain, mesh, limb), limb)
        unreal.log("TITAN RIG %s done" % skeleton)
    unsaved = []
    for part in parts:
        asset = need(unreal.load_asset("%s/%s/DA_%s" % (ROOT, part["body_type"], part["id"])), "DA_" + part["id"])
        cls = need(unreal.load_object(None, "%s.%s_C" % (made[part["skeleton"]], made[part["skeleton"]].split("/")[-1])), part["skeleton"])
        if asset.get_editor_property("anim_class") != cls:
            asset.set_editor_property("anim_class", cls)
            if not assets.save_loaded_asset(asset):
                unsaved.append(part["id"])
    unreal.log("TITAN RIGS: %d skeletons, %d parts, not saved: %s" % (len(made), len(parts), unsaved))


main()
