# Rally Club - import Wii Mii bodies (male / female) for the browser game.
# Run: blender -b -P build_mii.py
# (On macOS, Blender's Metal GPU detection can crash inside sandboxes -
#  run it unsandboxed if that happens.)
#
# Source: models/mii/maleBody.fbx + femaleBody.fbx (the Wii Mii Channel
# body meshes from ~/Downloads, copied into the repo; .dae versions and
# env/shadow textures sit alongside them). The FBX files are the ones with
# the armature + per-vertex bone weights (hard 1.0 weights, one bone per
# vertex), the DAE exports have no usable weights.
#
# What this does, per gender:
#   1. Imports the FBX, drops the baked ground-shadow plane (the game has
#      its own shadows).
#   2. Applies the armature modifier + object transform, baking the
#      cm/Y-up source into metre/Z-up geometry (feet at z=0, neck at 1.2).
#   3. Splits the two source meshes (outer = torso+arms, pants = legs)
#      into rigid parts by (dominant) bone group: torso, neck, armL, armR,
#      legL, legR, shorts (male pelvis) / skirt (female dress).
#      Splitting is by whole faces, so no material-slot bookkeeping is
#      needed in the game: each part is its own object, tinted in JS.
#   4. Assigns named materials (shirt / skin / shorts) so a preview looks
#      right; the game re-tints every part per player anyway.
#   5. Exports models/mii/{male,female}Body.glb (glTF, Y-up, metres,
#      face toward +Z in Three.js, arms in the source T-pose - the game
#      pivots the arm meshes at the shoulders, exactly like its old
#      procedural arms).
#   6. Renders a front preview to blender/mii/preview_{male,female}.png
#      (Workbench, so it is fast and does not need Cycles).
#
# Mii_Tennis.glb (~/Downloads, Dec 2026 - a complete skinned tennis Mii
# study: head/face/hair, shirt, legs, shoes, ball hands and a racket,
# with a 2 s "Tennis pose study" clip) is baked the same way, but at the
# clip's first keyframe (the ready pose, all joints identity): the clip
# is a pose study (ready -> crouch/step/swing -> hold at the 0.5 s key),
# not a loopable idle, so the game keeps driving the baked parts with
# its own pivots instead of playing the clip. Output: tennisBody.glb,
# one object per source mesh, named exactly as in the source GLB.
import bpy
import os
from collections import Counter
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, "..", "..", "models", "mii")
MODELS = os.path.normpath(MODELS)

MATERIAL_HEX = {
    "shirt": "#2f6bff",
    "skin": "#f1c9a5",
    "shorts": "#14213d",
}

PART_MATERIAL = {
    "torso": "shirt",
    "skirt": "shorts",
    "shorts": "shorts",
    "neck": "skin",
    "armL": "skin",
    "armR": "skin",
    "legL": "skin",
    "legR": "skin",
}


def hexrgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1,)


def make_material(name, hx):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexrgb(hx)
    b.inputs["Roughness"].default_value = 0.6
    # Workbench previews use the viewport display colour, not the Principled
    # base colour, so set it too (sRGB values straight from the hex).
    h = hx.lstrip("#")
    m.diffuse_color = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (1,)
    return m


# Bone group -> part. `outer` is polygon2 (torso + arms), `pants` polygon1 (legs).
def part_for(group, outer, gender, face_center_x):
    if group.startswith("arm_l") or group.startswith("wrist_l"):
        return "armL"
    if group.startswith("arm_r") or group.startswith("wrist_r"):
        return "armR"
    if group == "chest":
        return "torso"
    if group == "head":
        return "neck"
    if group == "hip":
        if outer:
            # Female outer hip is the dress / skirt; male is the waist ring.
            return "skirt" if gender == "female" else "torso"
        # Male pants hip is the pelvis/shorts; female pants hip is the top
        # of the thighs under the skirt (skin).
        if gender == "male":
            return "shorts"
        return "legL" if face_center_x >= 0 else "legR"
    if group.startswith("foot_") or group.startswith("ankle_"):
        if outer:
            # Stray hem faces on the female outer mesh.
            return "skirt" if gender == "female" else "torso"
        return "legL" if "_l" in group else "legR"
    return None


