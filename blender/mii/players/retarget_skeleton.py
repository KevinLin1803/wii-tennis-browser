"""Retarget the 28-bone Wii Sports style tennis skeleton clips onto the
11-bone Mii tennis rig used by the game.

Run from the repository root:
    blender -b -P blender/mii/players/retarget_skeleton.py

Source: tennis_skeleton_male_armless.glb (the female export has identical
motion). Output: models/mii/Skeleton_Animations.glb (armature + clips only).

Mapping (both rigs face -Y in Blender, left side at +X):
    skl_root position     -> torso position
    chest                 -> torso
    head                  -> head
    leg_*1 / leg_*2       -> thigh.* / shin.*  (two-bone IK onto the source ankle)
    ankle_*               -> shoe.*
    wrist_* + finger_*1   -> hand.* (floating hand at the palm centre)
The source has no racket bone. While both hands hold the racket (wrists 2.0
units apart) the racket points from the right palm to the left palm; once
the left hand lets go the racket stays fixed in the right hand.
"""
import bpy, sys
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT.parent / 'Glb pipeline/exports/tennis/tennis_skeleton_male_armless.glb'
RIG = ROOT / 'models/mii/Tennis_Animations.glb'
OUTPUT = ROOT / 'models/mii/Skeleton_Animations.glb'
for i, a in enumerate(sys.argv):
    if a == '--source': SOURCE = Path(sys.argv[i + 1])
    if a == '--output': OUTPUT = Path(sys.argv[i + 1])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24

