"""Bake additive court reactions from the tennis rig (60 Hz)."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Quaternion, Vector

output, study = map(Path, sys.argv[sys.argv.index('--') + 1:])
rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
rig.animation_data_clear()
scene = bpy.context.scene
scene.render.fps = 60
# Shoulder turn, thigh flexion and vertical displacement relative to the stance.
poses = {
    'receive': [(0,0,0,0),(4,2,13,-.018),(9,8,6,.065),(13,12,3,.075),
                (18,15,16,-.026),(25,9,8,-.012),(36,0,0,0)],
    'stroke': [(0,0,0,0),(12,-9,4,0),(21,-20,9,0),(28,-14,6,0),
               (33,0,0,0),(40,18,0,0),(50,23,3,0),(64,10,2,0),(78,0,0,0)]
}
channels = [('torso',(0,0,1)),('thigh.R',(1,0,0)),('thigh.L',(1,0,0)),
            ('shin.R',(1,0,0)),('shin.L',(1,0,0))]
# Abduction at the free hip during the approach, strike and recovery.
free_hip_keys = {0:0,12:18,21:25,28:28,33:41,40:43,50:29,64:13,78:0}
# Extra abduction carries the free shoe outward through the last approach step.
approach_hip = {21:24,28:32}
data = {}
for name, keys in poses.items():
    rig.animation_data_clear()
    origin = rig.location.copy()
    for frame, yaw, bend, lift in keys:
        for (bone_name, axis), angle in zip(channels,[yaw,-bend,-bend,2*bend,2*bend]):
            bone = rig.pose.bones[bone_name]
            local = bone.bone.matrix_local.to_quaternion().inverted() @ Vector(axis)
            bone.rotation_quaternion = Quaternion(local,math.radians(angle))
            if bone_name=='torso' and name=='stroke':
                # Bank over the support leg as the racket rises through the finish.
                bank=bone.bone.matrix_local.to_quaternion().inverted() @ Vector((0,-1,0))
                bone.rotation_quaternion = Quaternion(bank,math.radians(.92*yaw)) @ bone.rotation_quaternion
            if bone_name=='thigh.R' and name=='stroke':
                lateral=bone.bone.matrix_local.to_quaternion().inverted() @ Vector((0,-1,0))
                bone.rotation_quaternion = Quaternion(lateral,math.radians(free_hip_keys[frame]+approach_hip.get(frame,0))) @ bone.rotation_quaternion
            bone.keyframe_insert('rotation_quaternion',frame=frame,group=bone_name)
        rig.location.z=origin.z+lift
        rig.keyframe_insert('location',frame=frame)
    if name=='stroke':
        # Roll the outside shoe through the final step before racket contact.
        ankle=rig.pose.bones['shoe.R']
        ankle_axis=ankle.bone.matrix_local.to_quaternion().inverted() @ Vector((1,0,0))
        for f,degrees in [(0,0),(17,0),(21,15),(26,63),(29,68),(33,48),(39,16),(45,0),(78,0)]:
            ankle.rotation_quaternion=Quaternion(ankle_axis,math.radians(degrees))
            ankle.keyframe_insert('rotation_quaternion',frame=f,group=ankle.name)
        # Vertical offset for the runtime two-bone IK, independent of lateral reach.
        for f,offset in [(0,0),(33,0),(37,-.065),(43,-.115),(48,-.085),(54,-.025),(58,0),(78,0)]:
            ankle['height_offset']=float(offset)
            ankle.keyframe_insert(data_path='["height_offset"]',frame=f,group=ankle.name)
        support=rig.pose.bones['thigh.L']
        lateral=support.bone.matrix_local.to_quaternion().inverted() @ Vector((0,-1,0))
        # The opposite leg opens for the first recovery step, then gathers.
        support_keys={**{f:-.59*v for f,v in free_hip_keys.items()},
                      48:-23,53:-40,59:-49,64:-34,71:6,78:0}
        source={}
        for f in sorted(support_keys):
            scene.frame_set(f)
            source[f]=support.rotation_quaternion.copy()
        for f,angle in sorted(support_keys.items()):
            support.rotation_quaternion=Quaternion(lateral,math.radians(angle)) @ source[f]
            support.keyframe_insert('rotation_quaternion',frame=f,group=support.name)
    action=rig.animation_data.action
    action.name='Rally '+name
    action.use_fake_user=True
    samples=[]
    for frame in range(keys[-1][0]+1):
        scene.frame_set(frame)
        angles=[]
        for bone_name,axis in channels[:2]:
            bone=rig.pose.bones[bone_name]
            q=bone.rotation_quaternion
            local=bone.bone.matrix_local.to_quaternion().inverted() @ Vector(axis)
            angles.append(2*math.atan2(Vector((q.x,q.y,q.z)).dot(local),q.w))
        torso=rig.pose.bones['torso']
        bank_axis=torso.bone.matrix_local.to_quaternion().inverted() @ Vector((0,-1,0))
        q=torso.rotation_quaternion
        bank=2*math.atan2(Vector((q.x,q.y,q.z)).dot(bank_axis),q.w)
        hip=rig.pose.bones['thigh.R']
        axis=hip.bone.matrix_local.to_quaternion().inverted() @ Vector((0,-1,0))
        q=hip.rotation_quaternion
        kick=2*math.atan2(Vector((q.x,q.y,q.z)).dot(axis),q.w)
        support=rig.pose.bones['thigh.L']
        lateral=support.bone.matrix_local.to_quaternion().inverted() @ Vector((0,-1,0))
        q=support.rotation_quaternion
        recovery=2*math.atan2(Vector((q.x,q.y,q.z)).dot(lateral),q.w)
        roll=0
        height_offset=0
        if name=='stroke':
            height_offset=ankle["height_offset"]
            q=ankle.rotation_quaternion
            roll=2*math.atan2(Vector((q.x,q.y,q.z)).dot(ankle_axis),q.w)
        samples.append([round(v,6) for v in (angles[0],-angles[1],rig.location.z-origin.z,bank,kick,recovery,roll,height_offset)])
    data[name]=samples
    rig.location=origin
# Volley contact is frame 18. The trailing knee stays folded through touchdown.
rig.animation_data_clear()
volley_channels = [('thigh.R',(0,-1,0)),('thigh.L',(0,-1,0)),
                   ('shin.R',(1,0,0)),('shin.L',(1,0,0))]
volley_keys = [(0,0,0,0,0),(10,10,-6,10,4),(16,2,-2,5,2),
               (18,4,-3,8,2),(22,34,-21,34,8),(26,29,-19,52,7),
               (30,19,-10,54,3),(36,12,-5,43,2),(42,5,-3,19,1),
               (49,0,0,0,0)]
for frame,*angles in volley_keys:
    for (bone_name,axis),angle in zip(volley_channels,angles):
        bone=rig.pose.bones[bone_name]
        local=bone.bone.matrix_local.to_quaternion().inverted() @ Vector(axis)
        bone.rotation_quaternion=Quaternion(local,math.radians(angle))
        bone.keyframe_insert('rotation_quaternion',frame=frame,group=bone_name)
action=rig.animation_data.action
action.name='Volley scissor'
action.use_fake_user=True
samples=[]
for frame in range(volley_keys[-1][0]+1):
    scene.frame_set(frame)
    angles=[]
    for bone_name,axis in volley_channels:
        bone=rig.pose.bones[bone_name]
        local=bone.bone.matrix_local.to_quaternion().inverted() @ Vector(axis)
        q=bone.rotation_quaternion
        angles.append(round(2*math.atan2(Vector((q.x,q.y,q.z)).dot(local),q.w),6))
    samples.append(angles)
data['volley']=samples
# In rig space this control is relative to the lead shoe; contact is frame four.
target=bpy.data.objects.new('Serve rear ankle relative to lead',None)
scene.collection.objects.link(target)
target.empty_display_size=.08
serve_keys=[(0,.17,.04,.015),(4,.17,.035,.015),(9,.17,.035,.02),
            (15,.33,.015,.08),(20,.42,.025,.105),(24,.42,.04,.10),
            (28,.40,.05,.085),(32,.36,.05,.06),(38,.29,.04,.025)]
for f,lateral,depth,height in serve_keys:
    target.location=(lateral,-depth,height)
    target.keyframe_insert('location',frame=f)
target.animation_data.action.name='Serve rear shoe path'
samples=[]
for f in range(serve_keys[-1][0]+1):
    scene.frame_set(f)
    x,y,z=target.location
    samples.append([round(v,6) for v in (x,z,-y)])
data['serveFeet']=samples
# Last traveling volley step. X is the distance between ankles along travel,
# Z is trailing heel clearance, and Y blends the step in and out of the clip.
step=bpy.data.objects.new('Traveling volley step',None)
scene.collection.objects.link(step)
step.empty_display_size=.08
step_keys=[(0,.28,0,0),(4,.47,.07,.68),(8,.64,.12,1),
           (11,.65,.13,1),(12,.64,.125,1),(13,.58,.11,1),(14,.50,.09,1),
           (15,.40,.07,1),(16,.29,.045,1),(17,.18,.025,1),
           (18,.15,.016,.47),(19,.16,.011,.33),(20,.18,.006,.15),(21,.20,0,0)]
for f,width,height,weight in step_keys:
    step.location=(width,weight,height)
    step.keyframe_insert('location',frame=f)
step.animation_data.action.name='Last step into the volley'
samples=[]
for f in range(step_keys[-1][0]+1):
    scene.frame_set(f)
    width,weight,height=step.location
    samples.append([round(v,6) for v in (width,height,weight)])
data['volleyStep']=samples
output.write_text('const rallyMotion = '+json.dumps(data,separators=(',',':'))+';\n')
scene.frame_start=0
scene.frame_end=78
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(study.resolve()))
