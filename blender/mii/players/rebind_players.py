"""Rebind the four Mii tennis players onto the 28-bone tennis skeleton so the
labelled clips in male/ play on them 1:1, then (optionally) render a review reel.

    blender -b -P blender/mii/players/rebind_players.py -- [--render]

Inputs : models/mii/players/{You,Pip,Rook,Tess}.glb (meshes on the old 11-bone rig)
         male/tennis_male_<clip>.glb                   (one labelled clip per file)
Outputs: models/mii/players-skeleton/<Player>.glb     (meshes + skeleton + all clips)
         evidence/rebound/<clip>.mp4 and rebound-reel.mp4 (with --render)

Every mesh keeps its geometry, UVs, materials and textures. Each part is moved
from its old-rig rest place to the matching place on the new skeleton's rest
pose and re-weighted to the new bone:
    Tennis shirt, Collar  -> chest        Rounded pelvis -> hip
    head, hair, face      -> head         Flexible leg   -> leg_*1 / leg_*2
    Tennis shoe, Sole     -> ankle_*      racket hand + racket -> wrist_r
The skeleton keeps its own units; the Armature node carries the scale to metres.
The racket is fixed in the right hand at the angle the two-handed ready stance
implies (racket pointing from the right palm to the left palm).
"""
import bpy
import re, sys, glob, math, subprocess, shutil, tempfile
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[3]
CLIPS = sorted(glob.glob(str(ROOT / 'male' / 'tennis_male_*.glb')))
PLAYERS = ['You', 'Pip', 'Rook', 'Tess']
OUT = ROOT / 'models/mii/players-skeleton'
VIDEO = ROOT / 'evidence/rebound'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
RENDER = '--render' in argv
ONLY = argv[argv.index('--only') + 1].split(',') if '--only' in argv else None

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24  # the importer converts clip seconds to frames at this rate

def imported(path):
    before, acts = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(path))
    return [o for o in bpy.data.objects if o not in before], [a for a in bpy.data.actions if a not in acts]

def set_action(obj, act):
    obj.animation_data_create(); obj.animation_data.action = act
    if act is not None and act.slots: obj.animation_data.action_slot = act.slots[0]

def rot(m): return m.to_3x3().normalized()

# ---- Skeleton and clips -----------------------------------------------------
skel, clips = None, {}
for path in CLIPS:
    objs, acts = imported(path)
    arm = next(o for o in objs if o.type == 'ARMATURE')
    name = Path(path).stem.replace('tennis_male_', '')
    act = acts[0]; act.name = name; act.use_fake_user = True; clips[name] = act
    if skel is None: skel = arm; skel.name = 'TennisSkeleton'
    else:
        for o in objs: bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions):
    if a not in clips.values(): bpy.data.actions.remove(a)
S = skel.pose.bones

def rest_pose(arm):
    set_action(arm, None)
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.matrix_basis.identity()
    bpy.context.view_layer.update()

def palm(pose, side):  # floating hand centre: halfway from wrist to the finger root
    w, f = pose['wrist_' + side].translation, pose['finger_%s1' % side].translation
    return w + (f - w) * .5

# Grip: racket direction and string normal in wrist_r space, from the ready stance.
set_action(skel, clips['ready_stance'])
axes = []
f0, f1 = (int(x) for x in clips['ready_stance'].frame_range)
for f in range(f0, f1 + 1):
    scene.frame_set(f)
    pose = {pb.name: pb.matrix.copy() for pb in S}
    if abs((pose['wrist_r'].translation - pose['wrist_l'].translation).length - 2.0) < .005:
        axes.append(rot(pose['wrist_r']).inverted() @ (palm(pose, 'l') - palm(pose, 'r')).normalized())
GRIP_AXIS = sum(axes, Vector()).normalized()
rest_pose(skel)
SREST = {pb.name: pb.matrix.copy() for pb in S}
PALM_NORMAL = rot(SREST['wrist_r']).inverted() @ Vector((0, 0, -1))  # palm faces down in the T-pose
print('REBIND grip from %d two-hand frames, axis %s' % (len(axes), tuple(round(v, 3) for v in GRIP_AXIS)))