def import_armature(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    return next(o for o in new if o.type == 'ARMATURE'), new

src, _ = import_armature(SOURCE)
src_actions = [a for a in bpy.data.actions]
dst, dst_objects = import_armature(RIG)
# Drop the rig file's own clips so only the retargeted ones are exported.
if dst.animation_data:
    for t in list(dst.animation_data.nla_tracks): dst.animation_data.nla_tracks.remove(t)
for a in list(bpy.data.actions):
    if a not in src_actions: bpy.data.actions.remove(a)

S, D = src.pose.bones, dst.pose.bones
def set_action(obj, act):
    obj.animation_data.action = act
    if act is not None and act.slots: obj.animation_data.action_slot = act.slots[0]

# ---- Rest poses -----------------------------------------------------------
racket_parts = {}
for o in dst_objects:
    if o.type == 'MESH' and o.name.split('.')[0] in ('Racket frame', 'Racket grip'):
        racket_parts[o.name.split('.')[0]] = o
set_action(src, None); dst.animation_data_create(); set_action(dst, None)
for pb in list(S) + list(D):
    pb.rotation_mode = 'QUATERNION'; pb.matrix_basis.identity()
bpy.context.view_layer.update()
rest_s = {pb.name: pb.matrix.copy() for pb in S}
rest_d = {pb.name: pb.matrix.copy() for pb in D}

# Uniform scale + floor offset: skl_root -> torso height, ankle -> shoe height.
scale = (rest_d['torso'].translation.z - rest_d['shoe.L'].translation.z) / \
        (rest_s['skl_root'].translation.z - rest_s['ankle_l'].translation.z)
lift = rest_d['shoe.L'].translation.z - rest_s['ankle_l'].translation.z * scale
def P(v): return v * scale + Vector((0, 0, lift))

def seg(a, b): return (rest_d[b].translation - rest_d[a].translation).length
UPPER, LOWER = seg('thigh.L', 'shin.L'), seg('shin.L', 'shoe.L')

# Racket axis and string-bed normal in the hand.R bone frame.
dg = bpy.context.evaluated_depsgraph_get()
hand_inv = (dst.matrix_world @ rest_d['hand.R']).inverted()
def local_points(o):
    e = o.evaluated_get(dg); m = e.to_mesh()
    pts = [hand_inv @ (o.matrix_world @ v.co) for v in m.vertices]; e.to_mesh_clear(); return pts
frame_pts, grip_pts = local_points(racket_parts['Racket frame']), local_points(racket_parts['Racket grip'])
centre = sum(frame_pts, Vector()) / len(frame_pts)
grip = sum(grip_pts, Vector()) / len(grip_pts)
axis_l = (centre - grip).normalized()
# Smallest spread across the frame = string-bed normal.
cov = Matrix(((0,) * 3,) * 3)
for p in frame_pts:
    d = p - centre
    for i in range(3):
        for j in range(3): cov[i][j] += d[i] * d[j]
n = Vector((1, 0, 0)).cross(axis_l).normalized()
for _ in range(60):  # inverse iteration for the smallest eigenvector, kept perpendicular to the axis
    n = (cov.inverted_safe() @ n); n -= axis_l * n.dot(axis_l); n.normalize()
normal_l = n
def basis(a, n):
    a = a.normalized(); n = (n - a * n.dot(a)).normalized()
    return Matrix((a, n, a.cross(n))).transposed()
racket_l = basis(axis_l, normal_l)

def rot(m): return m.to_3x3().normalized()
def delta(name, now): return rot(now[name]) @ rot(rest_s[name]).inverted()
# Palm-down at rest in the source T-pose: the palm normal in wrist space.
palm_r = rot(rest_s['wrist_r']).inverted() @ Vector((0, 0, -1))

def palm_centre(now, side):
    w, f = now['wrist_' + side].translation, now['finger_%s1' % side].translation
    return P(w + (f - w) * .5)

def holding(now):
    return abs((now['wrist_r'].translation - now['wrist_l'].translation).length - 2.0) < .05

# Default grip offset (racket axis in wrist_r space) from the ready stance.
def sample(act):
    set_action(src, act)
    f0, f1 = (int(round(x)) for x in act.frame_range)
    frames = []
    for f in range(f0, f1 + 1):
        scene.frame_set(f); frames.append({pb.name: pb.matrix.copy() for pb in S})
    return f0, frames

def grip_axis(now):
    return rot(now['wrist_r']).inverted() @ (palm_centre(now, 'l') - palm_centre(now, 'r')).normalized()

ready = next(a for a in src_actions if a.name == 'ready_stance')
DEFAULT_GRIP = sum((grip_axis(n) for n in sample(ready)[1] if holding(n)), Vector()).normalized()

def aim(R, from_axis_world, to_dir):
    return from_axis_world.rotation_difference(to_dir).to_matrix() @ R

def solve_frame(now):
    pose = {}
    def put(name, R, head=None):
        pb = D[name]
        if head is None: head = pb.matrix.translation.copy()
        pb.matrix = Matrix.Translation(head) @ R.to_4x4()
    put('root', rot(rest_d['root']), rest_d['root'].translation)
    bpy.context.view_layer.update()
    put('torso', delta('chest', now) @ rot(rest_d['torso']), P(now['skl_root'].translation))
    bpy.context.view_layer.update()
    put('head', delta('head', now) @ rot(rest_d['head']))
    # Legs: rotate like the source, then two-bone IK so the ankle lands where the source ankle is.
    goals = {}
    for s, d in (('l', 'L'), ('r', 'R')):
        hip = D['thigh.' + d].matrix.translation.copy()
        ankle = P(now['ankle_' + s].translation)
        hs, ks = P(now['leg_%s1' % s].translation), P(now['leg_%s2' % s].translation)
        line = (ankle - hip); dist = min(max(line.length, abs(UPPER - LOWER) + 1e-4), UPPER + LOWER - 1e-4)
        line.normalize()
        sl = (P(now['ankle_' + s].translation) - hs).normalized()
        pole = (ks - hs); pole -= sl * pole.dot(sl)
        if pole.length < 1e-4: pole = rot(D['torso'].matrix) @ Vector((0, -1, 0))
        pole -= line * pole.dot(line); pole.normalize()
        along = (UPPER * UPPER - LOWER * LOWER + dist * dist) / (2 * dist)
        knee = hip + line * along + pole * max(0, UPPER * UPPER - along * along) ** .5
        R = delta('leg_%s1' % s, now) @ rot(rest_d['thigh.' + d])
        put('thigh.' + d, aim(R, R.col[1], (knee - hip).normalized()), hip)
        goals[d] = (knee, hip + line * dist)
    bpy.context.view_layer.update()
    for s, d in (('l', 'L'), ('r', 'R')):
        knee, ankle = goals[d]
        R = delta('leg_%s2' % s, now) @ rot(rest_d['shin.' + d])
        put('shin.' + d, aim(R, R.col[1], (ankle - knee).normalized()))
    bpy.context.view_layer.update()
    for s, d in (('l', 'L'), ('r', 'R')):
        put('shoe.' + d, delta('ankle_' + s, now) @ rot(rest_d['shoe.' + d]))
    # Hands
    put('hand.L', delta('wrist_l', now) @ rot(rest_d['hand.L']), palm_centre(now, 'l'))
    wr = rot(now['wrist_r'])
    a = wr @ now['_grip']
    if holding(now): a = (palm_centre(now, 'l') - palm_centre(now, 'r')).normalized()
    nrm = wr @ palm_r
    if abs(nrm.dot(a)) > .95: nrm = wr @ Vector((0, 0, 1))
    put('hand.R', basis(a, nrm) @ racket_l.inverted(), palm_centre(now, 'r'))
    bpy.context.view_layer.update()
    return {pb.name: pb.matrix_basis.copy() for pb in D}

def grip_track(frames):
    hold = [i for i, n in enumerate(frames) if holding(n)]
    if not hold:
        for n in frames: n['_grip'] = DEFAULT_GRIP.copy()
        return
    for i, n in enumerate(frames):
        before = [h for h in hold if h <= i]; after = [h for h in hold if h >= i]
        if before and after and before[-1] != after[0]:
            t = (i - before[-1]) / (after[0] - before[-1])
            n['_grip'] = grip_axis(frames[before[-1]]).lerp(grip_axis(frames[after[0]]), t).normalized()
        else:
            n['_grip'] = grip_axis(frames[(before or after)[-1 if before else 0]])

clips = {act.name: sample(act) for act in src_actions}
# One continuous serve for the game: the toss runs straight into the overhead swing.
toss, swing = clips['serve_ball_toss'][1], clips['serve_swing_overhead'][1]
seam = max((toss[-1][b].translation - swing[0][b].translation).length for b in ('wrist_r', 'skl_root', 'ankle_l'))
print('RETARGET serve seam gap (source units) %.3f' % seam)
clips['serve'] = (0, toss + swing[1:])

def contact_frame(frames):
    """Frame where the racket palm moves fastest: the swing's contact."""
    pts = [palm_centre(n, 'r') for n in frames]
    speeds = [(pts[i] - pts[i - 1]).length for i in range(1, len(pts))]
    return speeds.index(max(speeds)) + 1 if speeds else 0

report = []
for name, (f0, frames) in clips.items():
    grip_track(frames)
    set_action(src, None)
    out = []
    for now in frames: out.append(solve_frame(now))
    act = type('Clip', (), {'name': name})
    action = bpy.data.actions.new(act.name)
    action.use_fake_user = True
    set_action(dst, action)
    prev = {}
    for i, basis_pose in enumerate(out):
        for name, M in basis_pose.items():
            pb = D[name]
            loc, q, sc = M.decompose()
            if name in prev: q.make_compatible(prev[name])
            prev[name] = q
            pb.location, pb.rotation_quaternion, pb.scale = loc, q, sc
            for path in ('location', 'rotation_quaternion', 'scale'):
                pb.keyframe_insert(path, frame=f0 + i)
    set_action(dst, None)
    track = dst.animation_data.nla_tracks.new(); track.name = act.name
    track.strips.new(act.name, f0, action)
    report.append((act.name, len(frames), (len(frames) - 1) / scene.render.fps, contact_frame(frames)))

# Export only the armature with its clips.
for o in list(bpy.data.objects):
    if o is not dst: bpy.data.objects.remove(o, do_unlink=True)
for a in src_actions: bpy.data.actions.remove(a)
bpy.ops.object.select_all(action='DESELECT'); dst.select_set(True)
bpy.context.view_layer.objects.active = dst
bpy.ops.export_scene.gltf(filepath=str(OUTPUT), use_selection=True, export_animations=True,
                          export_animation_mode='NLA_TRACKS', export_force_sampling=True,
                          export_optimize_animation_size=False, export_skins=True)
print('RETARGET scale %.4f lift %.4f racket axis %s normal %s' % (scale, lift, tuple(round(v, 3) for v in axis_l), tuple(round(v, 3) for v in normal_l)))
for name, n, dur, hit in report:
    print('RETARGET %-32s frames %3d  %.3fs  fastest racket frame %2d (%.3fs)' % (name, n, dur, hit, hit / scene.render.fps))
