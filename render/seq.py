# The metal face, seen while scrolling. usage: blender -b --python seq.py -- <land|port> <lo|hi> 0 200 <step>
# INTRO_WORK is a folder with models/soulless.glb and bl/studio_small_09.hdr; pictures go to its iseq/.
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from com import *
A=sys.argv[sys.argv.index('--')+1:];ORI,Q,F0,F1,ST=A[0],A[1],int(A[2]),int(A[3]),int(A[4]);N=200;LAND=ORI=='land'
s=reset();n=load('soulless');e=bpy.data.objects.new('r',None);s.collection.objects.link(e);bpy.context.view_layer.update();a,b=bb(n)
for o in n:
    if o.parent is None:o.parent=e
k=1.0/178;e.scale=(k,)*3;face=bpy.data.objects.new('face',None);s.collection.objects.link(face);e.location=-(a+b)/2*k;e.parent=face
mt=bpy.data.materials['lambert3'].node_tree;B=mt.nodes['Principled BSDF'];l=[x for x in mt.links if x.to_node==B and x.to_socket.name=='Base Color'][0];src=l.from_socket;h=mt.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=2.3;h.inputs['Saturation'].default_value=.6;mt.links.new(src,h.inputs['Color']);mt.links.new(h.outputs[0],B.inputs['Base Color'])
def mat(name,c,r,spec=.5):
    x=bpy.data.materials.new(name);x.use_nodes=True;i=x.node_tree.nodes['Principled BSDF'].inputs;i['Base Color'].default_value=c;i['Roughness'].default_value=r;i['Specular IOR Level'].default_value=spec;return x
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,1.1,0),rotation=(math.radians(90),0,0));wall=bpy.context.object;wm=mat('wall',(.62,.645,.66,1),.75);wall.data.materials.append(wm)
# The name: real letters on the wall. Each letter can sink into the wall on its own.
f=bpy.data.fonts.load(HERE+'/hg800.ttf');ink=mat('ink',(.003,.004,.005,1),.6,.12);letters=[]
WORDS=(('Huzaifa',-3.04,.27),('Khan',-3.04,-1.13)) if LAND else (('Huzaifa',-1.03,-1.30),('Khan',-1.03,-1.93))
for t,x,z in WORDS:
    d=bpy.data.curves.new(t,'FONT');d.body=t;d.font=f;d.size=1.86 if LAND else .85;d.extrude=.05;d.bevel_depth=.006;d.space_character=.93;o=bpy.data.objects.new(t,d);s.collection.objects.link(o);o.location=(x,1.04,z);o.rotation_euler=(math.radians(90),0,0);d.materials.append(ink)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='LOOSE');bpy.ops.object.mode_set(mode='OBJECT')
    letters+=list(bpy.context.selected_objects)
bpy.context.view_layer.update();W=[((bb([o])[0]+bb([o])[1])/2,o) for o in letters]
lo,hi=min(c.x-c.z*.4 for c,_ in W),max(c.x-c.z*.4 for c,_ in W)
world('studio_small_09',.35,1.0);bg=bpy.context.scene.world.node_tree.nodes['Background'].inputs[1]
P0=Vector((2.12,-.5,.42)) if LAND else Vector((.25,-.5,.75))
key=area(P0+Vector((4.08,-4.1,4.18)),P0,1.5,1.5,760,(1,.98,.95));fill=area((-6,-6,2),(0,0,0),4,4,230)
warm0=area(P0+Vector((-3.25,-2.5,-4.4)),P0,3,.8,90,(1,.45,.2));top=area(P0+Vector((-1.1,-3.5,6.6)),P0,6,1.5,260)
# night: two coloured edges and a narrow front light, up as the room goes dark
blue=area(P0+Vector((3.6,-.2,1.2)),P0,.9,4.5,0,(.42,.58,1));red=area(P0+Vector((-3.4,-.4,-.6)),P0,.9,4.5,0,(1,.36,.16));slit=area(P0+Vector((-1.2,-5.2,2.2)),P0,.35,3.2,0,(1,.96,.92))
ease=lambda x:(lambda v:v*v*v*(v*(v*6-15)+10))(min(1,max(0,x)))
soft=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x)))
mix=lambda a,b,k:a+(b-a)*k
def track(K,t):
    i=max(j for j in range(len(K)-1) if K[j][0]<=t);a,b=K[i],K[i+1];k=soft((t-a[0])/(b[0]-a[0]));return [mix(x,y,k) for x,y in zip(a[1:],b[1:])]