NEW_BONE = {'torso': 'chest', 'head': 'head', 'thigh.L': 'leg_l1', 'shin.L': 'leg_l2', 'shoe.L': 'ankle_l',
            'thigh.R': 'leg_r1', 'shin.R': 'leg_r2', 'shoe.R': 'ankle_r', 'hand.L': 'wrist_l', 'hand.R': 'wrist_r'}

def basis(a, n):
    a = a.normalized(); n = (n - a * n.dot(a)).normalized()
    return Matrix((a, n, a.cross(n))).transposed()

def racket_frame(old, meshes):
    """Racket axis (grip -> head centre) and string normal in the old hand.R bone frame."""
    inv = (old.matrix_world @ old.pose.bones['hand.R'].matrix).inverted()
    def pts(stem):
        o = next(m for m in meshes if m.name.split('.')[0] == stem)
        return [inv @ (o.matrix_world @ v.co) for v in o.data.vertices]
    frame, grip = pts('Racket frame'), pts('Racket grip')
    c, g = sum(frame, Vector()) / len(frame), sum(grip, Vector()) / len(grip)
    axis = (c - g).normalized()
    cov = Matrix(((0,) * 3,) * 3)
    for p in frame:
        d = p - c
        for i in range(3):
            for j in range(3): cov[i][j] += d[i] * d[j]
    n = Vector((1, 0, 0)).cross(axis).normalized()
    for _ in range(60): n = cov.inverted_safe() @ n; n -= axis * n.dot(axis); n.normalize()
    return basis(axis, n)

players = {}
for index, player in enumerate(PLAYERS):
    objs, acts = imported(ROOT / 'models/mii/players' / (player + '.glb'))
    for a in acts: bpy.data.actions.remove(a)
    old = next(o for o in objs if o.type == 'ARMATURE')
    meshes = [o for o in objs if o.type == 'MESH']
    rest_pose(old)
    WO = {pb.name: old.matrix_world @ pb.matrix for pb in old.pose.bones}

    # New skeleton copy, scaled so skl_root sits at the old torso height and the ankles at the old shoe height.
    arm = skel.copy(); arm.data = skel.data.copy(); arm.name = player + '_Skeleton'
    scene.collection.objects.link(arm); arm.animation_data_clear()
    scale = (WO['torso'].translation.z - WO['shoe.L'].translation.z) / \
            (SREST['skl_root'].translation.z - SREST['ankle_l'].translation.z)
    lift = WO['shoe.L'].translation.z - SREST['ankle_l'].translation.z * scale
    arm.scale = (scale,) * 3; arm.location = (0, 0, lift)
    rest_pose(arm)
    W = {pb.name: arm.matrix_world @ pb.matrix for pb in arm.pose.bones}

    # Where each old bone's frame should sit on the new skeleton's rest pose.
    T = {'torso': WO['torso'], 'head': WO['head']}
    for s, d in (('l', 'L'), ('r', 'R')):
        for o_from, o_to, n_from, n_to in (('thigh.', 'shin.', 'leg_%s1', 'leg_%s2'), ('shin.', 'shoe.', 'leg_%s2', 'ankle_%s')):
            d_old = (WO[o_to + d].translation - WO[o_from + d].translation).normalized()
            d_new = (W[n_to % s].translation - W[n_from % s].translation).normalized()
            T[o_from + d] = Matrix.Translation(W[n_from % s].translation) @ \
                (d_old.rotation_difference(d_new).to_matrix() @ rot(WO[o_from + d])).to_4x4()
        T['shoe.' + d] = Matrix.Translation(W['ankle_' + s].translation) @ rot(WO['shoe.' + d]).to_4x4()
    wr = rot(W['wrist_r'])
    T['hand.R'] = Matrix.Translation(palm(W, 'r')) @ \
        (basis(wr @ GRIP_AXIS, wr @ PALM_NORMAL) @ racket_frame(old, meshes).inverted()).to_4x4()
    T['hand.L'] = Matrix.Translation(palm(W, 'l')) @ rot(WO['hand.L']).to_4x4()
    MOVE = {b: T[b] @ WO[b].inverted() for b in T}

    for o in list(meshes):
        if not o.vertex_groups:
            bpy.data.objects.remove(o, do_unlink=True); meshes.remove(o); continue  # stray Icosphere
        if o.data.users > 1: o.data = o.data.copy()
        names = {g.index: g.name for g in o.vertex_groups}
        mw, mwi = o.matrix_world.copy(), o.matrix_world.inverted()
        weighted = [[(names[g.group], g.weight) for g in v.groups if g.weight > 1e-4] for v in o.data.vertices]
        used = {n for ws in weighted for n, _ in ws}
        if len(used) == 1:  # rigid part: transform the whole mesh (keeps normals right)
            o.data.transform(mwi @ MOVE[used.pop()] @ mw)
        else:
            for v, ws in zip(o.data.vertices, weighted):
                total = sum(w for _, w in ws)
                world = mw @ v.co
                v.co = mwi @ sum((MOVE[n] @ world * (w / total) for n, w in ws), Vector())
            o.data.update()
        target_for = dict(NEW_BONE)
        if o.name.split('.')[0] == 'Rounded pelvis': target_for['torso'] = 'hip'
        for g in list(o.vertex_groups):
            if g.name in target_for: g.name = target_for[g.name]
            else: o.vertex_groups.remove(g)  # empty groups for bones the part never used
        o.modifiers.clear()
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
        o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted()
    bpy.data.objects.remove(old, do_unlink=True)
    # The game re-aims old-rest racket and string mounts with this (Blender world, Z up).
    arm['rally_move_handR'] = [x for row in MOVE['hand.R'] for x in row]
    players[player] = (arm, meshes)

