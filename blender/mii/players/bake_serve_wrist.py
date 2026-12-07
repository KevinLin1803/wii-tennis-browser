"""Bake the serve grip on the open Matt character rig. Pass -- DIRECTORY after the Blender script argument."""
import bpy,json,sys
from mathutils import Vector,Matrix
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]);root.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;scene.render.fps=60
rig=next(o for o in scene.objects if o.type=='ARMATURE');hand=rig.pose.bones['hand.R'];hand.rotation_mode='QUATERNION'
frame=bpy.data.objects.get('Racket frame')
def cv(a):return Vector((-a[0],a[2],a[1]))
def rim():
 obj=frame.evaluated_get(bpy.context.evaluated_depsgraph_get());m=obj.to_mesh()
 p=sum((obj.matrix_world@v.co for v in m.vertices),Vector())/len(m.vertices);obj.to_mesh_clear();return p
# Measured rear view: high extension, fast fall to the left of the face, then an
# upright rim above the wrist as the server floats down. Distances are metres.
poses=[
 (0,(.25,1.78,-.14),(.12,.98,-.15)),
 (3,(.08,1.27,-.29),(.30,.68,.61)),
 (6,(-.14,1.15,-.26),(-.26,.30,.88)),
 (9,(-.36,.98,-.23),(-.65,-.21,.72)),
 (12,(-.46,.78,-.27),(.03,.78,.61)),
 (15,(-.48,.80,-.24),(.06,.77,.64)),
 (18,(-.46,.84,-.22),(-.02,.78,.60)),
 (21,(-.30,.97,-.19),(-.42,.72,.55)),
 (24,(-.24,.91,-.19),(-.78,.35,.51)),
 (27,(-.17,.86,-.20),(-.92,.14,.36)),
 (30,(-.10,.83,-.25),(-.96,-.10,-.26))]
out=[]
for t,p,aim in poses:
 scene.frame_set(t)
 mat=hand.matrix.copy();mat.translation=rig.matrix_world.inverted()@cv(p);hand.matrix=mat
 bpy.context.view_layer.update()
 actual=(rim()-rig.matrix_world@hand.head).normalized()
 # Apply the rotation about the palm so the shaft reaches the authored direction.
 desired=cv(aim).normalized();d=actual.rotation_difference(desired)
 mat=hand.matrix.copy();tr=mat.translation.copy();mat=d.to_matrix().to_4x4()@mat;mat.translation=tr;hand.matrix=mat
 hand.keyframe_insert(data_path='location',frame=t,group='Service wrist')
 hand.keyframe_insert(data_path='rotation_quaternion',frame=t,group='Service wrist')
 bpy.context.view_layer.update()
 actual=(rim()-rig.matrix_world@hand.head).normalized()
 out.append(dict(frame=t,grip=p,aim=[round(-actual.x,3),round(actual.z,3),round(actual.y,3)]))
root.joinpath('keys.json').write_text(json.dumps(out,indent=2));scene.frame_set(10)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'serve-wrist.blend'))
