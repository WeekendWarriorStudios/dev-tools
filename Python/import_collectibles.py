"""Imports the collectible FBX files and gives them flat glowing materials.
Run:  UnrealEditor-Cmd ColossusRising.uproject -run=pythonscript -script=dev-tools/Python/import_collectibles.py"""
import os
import unreal

SOURCE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'SourceArt', 'Collectibles', 'Export')
DEST = '/Game/ColossusRising/Collectibles'
LOOK = {  # slot: (colour, roughness, glow) - matches collectibles.py, glow raised for Unreal's exposure
    'Flesh': ((.30, .035, .045), .55, 0.), 'Hide': ((.075, .085, .05), .75, 0.), 'Bone': ((.62, .55, .40), .6, 0.),
    'Ichor': ((.45, .95, .12), .3, 4.), 'Crystal': ((.05, .55, .95), .12, 4.), 'Core': ((.55, .95, 1.), .1, 8.),
    'Rock': ((.19, .125, .08), .9, 0.), 'Metal': ((.22, .24, .27), .38, 0.),
}

tools = unreal.AssetToolsHelpers.get_asset_tools()
assets = unreal.EditorAssetLibrary
edit = unreal.MaterialEditingLibrary


def master():
    path = DEST + '/M_Pickup'
    if assets.does_asset_exist(path):
        return assets.load_asset(path)
    m = tools.create_asset('M_Pickup', DEST, unreal.Material, unreal.MaterialFactoryNew())
    colour = edit.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, 0)
    colour.set_editor_property('parameter_name', 'Color')
    rough = edit.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 250)
    rough.set_editor_property('parameter_name', 'Roughness')
    glow = edit.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 400)
    glow.set_editor_property('parameter_name', 'Glow')
    times = edit.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 300)
    edit.connect_material_expressions(colour, '', times, 'A')
    edit.connect_material_expressions(glow, '', times, 'B')
    edit.connect_material_property(colour, '', unreal.MaterialProperty.MP_BASE_COLOR)
    edit.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
    edit.connect_material_property(times, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    edit.recompile_material(m)
    assets.save_loaded_asset(m)
    return m


def instance(slot, parent):
    name = 'MI_Pickup_' + slot
    path = DEST + '/' + name
    m = assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(
        name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    colour, rough, glow = LOOK[slot]
    edit.set_material_instance_parent(m, parent)
    edit.set_material_instance_vector_parameter_value(m, 'Color', unreal.LinearColor(*colour, 1))
    edit.set_material_instance_scalar_parameter_value(m, 'Roughness', rough)
    edit.set_material_instance_scalar_parameter_value(m, 'Glow', glow)
    assets.save_loaded_asset(m)
    return m


parent = master()
looks = {slot: instance(slot, parent) for slot in LOOK}
for file in sorted(os.listdir(SOURCE)):
    if not file.endswith('.fbx'):
        continue
    name = file[:-4]
    options = unreal.FbxImportUI()
    options.set_editor_property('import_mesh', True)
    options.set_editor_property('import_as_skeletal', False)
    options.set_editor_property('import_materials', False)
    options.set_editor_property('import_textures', False)
    options.static_mesh_import_data.set_editor_property('combine_meshes', True)
    options.static_mesh_import_data.set_editor_property('auto_generate_collision', False)
    task = unreal.AssetImportTask()
    for key, value in dict(filename=os.path.join(SOURCE, file), destination_path=DEST, destination_name=name,
                           automated=True, replace_existing=True, save=False, options=options).items():
        task.set_editor_property(key, value)
    tools.import_asset_tasks([task])
    mesh = assets.load_asset(DEST + '/' + name)
    assert mesh, name
    slots = mesh.get_editor_property('static_materials')
    for index, entry in enumerate(slots):
        label = str(entry.get_editor_property('imported_material_slot_name'))
        mesh.set_material(index, next(looks[s] for s in LOOK if label.startswith('M_Pickup_' + s)))
    if name == 'SM_Boulder':
        # The rock is solid as it looks. The pickups are walked through, so they need no collision.
        body = mesh.get_editor_property('body_setup')
        body.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    assets.save_loaded_asset(mesh)
    box = mesh.get_bounding_box()
    unreal.log('COLLECTIBLE %s slots=%d size=%s' % (name, len(slots), box.max - box.min))