#      t    turn  nod  face x,z offset      camera x,z  distance  lens
if LAND: K=[(0,  -24,4,  0,0,       0,.1,   15,88),
            (.05,-24,4,  0,0,       0,.1,   15,88),
            (.30, 38,2, -.72,-.12,  .1,.06, 13.6,92),   # looks away, the ear and strands come into view
            (.40, 42,2, -.72,-.12,  .1,.06, 13.6,92),
            (.62,-80,0, -.78,-.12,  .1,.06, 13.2,92),   # profile
            (.68,-84,0, -.78,-.12,  .1,.06, 13.2,92),
            (.88,-7,3,  -.30,-.10,  1.13,.10,9.8,114),  # night, close
            (1,  -2,3,  -.30,-.10,  1.13,.10,9.6,116)]
else:    K=[(0,  -20,4, -.12,0,  0,-.55,16.4,112),(.05,-20,4,-.12,0,0,-.55,16.4,112),(.30,34,2,-.2,0,0,-.62,16,112),(.40,38,2,-.2,0,0,-.62,16,112),
            (.62,-80,0,-.1,0,0,-.62,16,112),(.68,-84,0,-.1,0,0,-.62,16,112),(.88,-6,3,-.24,0,0,-.42,13.4,116),(1,-2,3,-.24,0,0,-.42,13.2,117)]
C1=cam((0,-15,.1),(0,0,.1),88);C1.data.dof.use_dof=True;C1.data.dof.aperture_fstop=1.2
def pose(t):
    turn,nod,dx,dz,cx,cz,d,lens=track(K,t)
    face.location=P0+Vector((dx,0,dz));face.rotation_euler=(math.radians(nod),0,math.radians(turn))
    C1.location=(cx,-d,cz);C1.rotation_euler=(math.radians(90),0,0);C1.data.lens=lens;C1.data.dof.focus_distance=d-1.0
    for c,o in W:
        u=(c.x-c.z*.4-lo)/(hi-lo);g=ease((t-.06-.09*(1-u))/.11);o.location.y=o['y0']+.17*g;o.hide_render=g>=1
    v=soft((t-.66)/.20)
    wc=wm.node_tree.nodes['Principled BSDF'].inputs['Base Color'];wc.default_value=(mix(.62,.005,v),mix(.645,.006,v),mix(.66,.008,v),1)
    key.data.energy=mix(760,0,v);fill.data.energy=mix(230,0,v);warm0.data.energy=mix(90,0,v);top.data.energy=mix(260,6,v);bg.default_value=mix(.35,.012,v)
    blue.data.energy=mix(0,300,v);red.data.energy=mix(0,150,v);slit.data.energy=mix(0,130,v)
for _,o in W:o['y0']=o.location.y
s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.5;s.render.use_persistent_data=True;s.cycles.adaptive_threshold=.03;s.cycles.seed=3
s.cycles.denoising_use_gpu=False;s.cycles.denoising_prefilter='FAST';s.cycles.denoising_quality='BALANCED'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
X,Y=((1600,900) if LAND else (720,1280)) if Q=='hi' else ((480,270) if LAND else (240,426))
D=S+f'iseq/{ORI}-{Q}/';os.makedirs(D,exist_ok=True)
# Few pictures while the face rests, every one while it moves. Phones take every second of these.
PLAN=[*range(10,60),*range(60,80,4),*range(80,124),*range(124,136,4),*range(136,176),*range(176,200,3),200]
if not LAND:PLAN=PLAN[::2]+([200] if len(PLAN)%2==0 else [])
for q in ([x for i,x in enumerate(PLAN) if F0<=x<=F1 and i%ST==0] if Q=='hi' else range(F0,F1+1,ST)):
    if Q=='hi' and os.path.exists(D+f'{q:03d}.png'):continue
    pose(q/N);s.render.resolution_x,s.render.resolution_y=X,Y;s.cycles.samples=40 if Q=='hi' else 16;s.render.filepath=D+'tmp';t0=time.time();bpy.ops.render.render(write_still=True);os.replace(D+'tmp.png',D+f'{q:03d}.png');print('SHOT',q,round(time.time()-t0,1),flush=True)
