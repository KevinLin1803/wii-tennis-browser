"""Run on You.blend with Blender -b -P this_file -- OUTPUT_JS STUDY_BLEND."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

output, study = map(Path, sys.argv[sys.argv.index("--") + 1:])
rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
rig.animation_data_clear()
body = rig.pose.bones["torso"]
wrist = rig.pose.bones["hand.R"]
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, 59
# One second from the setup footage. The shoulders travel sideways once as the
# knees dip twice; the wrist leads the second dip.
keys = [(0,3,2,3), (6,1,-1,0), (12,0,0,-2), (18,0,3,1),
        (24,0,4,3), (30,-2,1,0), (36,-3,-1,-2), (42,-3,0,-3),
        (48,-1,2,0), (54,2,4,4), (60,3,2,3)]
body_axis = body.bone.matrix_local.to_quaternion().inverted() @ Vector((0,1,0))
wrist_axis = wrist.bone.matrix_local.to_quaternion().inverted() @ Vector((0,1,0))
up = body.bone.matrix_local.to_quaternion().inverted() @ Vector((0,0,1))
for frame, sideways, dip, wag in keys:
    body.rotation_quaternion = Quaternion(body_axis, math.radians(sideways))
    body.location = up * ((1.5-dip)/75)
    wrist.rotation_quaternion = Quaternion(wrist_axis, math.radians(wag))
    for bone, channel in [(body,"location"), (body,"rotation_quaternion"), (wrist,"rotation_quaternion")]:
        bone.keyframe_insert(channel, frame=frame, group=bone.name)
rig.animation_data.action.name = "Opening ready sway"
samples = []
for frame in range(60):
    scene.frame_set(frame)
    def angle(bone, axis):
        q = bone.rotation_quaternion
        return 2*math.atan2(Vector((q.x,q.y,q.z)).dot(axis), q.w)
    samples.append([round(v,6) for v in (angle(body, body_axis),body.location.dot(up),angle(wrist,wrist_axis))])
output.write_text("// Baked at 60 fps by blender/mii/players/bake_lineup.py.\nconst lineupMotion = "
                  + json.dumps(samples, separators=(",", ":")) + ";\n")
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(study.resolve()))
