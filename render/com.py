import bpy,os,math,time
from mathutils import Vector,Matrix
S=os.environ.get('INTRO_WORK','./work').rstrip('/')+'/'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.view_settings.view_transform='AgX'
    return s
def load(f):
    b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=S+'models/'+f+'.glb');n=[o for o in bpy.data.objects if o not in b];return n
def bb(obs):
    v=[o.matrix_world@Vector(c) for o in obs if o.type=='MESH' for c in o.bound_box];return Vector(map(min,*v)),Vector(map(max,*v))
def world(h,st=1,rot=0):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links
    e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(S+'bl/'+h+'.hdr');m=n.new('ShaderNodeMapping');c=n.new('ShaderNodeTexCoord');m.inputs['Rotation'].default_value[2]=rot
    l.new(c.outputs['Generated'],m.inputs[0]);l.new(m.outputs[0],e.inputs[0]);l.new(e.outputs[0],n['Background'].inputs[0]);n['Background'].inputs[1].default_value=st
def cam(pos,to,lens=85,f=None):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(to)-Vector(pos)).to_track_quat('-Z','Y').to_euler();c.lens=lens
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(Vector(to)-Vector(pos)).length
    bpy.context.scene.camera=o;return o
def area(pos,to,sx,sy,power,color=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=power;l.color=color;o=bpy.data.objects.new('a',l);bpy.context.scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(to)-Vector(pos)).to_track_quat('-Z','Y').to_euler();return o
def shot(name,x,y,n):
    s=bpy.context.scene;s.render.resolution_x=x;s.render.resolution_y=y;s.cycles.samples=n;s.render.filepath=S+'bl/'+name+'.png';t=time.time();bpy.ops.render.render(write_still=True);print('SHOT',name,round(time.time()-t,1))
