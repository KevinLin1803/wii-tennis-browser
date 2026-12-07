"""Blender 3.4: blender -b -P blender/mii/players/build_players.py"""
from pathlib import Path
from math import sin, cos, pi
import json
import struct
import bpy
from mathutils import Matrix, Vector
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[2] / 'models/mii'
OUTPUT = MODELS / 'players'
# Roster slot, reference face, shirt width, head width, base shirt colour, shorts.
ROSTER = [
    ('You','matt',.198,.25,0x316ee8,0xe8eef5),
    ('Pip','C',.177,.253,0x70acef,0x243149),
    ('Rook','A',.185,.267,0xe55a46,0xf2ede8),
    ('Tess','F',.164,.247,0xf49a68,0x353044),
]

def material(name, rgb):
    m=bpy.data.materials.new(name);m.use_nodes=True
    color=[((rgb>>s)&255)/255 for s in (16,8,0)]
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=.88
    return m

def bind(obj, bone):
    obj.parent=rig
    mod=obj.modifiers.new('Tennis skeleton','ARMATURE');mod.object=rig
    group=obj.vertex_groups.new(name=bone);group.add(list(range(len(obj.data.vertices))),1,'REPLACE')
    return obj

def surface(name, rows, mat, bone, sections=32):
    # Rows progress upwards. Column zero is the back seam.
    verts=[];faces=[]
    for row in rows:
        for j in range(sections):
            angle=2*pi*j/sections-pi
            verts.append(row(angle))
    for i in range(len(rows)-1):
        for j in range(sections):
            a=i*sections+j;b=i*sections+(j+1)%sections
            faces.append((a,b,b+sections,a+sections))
    faces.extend([tuple(reversed(range(sections))),tuple(range(len(verts)-sections,len(verts)))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    mesh.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=True
    return bind(obj,bone)

def ring(z,w,d,x=0,y=0):
    return lambda a:(x+w*sin(a),y-d*cos(a),z)

def guest_head(code):
    # Load just the miiHead subtree. The original shared file includes another armature.
    data=(HERE/'guests'/f'Guest-{code}.glb').read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    manifest=json.loads(data[20:20+length])
    root=next(i for i,node in enumerate(manifest['nodes']) if node.get('name')=='miiHead')
    nodes=manifest['nodes']
    manifest['nodes']=[nodes[i] for i in nodes[root]['children']]
    manifest['scenes']=[{'nodes':list(range(len(manifest['nodes'])))}];manifest['scene']=0
    manifest.pop('skins',None);manifest.pop('animations',None)
    chunk=json.dumps(manifest,separators=(',',':')).encode()
    chunk+=b' '*(-len(chunk)%4)
    payload=struct.pack('<I',len(chunk))+b'JSON'+chunk+data[20+length:]
    with TemporaryDirectory() as folder:
        path=Path(folder)/'head.glb'
        path.write_bytes(b'glTF'+struct.pack('<II',2,len(payload)+12)+payload)
        existing=set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(path))
    imported=set(bpy.context.scene.objects)-existing
    parts=[obj for obj in imported if obj.type=='MESH']
    turn=Matrix.Rotation(-pi/2,4,'Y')
    for obj in parts:
        obj.data.transform(turn @ obj.matrix_world)
        obj.parent=None;obj.matrix_world=Matrix.Identity(4)
    coords=[v.co for obj in parts if obj.name in {'Hair','Faceline','Forehead'} for v in obj.data.vertices]
    lo=Vector([min(v[i] for v in coords) for i in range(3)])
    hi=Vector([max(v[i] for v in coords) for i in range(3)])
    scale=.64/(hi.z-lo.z)
    anchor=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    fit=Matrix.Translation(Vector((.007,.018,1.115))) @ Matrix.Scale(scale,4) @ Matrix.Translation(-anchor)
    # The game writes linear output directly to its canvas. Convert the original
    # glTF skin and hair swatches to display colours and use Matt's light mix.
    for mat in {m for obj in parts for m in obj.data.materials}:
        bs=mat.node_tree.nodes.get('Principled BSDF')
        if bs.inputs['Base Color'].is_linked:continue
        channels=bs.inputs['Base Color'].default_value[:3]
        colour=[12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055 for c in channels]
        bs.inputs['Base Color'].default_value=(*(c*.38 for c in colour),1)
        bs.inputs['Emission'].default_value=(*colour,1)
        bs.inputs['Emission Strength'].default_value=.50
        bs.inputs['Metallic'].default_value=0
        bs.inputs['Roughness'].default_value=.60
    for obj in parts:
        obj.data.transform(fit)
        obj.name='Head' if obj.name=='Faceline' else f'Guest{code}_{obj.name}'
        bind(obj,'head')
    for obj in imported-set(parts):
        bpy.data.objects.remove(obj,do_unlink=True)

def build(slot,face,width,head_width,shirt_color,shorts_color):
    global rig
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(MODELS/'Tennis_Animations.glb'))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    rig.animation_data_clear()
    for bone in rig.pose.bones:bone.matrix_basis.identity();bone.location=(0,0,0);bone.rotation_quaternion=(1,0,0,0);bone.scale=(1,1,1)
    for o in list(bpy.context.scene.objects):
        if o.type=='MESH' and not o.name.startswith(('Racket','Floating hand')):
            bpy.data.objects.remove(o,do_unlink=True)
    skin=material('Skin',{'matt':0xa65e38,'C':0xffb66b,'A':0xad5130,'F':0xffd3ad}[face])
    hand=bpy.data.objects['Floating hand.R'];hand.data.materials.clear();hand.data.materials.append(skin)
    shirt=material('Match shirt',shirt_color);shorts=material('Match shorts',shorts_color)
    white=material('Canvas',0xf6f5ec);sole=material('Outsole',0xbfc6c6)
    surface('Tennis shirt',[ring(z,width*w,d) for z,w,d in [
        (.59,.85,.117),(.605,1,.133),(.66,1.01,.14),(.80,.92,.133),(.95,.80,.117),(1.035,.73,.105),(1.09,.41,.072),(1.106,.32,.061)]],shirt,'torso')
    surface('Collar',[ring(1.078,.089,.078),ring(1.092,.084,.075),ring(1.11,.062,.062)],white,'torso')
    surface('Rounded pelvis',[ring(z,width*w,d) for z,w,d in [(.486,.59,.082),(.50,.85,.105),(.55,.96,.124),(.605,.91,.121),(.63,.85,.113)]],shorts,'torso')
    for sign,side in [(1,'L'),(-1,'R')]:
        zs=[.10,.13,.19,.26,.315,.37,.44,.50,.534];rs=[.026,.035,.040,.037,.038,.043,.048,.051,.044]
        leg=surface('Flexible leg.'+side,[ring(z,r,r,sign*(.19-(z-.105)*.24),-.015*sin(pi*(z-.10)/.44)) for z,r in zip(zs,rs)],white,'shin.'+side,20)
        thigh=leg.vertex_groups.new(name='thigh.'+side)
        for v in leg.data.vertices:
            weight=min(1,max(0,(v.co.z-.255)/.12))
            leg.vertex_groups[0].add([v.index],1-weight,'REPLACE');thigh.add([v.index],weight,'REPLACE')
        shoe=surface('Tennis shoe.'+side,[ring(z,w,d,sign*.19,y) for z,w,d,y in [(.014,.068,.111,-.039),(.023,.079,.129,-.047),(.047,.081,.132,-.046),(.065,.078,.124,-.044),(.089,.065,.100,-.031),(.114,.047,.059,-.009),(.12,.031,.042,-.005)]],white,'shoe.'+side)
        surface('Sole.'+side,[ring(z,w,d,sign*.19,-.046) for z,w,d in [
            (.015,.069,.114),(.023,.080,.13),(.037,.082,.133)]],sole,'shoe.'+side)
    if face=='matt':
        bpy.ops.import_scene.gltf(filepath=str(MODELS/'matt-head.glb'))
        for o in list(bpy.context.selected_objects):
            if o.type!='MESH':continue
            o.name='Head' if 'Object_36' in o.name else o.name
            for v in o.data.vertices:v.co.z+=1.43;v.co.x+=.007;v.co.y+=.018
            for mat in o.data.materials:
                if mat.get('portrait_balanced'):continue
                # Retain relief on the eyelids and nose while preserving the painted skin tone.
                tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
                stack=[bs.inputs['Base Color'].links[0].from_node]
                while stack:
                    node=stack.pop()
                    if node.type=='TEX_IMAGE':break
                    stack.extend(link.from_node for pin in node.inputs for link in pin.links)
                source=node.outputs['Color']
                tree.links.new(source,bs.inputs['Emission'])
                bs.inputs['Emission Strength'].default_value=.50
                shade=tree.nodes.new('ShaderNodeMixRGB');shade.blend_type='MULTIPLY'
                shade.inputs[0].default_value=1;shade.inputs[2].default_value=(.38,.38,.38,1)
                tree.links.new(source,shade.inputs[1]);tree.links.new(shade.outputs[0],bs.inputs['Base Color'])
                mat['portrait_balanced']=True
            bind(o,'head')
    else:guest_head(face)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(OUTPUT/(slot+'.glb')),export_animations=False,export_all_influences=False)
    # Blender 3.4 exports the texture but drops its Multiply node's constant.
    path=OUTPUT/(slot+'.glb');data=path.read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    manifest=json.loads(data[20:20+length])
    for mat in manifest['materials']:
        if mat['name'].startswith('Matt_Head'):
            mat['pbrMetallicRoughness']['baseColorFactor']=[.38,.38,.38,1]
    chunk=json.dumps(manifest,separators=(',',':')).encode()
    chunk+=b' '*(-len(chunk)%4)
    payload=struct.pack('<I',len(chunk))+b'JSON'+chunk+data[20+length:]
    path.write_bytes(b'glTF'+struct.pack('<II',2,len(payload)+12)+payload)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/(slot+'.blend')),compress=True)
OUTPUT.mkdir(exist_ok=True)
for player in ROSTER:build(*player)