# ---- Export -----------------------------------------------------------------
OUT.mkdir(parents=True, exist_ok=True)
# Blender numbers repeated names (Head.001) across the four players; the game looks parts up by name.
base_name = {m: re.sub(r'\.\d{3}$', '', m.name) for _, meshes in players.values() for m in meshes}
for i, m in enumerate(base_name): m.name = 'tmp_part_%d' % i
for player, (arm, meshes) in players.items():
    for m in meshes: m.name = base_name[m]
    arm.animation_data_create()
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    for name, act in sorted(clips.items()):
        tr = arm.animation_data.nla_tracks.new(); tr.name = name
        tr.strips.new(name, int(act.frame_range[0]), act)
    set_action(arm, None)
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    for m in meshes: m.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(filepath=str(OUT / (player + '.glb')), use_selection=True, export_animations=True,
                              export_animation_mode='NLA_TRACKS', export_force_sampling=True,
                              export_extras=True)
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    for m in meshes: m.name = 'tmp_' + base_name[m] + '_' + player
    print('REBIND exported', player)
bpy.data.objects.remove(skel, do_unlink=True)

if not RENDER: sys.exit(0)

# ---- Review reel ------------------------------------------------------------
LABEL = {
    'idle_stand': 'Upright, gentle sway (arms out)', 'ready_stance': 'Ready, racket in front, rocks side to side',
    'ready_stance_low': 'Low ready crouch', 'ready_turned_forehand': 'Turned, racket back - forehand side',
    'ready_turned_backhand': 'Turned, racket back - backhand side', 'forehand': 'Regular forehand',
    'backhand': 'Regular backhand', 'forehand_wide_lunge': 'Wide forehand - lunge', 'backhand_wide_lunge': 'Wide backhand - lunge',
    'serve_stance_holding_ball': 'Serve stance holding ball', 'serve_ball_toss': 'Serve - ball toss',
    'serve_swing_overhead': 'Serve - overhead swing', 'serve_swing_low': 'Serve - low swing',
    'shuffle_left_facing_front': 'Shuffle left, facing net', 'shuffle_left_facing_front_low': 'Shuffle left, facing net, low',
    'shuffle_right_facing_front': 'Shuffle right, facing net', 'shuffle_right_facing_front_low': 'Shuffle right, facing net, low',
    'shuffle_left_side_on': 'Shuffle left, side-on', 'shuffle_left_side_on_low': 'Shuffle left, side-on, low',
    'shuffle_right_side_on': 'Shuffle right, side-on', 'shuffle_right_side_on_low': 'Shuffle right, side-on, low',
    'celebrate_clap': 'Celebrate - clap', 'celebrate_jump': 'Celebrate - jump'}

