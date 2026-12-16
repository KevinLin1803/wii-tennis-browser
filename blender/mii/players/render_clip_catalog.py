"""Render every animation clip in a GLB to its own 30 fps MP4 for review.

    blender -b -P blender/mii/players/render_clip_catalog.py -- <file.glb> <out_dir> [--stick]

--stick draws the armature as capsules (for skeleton-only files with no mesh).
Each video shows a front three-quarter view and a side view, with the clip
name and frame counter burned in.
"""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = Path(args[0]), Path(args[1])
STICK = '--stick' in args
ONLY = args[args.index('--only') + 1].split(',') if '--only' in args else None
OUT.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(SRC))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
clips = sorted(bpy.data.actions, key=lambda a: a.name.lower())
if arm.animation_data:
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
else:
    arm.animation_data_create()

def set_clip(a):
    arm.animation_data.action = a
    if a.slots: arm.animation_data.action_slot = a.slots[0]

# Rest pose height sets the framing.
set_clip(clips[0]); arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
heads = [arm.matrix_world @ pb.head for pb in arm.pose.bones]
height = max(h.z for h in heads) - min(0, min(h.z for h in heads))
unit = height / 10

def material(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m

if STICK:
    bone_mat, joint_mat = material('bone', (.85, .85, .9)), material('joint', (.95, .55, .2))
    left_mat, right_mat = material('left', (.3, .6, 1)), material('right', (1, .35, .35))
    for pb in arm.pose.bones:
        b = pb.bone
        mat = left_mat if b.name.endswith(('_l', '_l1', '_l2', '.L')) else right_mat if b.name.endswith(('_r', '_r1', '_r2', '.R')) else bone_mat
        if b.name in ('all_root',): continue
        # One capsule from this joint to every child joint (hips fan out to both legs).
        tails = [c.head_local for c in b.children] or [b.tail_local]
        parts = []
        for tail in tails:
            if (tail - b.head_local).length < unit * .05: continue
            length = (tail - b.head_local).length
            bpy.ops.mesh.primitive_cylinder_add(radius=unit * .12, depth=length, vertices=10)
            cyl = bpy.context.object; cyl.data.materials.append(mat)
            d = (tail - b.head_local).normalized()
            cyl.rotation_mode = 'QUATERNION'; cyl.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
            cyl.location = (b.head_local + d * length / 2); parts.append(cyl)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=unit * (.6 if b.name == 'head' else .18), segments=12, ring_count=8)
        sph = bpy.context.object; sph.location = b.head_local + (Vector((0, 0, unit * .6)) if b.name == 'head' else Vector())
        sph.data.materials.append(joint_mat); parts.append(sph)
        for o in parts:
            wm = o.matrix_world.copy()
            o.parent, o.parent_type, o.parent_bone = arm, 'BONE', b.name
            bpy.context.view_layer.update(); o.matrix_world = wm

# Floor grid so travel and foot plants are visible.
bpy.ops.mesh.primitive_plane_add(size=unit * 40)
floor = bpy.context.object; floor.data.materials.append(material('floor', (.25, .4, .25)))
for i in range(-10, 11):
    for axis in (0, 1):
        bpy.ops.mesh.primitive_cube_add(size=1)
        line = bpy.context.object; line.data.materials.append(material('line', (.9, .9, .85)))
        line.scale = (unit * 40 if axis else unit * .03, unit * .03 if axis else unit * 40, unit * .005)
        line.location = (0 if axis else i * unit * 2, i * unit * 2 if axis else 0, unit * .006)

# Two cameras rendered side by side through two scenes sharing objects is heavy;
# instead render twice and stack with ffmpeg.
target = Vector((0, 0, height * .45))
def camera(name, loc):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); scene.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = height * 1.7
    cam.location = loc; cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = (target - loc).to_track_quat('-Z', 'Y'); return cam
# Characters face -Y in Blender.
front = camera('front', Vector((height * .9, -height * 2.2, height * .75)))
side = camera('side', Vector((height * 2.4, 0, height * .5)))

text_mat = material('text', (1, 1, 1))
def label(cam):
    bpy.ops.object.text_add(); t = bpy.context.object; t.data.materials.append(text_mat)
    t.data.size = height * .07; t.parent = cam
    t.location = (-height * .8, height * .7, -1); t.rotation_euler = (0, 0, 0); return t

scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'; scene.display.shading.color_type = 'MATERIAL'
scene.render.resolution_x = scene.render.resolution_y = 540
scene.render.fps = 30
scene.render.image_settings.file_format = 'PNG'

import subprocess, shutil, tempfile
for clip in clips:
    if ONLY and clip.name not in ONLY: continue
    set_clip(clip)
    f0, f1 = clip.frame_range
    src_fps = 24
    seconds = (f1 - f0) / src_fps
    frames = max(1, round(seconds * 30))
    tmp = Path(tempfile.mkdtemp())
    for cam in (front, side):
        scene.camera = cam
        txt = label(cam)
        for i in range(frames + 1):
            t = i / 30
            scene.frame_set(int(f0 + t * src_fps), subframe=(f0 + t * src_fps) % 1)
            txt.data.body = '%s  %s  %.2fs / %.2fs' % (clip.name, cam.name, t, seconds)
            scene.render.filepath = str(tmp / ('%s_%04d.png' % (cam.name, i)))
            bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(txt, do_unlink=True)
    out = OUT / (clip.name + '.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', str(tmp / 'front_%04d.png'),
                    '-framerate', '30', '-i', str(tmp / 'side_%04d.png'),
                    '-filter_complex', '[0:v][1:v]hstack=inputs=2',
                    '-r', '30', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', str(out)], check=True)
    # Contact sheet: 8 evenly spaced front frames for quick review.
    picks = [round(k * frames / 7) for k in range(8)]
    sheet = OUT / (clip.name + '_sheet.png')
    inputs = []
    for k in picks: inputs += ['-i', str(tmp / ('front_%04d.png' % k))]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inputs, '-filter_complex',
                    ''.join('[%d:v]' % k for k in range(8)) + 'xstack=inputs=8:layout=0_0|w0_0|w0+w1_0|w0+w1+w2_0|0_h0|w0_h0|w0+w1_h0|w0+w1+w2_h0,scale=1080:-1',
                    str(sheet)], check=True)
    shutil.rmtree(tmp)
    print('CATALOG', clip.name, '%.2fs' % seconds, out)
