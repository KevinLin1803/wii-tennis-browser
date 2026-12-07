"""Blender 3.4: blender -b -P blender/mii/players/build_players.py"""
from pathlib import Path
from math import sin, cos, pi, exp
import json
import struct
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[2] / 'models/mii'
OUTPUT = MODELS / 'players'
# The rows trace the crown, temples, cheeks and chin in the 180 x 220 portraits.
PROFILES = {
    'mike': [(9,4),(14,39),(26,65),(45,75),(68,73),(100,75),(130,74),(153,67),(178,56),(195,42),(209,20),(213,2)],
    'sarah': [(11,3),(17,31),(31,54),(51,69),(76,78),(99,80),(124,79),(150,69),(175,56),(193,41),(205,21),(211,2)],
    'elisa': [(1,22),(6,43),(25,60),(48,71),(74,78),(102,81),(136,80),(170,75),(191,62),(204,43),(215,19),(218,2)],
}
# Roster slot, reference face, shirt width, head width, base shirt colour, shorts.
ROSTER = [
    ('You','matt',.198,.25,0x316ee8,0xe8eef5),
    ('Pip','mike',.177,.253,0x70acef,0x243149),
    ('Rook','sarah',.185,.267,0xe55a46,0xf2ede8),
    ('Tess','elisa',.164,.247,0xf49a68,0x353044),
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

def portrait_head(face, width):
    profile=PROFILES[face];height=.64;top=profile[0][0];bottom=profile[-1][0]
    axis=90 if face!='elisa' else 89
    # Soften the traced outline's corners so a moving light can cross the cheek continuously.
    scan=np.arange(top-14,bottom+15,dtype=float)
    kernel=np.exp(-.5*(np.arange(-12,13)/4.0)**2)
    outline=np.convolve(np.interp(scan,*zip(*profile)),kernel/kernel.sum(),mode='same')
    def radius(y):return np.interp(y,scan,outline)
    # Landmarks in the portrait coordinate system. Draw the marks in UV space
    # before lighting so skin, eyes and hair all respond to the court lights.
    W,H=1024,1024
    angle=(np.arange(W)+.5)*2*pi/W-pi
    y=np.linspace(bottom,top,H)[:,None]
    x=axis+np.sin(angle)*radius(y)*.96
    lateral=np.abs(x-axis)
    skin,hair,ink,eye_x,eye_y,eye_w,eye_h,mouth_y={
        'mike':('#d19e7e','#795034','#493027',34,129,21,11,181),
        'sarah':('#80543d','#30272b','#2a1e1b',36,121,17,8,176),
        'elisa':('#d8ba9d','#654631','#4c392e',34,103,18,8,166),
    }[face]
    def rgb(code):
        return np.array([int(code[i:i+2],16)/255 for i in (1,3,5)])
    atlas=np.ones((H,W,4),np.float32)
    paint=atlas[:,:,:3];paint[:]=rgb(skin)
    def layer(mask,colour):
        a=np.clip(mask,0,1)[:,:,None]
        paint[:]=paint*(1-a)+rgb(colour)*a
    def edge(distance):
        return np.clip(.5+distance*1.8,0,1)
    front=np.clip(np.cos(angle)*5,0,1)
    # Each haircut wraps from its reference fringe down to the nape.
    c=np.maximum(0,np.cos(angle))
    if face=='mike':
        hairline=150-92*c**.34+2*np.cos(5*angle)*c
    elif face=='sarah':
        hairline=159-68*c**.65+4*np.cos(9*angle)*c
    else:
        hairline=199-167*np.clip((c-.22)/.60,0,1)**1.2
    layer(edge(hairline-y),hair)
    dx=(lateral-eye_x)/eye_w
    # The eye tapers at both corners, with the outer corner slightly raised.
    mid=eye_y-1.8*dx
    arc=np.maximum(0,1-dx*dx)
    upper=mid-eye_h*arc**(.74 if face=='mike' else .92)
    lower=mid+.76*eye_h*arc
    socket=edge((1-np.abs(dx))*eye_w)*front
    lid=socket*edge(y-upper)*edge(lower-y)
    layer(lid,'#f1e8de')
    iris=((lateral-eye_x+.7)/(eye_h*.78))**2+((y-mid+.2)/(eye_h*.98))**2
    layer(lid*edge((1-iris)*eye_h*.45),'#535263' if face=='mike' else '#44352c')
    layer(lid*edge((.35-iris)*eye_h*.65),'#201b1e')
    layer(lid*edge(1.45-np.hypot(lateral-eye_x+2,y-eye_y+2.8)),'#f5eee4')
    lash={'mike':2.7,'sarah':3.1,'elisa':2.2}[face]
    layer(socket*edge(y-upper+1.1)*edge(upper+lash-y),ink)
    brow_width=eye_w+3
    t=(lateral-eye_x)/brow_width
    brow_y=eye_y-20-(5 if face=='mike' else 2)*t-3*np.maximum(0,1-t*t)
    thickness=(4.2 if face=='mike' else 3.2)*np.maximum(0,1-t*t)**.45
    layer(front*edge((1-np.abs(t))*brow_width)*edge(thickness-np.abs(y-brow_y)),hair)
    ny={'mike':155,'sarah':143,'elisa':137}[face]
    nt=lateral/9
    layer(front*edge((1-nt)*9)*edge(1.4-np.abs(y-(ny+3.8-4.5*nt**2))),ink)
    mw={'mike':18,'sarah':22,'elisa':17}[face]
    lip=np.maximum(0,1-(lateral/mw)**2)
    lip_y=mouth_y+1.4*lip
    layer(front*edge(mw-lateral)*edge((2 if face=='mike' else 4.2)*lip-np.abs(y-lip_y)),
          '#724a3e' if face=='mike' else '#a2564c')
    layer(front*edge(mw-lateral)*edge(1.1*lip-np.abs(y-mouth_y)),ink)
    if face!='mike':
        layer(front*edge(mw*.85-lateral)*edge(1.9*lip-np.abs(y-mouth_y-3*lip)),
              '#af6956' if face=='sarah' else '#b67a69')
    tex=bpy.data.images.new(face+' face colour',W,H,alpha=False)
    tex.colorspace_settings.name='Non-Color'
    tex.pixels.foreach_set(atlas.ravel());tex.pack()
    mat=bpy.data.materials.new(face+' portrait');mat.use_nodes=True
    tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
    im=tree.nodes.new('ShaderNodeTexImage');im.image=tex
    shade=tree.nodes.new('ShaderNodeMixRGB');shade.blend_type='MULTIPLY'
    shade.inputs[0].default_value=1;shade.inputs[2].default_value=(.38,.38,.38,1)
    tree.links.new(im.outputs['Color'],shade.inputs[1])
    tree.links.new(shade.outputs[0],bs.inputs['Base Color'])
    tree.links.new(im.outputs['Color'],bs.inputs['Emission'])
    bs.inputs['Emission Strength'].default_value=.5
    bs.inputs['Roughness'].default_value=.6
    n=112;rows=[];stacks=100
    for yy in np.linspace(bottom,top,stacks+1):
        def row(a,yy=yy):
            xx=axis+sin(a)*radius(yy)*.96
            # The tip projects over a tapered bridge; the upper lid overhangs the socket.
            local_x=xx-axis
            nw={'mike':10.4,'sarah':13.0,'elisa':9.8}[face]
            tip=exp(-((local_x/nw)**2+((yy-ny)/9.2)**2))
            bridge=exp(-((local_x/(nw*.72))**2+((yy-ny+12)/20)**2))
            wing=exp(-(((abs(local_x)-nw*.64)/(nw*.52))**2+((yy-ny-1)/5.8)**2))
            eye_t=(abs(local_x)-eye_x)/eye_w
            eyelid_y=eye_y-1.8*eye_t-eye_h*max(0,1-eye_t**2)
            eyelid=exp(-eye_t**4-((yy-eyelid_y)/4.5)**2)
            cheek=exp(-((abs(local_x)-41)/24)**2-((yy-145)/25)**2)
            relief=.051*tip+.031*bridge+.014*wing+.009*eyelid+.012*cheek
            depth=radius(yy)/80*.216*cos(a)+max(0,cos(a))*relief
            fringe=np.interp(a,angle,hairline)
            hair_shell=.009*np.clip((fringe-yy)/4,0,1)
            return (width* sin(a)*radius(yy)/80+sin(a)*hair_shell,
                    .018-depth-cos(a)*hair_shell,
                    1.115+height*(bottom-yy)/(bottom-top))
        rows.append(row)
    obj=surface('Head',rows,mat,'head',n);uv=obj.data.uv_layers.new(name='Portrait')
    for p in obj.data.polygons[:-2]:
        i,j=divmod(p.index,n)
        for idx,coord in zip(p.loop_indices,[(j/n,i/stacks),((j+1)/n,i/stacks),((j+1)/n,(i+1)/stacks),(j/n,(i+1)/stacks)]):uv.data[idx].uv=coord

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
    skin=material('Skin',{'matt':0xa65e38,'mike':0xc99778,'sarah':0x64412e,'elisa':0xd5b299}[face])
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
    else:portrait_head(face,head_width)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(OUTPUT/(slot+'.glb')),export_animations=False,export_all_influences=False)
    # Blender 3.4 exports the texture but drops its Multiply node's constant.
    path=OUTPUT/(slot+'.glb');data=path.read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    manifest=json.loads(data[20:20+length])
    for mat in manifest['materials']:
        if mat['name'].startswith('Matt_Head') or mat['name'].endswith(' portrait'):
            mat['pbrMetallicRoughness']['baseColorFactor']=[.38,.38,.38,1]
    chunk=json.dumps(manifest,separators=(',',':')).encode()
    chunk+=b' '*(-len(chunk)%4)
    payload=struct.pack('<I',len(chunk))+b'JSON'+chunk+data[20+length:]
    path.write_bytes(b'glTF'+struct.pack('<II',2,len(payload)+12)+payload)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/(slot+'.blend')),compress=True)
OUTPUT.mkdir(exist_ok=True)
for player in ROSTER:build(*player)
