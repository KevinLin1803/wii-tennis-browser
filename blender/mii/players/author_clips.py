"""Author edited and new tennis clips from the existing ones, then save them to male/ for rebind_players.py.

    blender -b -P blender/mii/players/author_clips.py

Every clip is built from poses already in the reference clips (originals kept in male_original/), blended
per bone (location and scale linearly, rotation by the shortest slerp), keyed on every 24 fps frame so it
plays at its own speed with no held frames:
  forehand, backhand  : unchanged up to the high finish, then a continuous ease into the ready_stance carry
                        (the original sags across the hips / whips back across the body).
  volley_forehand/backhand : a short punch - ready_stance_low, to the stroke's contact pose, a short push
                        through, then back to ready_stance_low (about 0.5 s).
"""
import bpy, math
from pathlib import Path
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[3]
SRC, OUT, FPS = ROOT / 'male_original', ROOT / 'male', 24

def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(SRC / f'tennis_male_{name}.glb'))
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    return arm, arm.animation_data.action

def curves(act):
    lay = act.layers[0].strips[0].channelbag(act.slots[0])
    return list(lay.fcurves)

def sampler(name):
    """pose(t) -> {bone: (loc, quat, scale)} read straight from the clip's curves."""
    arm, act = load(name)
    cs = {}
    for c in curves(act):
        bone = c.data_path.split('"')[1]; prop = c.data_path.split('.')[-1]
        cs.setdefault(bone, {}).setdefault(prop, {})[c.array_index] = c
    dur = act.frame_range[1] / FPS
    def at(f):
        out = {}
        for bone, props in cs.items():
            def vec(prop, n, default):
                return [props[prop][i].evaluate(f) if prop in props and i in props[prop] else default[i] for i in range(n)]
            out[bone] = (Vector(vec('location', 3, (0, 0, 0))), Quaternion(vec('rotation_quaternion', 4, (1, 0, 0, 0))).normalized(), Vector(vec('scale', 3, (1, 1, 1))))
        return out
    # Copy the poses out now (at 240 samples a second): the clip's data is freed when the next file loads.
    step = 10
    table = [at(i / step) for i in range(int(dur * FPS * step) + 1)]
    def pose(t):
        return table[min(len(table) - 1, max(0, round(t * FPS * step)))]
    return pose, dur

def mix(a, b, k):
    out = {}
    for bone in a:
        la, qa, sa = a[bone]; lb, qb, sb = b.get(bone, a[bone])
        if qa.dot(qb) < 0: qb = -qb
        out[bone] = (la.lerp(lb, k), qa.slerp(qb, k), sa.lerp(sb, k))
    return out

ease = lambda k: k * k * (3 - 2 * k)

def save(name, frames):
    arm, act = load('ready_stance')
    bpy.data.actions.remove(act)
    for o in list(bpy.data.objects):
        if o.type != 'ARMATURE': bpy.data.objects.remove(o, do_unlink=True)
    new = bpy.data.actions.new(name)
    arm.animation_data.action = new
    for f, pose in enumerate(frames):
        for bone, (l, q, s) in pose.items():
            pb = arm.pose.bones.get(bone)
            if pb is None: continue
            pb.rotation_mode = 'QUATERNION'
            pb.location, pb.rotation_quaternion, pb.scale = l, q, s
            for prop in ('location', 'rotation_quaternion', 'scale'): pb.keyframe_insert(prop, frame=f)
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 0, len(frames) - 1
    bpy.ops.export_scene.gltf(filepath=str(OUT / f'tennis_male_{name}.glb'), export_format='GLB',
                              export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True)
    print('AUTHORED', name, len(frames), 'frames', round((len(frames) - 1) / FPS, 3), 's')

fh, fh_d = sampler('forehand')
bh, bh_d = sampler('backhand')
rs, _ = sampler('ready_stance')
idle, idle_d = sampler('idle_stand')

def carry_arms(base, k):
    """base pose with arms/hands blended k of the way to the idle stand's racket-up arms (t=1.0)."""
    up = idle(1.0); out = dict(base)
    for bone in base:
        if bone.startswith(('arm_', 'wrist_', 'finger_')) and bone in up:
            out[bone] = mix({bone: base[bone]}, {bone: up[bone]}, k)[bone]
    return out
rl, _ = sampler('ready_stance_low')
low = rl(0)
CARRY_K = 1.0
# ready_carry: the ready stance (all 1 s of it, so the knees still bounce) with the racket held up in front.
save('ready_carry', [carry_arms(rs(f / FPS), CARRY_K) for f in range(round(1.0 * FPS) + 1)])
carry = carry_arms(rs(0), CARRY_K)

def finish_into_carry(stroke, dur, finish):
    """Original frames up to the high finish, then an eased move into the ready carry, ending on the clip's last frame."""
    # Through a via pose (the finish body with the racket-up arms) so the racket stays up instead of dipping low.
    last = round(dur * FPS); fin = round(finish * FPS); end = stroke(finish); via = carry_arms(end, 1.0)
    mid = fin + (last - fin) // 2
    def after(f):
        if f <= mid: return mix(end, via, ease((f - fin) / (mid - fin)))
        return mix(via, carry, ease((f - mid) / (last - mid)))
    return [stroke(f / FPS) if f <= fin else after(f) for f in range(last + 1)]

save('forehand', finish_into_carry(fh, fh_d, .21))
save('backhand', finish_into_carry(bh, bh_d, .42))

def punch(stroke, contact, through, n_in, n_through, n_back):
    """ready_stance_low -> contact pose (frame n_in) -> short push through -> back to ready_stance_low."""
    hit, push = stroke(contact), stroke(through)
    frames = [mix(low, hit, ease(f / n_in)) for f in range(n_in)]
    frames += [mix(hit, push, ease(f / n_through)) for f in range(n_through)]
    frames += [mix(push, low, ease(f / n_back)) for f in range(n_back + 1)]
    return frames

save('volley_forehand', punch(fh, .035, .10, 2, 3, 7))   # contact at 2/24 = 0.083 s
save('volley_backhand', punch(bh, .14, .20, 3, 3, 7))    # contact at 3/24 = 0.125 s

