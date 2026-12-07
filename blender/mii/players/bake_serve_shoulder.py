"""Bake the Mii serve shoulder correction on the specified player rig.
Run Blender with You.blend open and pass -- followed by an output directory.
The JSON values are radians sampled at three-frame intervals at 60 fps.
"""
import bpy,json,sys
from pathlib import Path
from mathutils import Quaternion,Vector
output=Path(sys.argv[sys.argv.index('--')+1])
output.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene;sc.render.fps=60;rig=next(o for o in sc.objects if o.type=='ARMATURE')
b=rig.pose.bones['torso'];b.rotation_mode='QUATERNION'
# Profile camera: server turns below the toss, keeps the left shoulder down through
# takeoff, and passes the weight onto the forward foot after reaching the ball.
keys=[(0,0),(6,.11),(15,.40),(21,.49),(24,.46),(29,.33),(35,.18),(42,.08),(51,0)]
for f,ang in keys:
 b.rotation_quaternion=Quaternion(b.bone.matrix_local.to_quaternion().inverted() @ Vector((0,-1,0)),ang)
 b.keyframe_insert('rotation_quaternion',frame=f,group='Service contact')
rig.animation_data.action.name='Serve contact lean';sc.frame_start=0;sc.frame_end=51
data=[]
for f in range(0,52,3):
 sc.frame_set(f);q=b.rotation_quaternion
 data.append(round(q.angle,4))
(output/'tilt.json').write_text(json.dumps(data))
sc.frame_set(24)
print('Baked',data,'torso',tuple(round(v,3) for v in b.vector))
bpy.ops.wm.save_as_mainfile(filepath=str(output/'contact-lean.blend'))
