# Rally Club - export the three guest Mii heads for the spectator gallery.
# Run: blender -b -P blender/mii/spectators/export_guest_heads.py
#
# Source: blender/mii/players/guests/Guest-{A,C,F}.glb (full guest Miis).
# Keeps only the head parts (Faceline, Forehead, Hair, Mask, Nose, Noseline),
# moves each head so its neck joint (the 'Head' bone) sits at the origin,
# and writes models/mii/guest-heads.glb with objects named <Guest>_<Part>.
# The game instances these heads on the spectators' neck bones and turns
# them to follow the ball, so the face never has to come from a picture.
import bpy, os
from mathutils import Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
GUESTS = ['A', 'C', 'F']
PARTS = {'Faceline', 'Forehead', 'Hair', 'Mask', 'Nose', 'Noseline'}

bpy.ops.wm.read_factory_settings(use_empty=True)
for g in GUESTS:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'blender/mii/players/guests', f'Guest-{g}.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    neck = arm.matrix_world @ arm.data.bones['Head'].head_local
    for o in new:
        if o.type == 'MESH' and o.name.split('.')[0] in PARTS:
            world = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = Matrix.Translation(-neck) @ world
            bpy.context.view_layer.objects.active = o
            for s in bpy.context.selected_objects: s.select_set(False)
            o.select_set(True)
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            o.name = f"{g}_{o.name.split('.')[0]}"
            for m in o.data.materials:
                if m and not m.name.startswith(f"{g}_"): m.name = f"{g}_{m.name.split('.')[0]}"
    for o in new:
        if not o.name.startswith(f'{g}_'):
            bpy.data.objects.remove(o, do_unlink=True)

bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, 'models/mii/guest-heads.glb'),
                          export_format='GLB', export_apply=True, export_animations=False, export_skins=False)
for o in bpy.data.objects:
    print('EXPORTED', o.name, len(o.data.vertices), tuple(round(v, 3) for v in o.dimensions))