def split_mesh(obj, gender):
    """Split obj into one new object per part, by whole faces (majority vote
    of the face's vertices' bone groups). Returns the new objects."""
    outer = obj.name == "polygon2"
    mesh = obj.data
    groups = [obj.vertex_groups[v.groups[0].group].name if v.groups else "" for v in mesh.vertices]
    # Face centres (for the female thigh-hip rule) and part votes.
    part_faces = {}
    for poly in mesh.polygons:
        votes = Counter()
        cx = sum(mesh.vertices[v].co.x for v in poly.vertices) / len(poly.vertices)
        for v in poly.vertices:
            p = part_for(groups[v], outer, gender, cx)
            if p:
                votes[p] += 1
        if votes:
            part_faces.setdefault(votes.most_common(1)[0][0], []).append(poly.index)
    new_objs = []
    for part, face_idxs in sorted(part_faces.items()):
        data = bpy.data.meshes.new(part)
        # Copy only the faces of this part, duplicating shared vertices.
        verts, faces = [], []
        vmap = {}
        for fi in face_idxs:
            poly = mesh.polygons[fi]
            new_face = []
            for v in poly.vertices:
                if v not in vmap:
                    vmap[v] = len(verts)
                    verts.append(tuple(mesh.vertices[v].co))
                new_face.append(vmap[v])
            faces.append(tuple(new_face))
        data.from_pydata(verts, [], faces)
        data.update()
        for poly in data.polygons:
            poly.use_smooth = True
        o = bpy.data.objects.new(part, data)
        o.location = obj.location
        o.rotation_euler = obj.rotation_euler
        o.scale = obj.scale
        bpy.context.collection.objects.link(o)
        new_objs.append(o)
    bpy.data.objects.remove(obj, do_unlink=True)
    return new_objs


def build(gender):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    src = os.path.join(MODELS, f"{gender}Body.fbx")
    print(f"=== {gender}: {src}")
    bpy.ops.import_scene.fbx(filepath=src)
    # Drop the baked shadow plane.
    for o in list(bpy.context.scene.objects):
        if o.name == "polygon0":
            bpy.data.objects.remove(o, do_unlink=True)
    # Bake armature + object transform into metre / Z-up geometry.
    armature = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in meshes:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.modifier_apply(modifier="Armature")
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o.select_set(False)
    bpy.data.objects.remove(armature, do_unlink=True)
    # Split into rigid parts.
    parts = []
    for o in list(meshes):
        parts.extend(split_mesh(o, gender))
    # Materials.
    mats = {n: make_material(n, hx) for n, hx in MATERIAL_HEX.items()}
    for o in parts:
        o.data.materials.append(mats[PART_MATERIAL[o.name]])
        print(f"  part {o.name}: {len(o.data.vertices)} verts, mat {PART_MATERIAL[o.name]}")
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        xs = [v.x for v in vs]; ys = [v.y for v in vs]; zs = [v.z for v in vs]
        print(f"    world bbox x {min(xs):.2f}..{max(xs):.2f}  y {min(ys):.2f}..{max(ys):.2f}  z {min(zs):.2f}..{max(zs):.2f}")
    # Deselect everything, select parts, export GLB.
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    out = os.path.join(MODELS, f"{gender}Body.glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True)
    print(f"  wrote {out} ({os.path.getsize(out)} bytes)")
    # Front preview (Workbench). Added after the export so the floor and
    # camera never end up in the GLB.
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    floor = bpy.context.object
    fm = make_material("floor", "#e9eef5")
    floor.data.materials.append(fm)
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    cam.data.lens = 50
    cam.location = (0, -4.2, 1.1)
    cam.rotation_euler = (Vector((0, 0, 0.75)) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    scene.render.resolution_x = scene.render.resolution_y = 800
    scene.render.filepath = os.path.join(HERE, f"preview_{gender}.png")
    bpy.ops.render.render(write_still=True)
    print(f"  wrote {scene.render.filepath}")


def build_tennis():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    src = os.path.join(MODELS, "Mii_Tennis.glb")
    print(f"=== tennis: {src}")
    bpy.ops.import_scene.gltf(filepath=src)
    bpy.context.scene.frame_set(1)  # first keyframe = ready pose (identity)
    armature = next((o for o in bpy.context.scene.objects if o.type == "ARMATURE"), None)
    # Blender's factory scene leaves a stray material-less Icosphere behind
    # after a glTF import - drop it so it can never end up in the GLB.
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and not o.data.materials:
            bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if armature:
        for o in meshes:
            mod = next((m for m in o.modifiers if m.type == "ARMATURE"), None)
            if not mod:
                continue
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            o.select_set(False)
        bpy.data.objects.remove(armature, do_unlink=True)
    # Drop animation data / stray objects: keep only the character meshes.
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    for o in meshes:
        print(f"  part {o.name}: {len(o.data.vertices)} verts, mats {[m.name if m else None for m in o.data.materials]}")
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        xs = [v.x for v in vs]; ys = [v.y for v in vs]; zs = [v.z for v in vs]
        print(f"    world bbox x {min(xs):.2f}..{max(xs):.2f}  y {min(ys):.2f}..{max(ys):.2f}  z {min(zs):.2f}..{max(zs):.2f}")
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    out = os.path.join(MODELS, "tennisBody.glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True)
    print(f"  wrote {out} ({os.path.getsize(out)} bytes)")
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_material("floor", "#e9eef5"))
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    bpy.context.scene.camera = cam
    cam.data.lens = 50
    cam.location = (0, -4.2, 1.1)
    cam.rotation_euler = (Vector((0, 0, 0.75)) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    scene.render.resolution_x = scene.render.resolution_y = 800
    scene.render.filepath = os.path.join(HERE, "preview_tennis.png")
    bpy.ops.render.render(write_still=True)
    print(f"  wrote {scene.render.filepath}")


build("male")
build("female")
build_tennis()
print("DONE")