spacing = 1.6
for i, (arm, _) in enumerate(players.values()):
    arm.location.x = (i - 1.5) * spacing

def mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb, 1); return m
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(mat('grass', (.12, .32, .1)))
for x in (-3, 3):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, x * .0 - 0.0, .001))
    line = bpy.context.object; line.scale = (8, .02, 1); line.location.y = x * .4
    line.data.materials.append(mat('line', (.9, .9, .85)))
world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.55, .65, .8, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); scene.collection.objects.link(sun)
sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(25))

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scene.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 8.4
target = Vector((0, 0, 1.05)); cam.location = Vector((1.6, -6, 2.5))
cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (target - cam.location).to_track_quat('-Z', 'Y')
scene.camera = cam
W_, H_ = 1280, 640
scene.render.resolution_x, scene.render.resolution_y = W_, H_
scene.render.engine = 'BLENDER_EEVEE'
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'

def text(body, size, y, colour):
    bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = body; t.data.size = size
    m = bpy.data.materials.new('t'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs['Color'].default_value = (*colour, 1); nt.links.new(e.outputs[0], o.inputs[0]); t.data.materials.append(m)
    t.parent = cam; t.visible_shadow = False; half = cam.data.ortho_scale / 2
    t.location = (-half + .12, half * H_ / W_ - y, -2); return t
for player, (arm, _) in players.items():  # name tag on the floor in front of each player
    bpy.ops.object.text_add(location=(arm.location.x - .18, -.55, .002)); tag = bpy.context.object
    tag.data.body = player; tag.data.size = .22; tag.data.materials.append(mat('tag', (1, 1, 1)))

VIDEO.mkdir(parents=True, exist_ok=True)
order = list(LABEL)
made = []
for name in order:
    if ONLY and name not in ONLY: continue
    act = clips[name]
    for arm, _ in players.values(): set_action(arm, act)
    f0, f1 = act.frame_range; seconds = (f1 - f0) / 24
    title = text(LABEL[name], .26, .42, (1, 1, 1))
    sub = text('clip: %s   (%.2f s, shown twice)' % (name, seconds), .14, .72, (.95, .95, .6))
    tmp = Path(tempfile.mkdtemp()); frames = round(seconds * 30)
    k = 0
    for rep in range(2):
        for i in range(frames + 1):
            t = i / 30
            scene.frame_set(int(f0 + t * 24), subframe=(t * 24) % 1)
            scene.render.filepath = str(tmp / ('%04d.png' % k)); k += 1
            bpy.ops.render.render(write_still=True)
    out = VIDEO / (name + '.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', str(tmp / '%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30', str(out)], check=True)
    shutil.rmtree(tmp); made.append(out)
    bpy.data.objects.remove(title, do_unlink=True); bpy.data.objects.remove(sub, do_unlink=True)
    print('REBIND rendered', name)
lst = VIDEO / 'list.txt'
lst.write_text(''.join("file '%s'\n" % p for p in made))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy',
                str(VIDEO / 'rebound-reel.mp4')], check=True)
lst.unlink()
print('REBIND reel', VIDEO / 'rebound-reel.mp4')
