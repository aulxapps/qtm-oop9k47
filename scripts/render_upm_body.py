"""Original 3D Oopsy UPM still. Requires Blender 4.3+ and Python Pillow for optional PNG conversion."""
import math, os, bpy
from mathutils import Vector
from mathutils import Quaternion

OUT=os.environ.get('UPM_RENDER_OUT','art/review/flagships/ultimatePoopMachine')
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=128
sc.cycles.use_denoising=False
sc.render.resolution_x=1024
sc.render.resolution_y=1200
sc.render.resolution_percentage=100
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
sc.world=bpy.data.worlds.new('Soft daylight');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.87,.91,.96,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.7

def material(name, rgb, metal=0.0, rough=.24):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    p.inputs['Coat Weight'].default_value=.32;p.inputs['Coat Roughness'].default_value=.25
    return m

mint=material('Soft light green enamel',(.31,.68,.49))
cream=material('Warm cream porcelain',(.94,.85,.66))
blush=material('Pale vanilla enamel',(.97,.90,.76))
sky=material('Soft light blue enamel',(.37,.67,.83))
pearl=material('Pearl satin silver',(.73,.81,.85),.12)
pale=material('Pale icy blue',(.73,.86,.92))
inside=material('Soft mint shadow insert',(.22,.53,.42),0,.35)
WHITE=material('Porcelain',(.94,.96,.94),0,.28)

def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
def bevel(o, v):
    mod=o.modifiers.new('Molded rounded edges','BEVEL');mod.width=v;mod.segments=10
    mod=o.modifiers.new('Surface normal weighting','WEIGHTED_NORMAL');mod.keep_sharp=True
def box(name,center,size,mat,rounding):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat);bevel(o,min(rounding,min(size)*.48));smooth(o);return o
def tapered(name,y_top,y_bottom,top_width,bottom_width,depth,z,mat):
    # Upright rounded hopper connector, wider toward the open mouth.
    v=[]
    for yy,w in [(y_bottom,bottom_width),(y_top,top_width)]:
        for xx,zz in [(-w/2,z-depth/2),(w/2,z-depth/2),(w/2,z+depth/2),(-w/2,z+depth/2)]:v.append((xx,yy,zz))
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(mat);bevel(o,.055);smooth(o);return o
def cyl(name,center,r,dep,mat,bev=.025,scale=(1,1,1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=dep,location=center)
    o=bpy.context.object;o.name=name;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat);bevel(o,bev);smooth(o);return o
def pipe(name,pts,r,mat):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
    for p,co in zip(sp.bezier_points,pts):p.co=co;p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o

# Front projection is pinned to the scene (machineSide == 2.0 world units):
# gear centers (-.36,-.10), (.24,-.32); lights y=-.60; hopper lower edge +.36;
# chute x=-.84,y=-.72. No gears, crank, lid, handle or tummy lights are baked in.
box('Mint injection molded cabinet',(0,-.20,0),(1.48,1.29,.46),mint,.20)
box('Cream molded front surround',(0,-.20,.22),(1.35,1.15,.22),cream,.18)
box('Recessed pearl gear chamber',(0,-.16,.35),(1.13,.77,.13),pale,.12)
box('Soft blue chamber back',(0,-.16,.43),(1.00,.64,.07),sky,.07)
# Large rounded fascia under the runtime three indicator lights.
box('Cream status panel',(0,-.61,.36),(.69,.20,.12),blush,.08)
# Small fixed axle housing, never the moving crank.
box('Right axle collar',(.69,-.04,.03),(.20,.35,.27),pearl,.09)
box('Left molded side trim',(-.69,.00,.05),(.17,.39,.28),sky,.08)
# A friendly lower-left static output nozzle; opening points towards the plop spawn.
box('Outlet support',(-.58,-.52,.07),(.35,.43,.27),mint,.09)
o=box('Outlet chute shell',(-.64,-.69,.24),(.29,.36,.25),cream,.06)
o.rotation_euler[2]=-.38
o=box('Outlet chute opening',(-.67,-.765,.39),(.22,.19,.075),inside,.035);o.rotation_euler[2]=-.38
# Feet/pedestal - the lowest visible edge is adjusted by the transparent-anchor preflight.
box('Left soft foot',(-.46,-.84,.02),(.36,.22,.32),sky,.09)
box('Right soft foot',(.46,-.84,.02),(.36,.22,.32),sky,.09)
# Rounded funnel, no lid. Bright cavity is a separate molded fixed piece.
tapered('Soft blue hopper throat',.64,.27,1.10,.66,.35,.025,sky)
box('Hopper upper collar',(0,.65,.04),(1.24,.24,.39),cream,.11)
cyl('Mouth outer rim',(0,.75,.18),.61,.12,cream,.045,(1,.28,1))
cyl('Mouth mint interior',(0,.75,.25),.53,.095,inside,.038,(1,.25,1))
cyl('Mouth inner bottom',(0,.739,.295),.43,.06,mint,.028,(1,.23,1))
pipe('Soft pearl upper rim highlight',[(-.47,.772,.34),(-.20,.815,.36),(.20,.815,.36),(.47,.772,.34)],.022,WHITE)
# fixed decorative embossing at the top of the front face, clear of gears.
for x in [-.13,0,.13]:cyl('Tiny embossed toy rivet',(x,.287,.39),.026,.042,pearl,.012)

def light(name,xyz,power,size):
    bpy.ops.object.light_add(type='AREA',location=xyz);o=bpy.context.object;o.name=name
    o.data.energy=power;o.data.shape='DISK';o.data.size=size
    o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
light('Window softbox',(-3.8,4.5,6),650,4.8)
light('Warm fill',(3.1,-1.2,5),325,4.2)
light('Top reflection',(1.2,4.0,3),180,2.7)
bpy.ops.object.camera_add(location=(0,0,9))
cam=bpy.context.object;cam.rotation_euler=(0,0,0);cam.data.type='ORTHO'
cam.data.ortho_scale=2.0
sc.camera=cam
sc.render.filepath=os.path.join(OUT,'upm_machine_body.png')
bpy.ops.render.render(write_still=True)
