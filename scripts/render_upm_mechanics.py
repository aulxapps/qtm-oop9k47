"""Original procedural Blender 4.3 candidate sprites; no external assets."""
import bpy, math, os
from mathutils import Vector
OUT=os.environ.get("UPM_RENDER_OUT", "art/review/flagships/ultimatePoopMachine")
os.makedirs(OUT,exist_ok=True)
def mat(name,c,metal=0.0,rough=.28):
    m=bpy.data.materials.new(name); m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=.25;p.inputs['Coat Roughness'].default_value=.23
    return m
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
def bevel(o,v=.075):
    mod=o.modifiers.new('Soft molded edges','BEVEL');mod.width=v;mod.segments=5
    mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True
def cyl(name,r,d,z,m,xy=(0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=d,location=(*xy,z))
    o=bpy.context.object;o.name=name;o.data.materials.append(m);bevel(o,min(d*.38,.065));smooth(o);return o
def ring(name,outer,inner,depth,z,material,gear=False,teeth=12):
    N=teeth*16 if gear else 192
    verts=[]
    for k in range(4):
        for j in range(N):
            a=2*math.pi*j/N
            if k%2==0:
                p=(j%16)/16
                r=outer*(.83+.17*min(1,max(0,(p-.12)*8),max(0,(.88-p)*8))) if gear else outer
            else:r=inner
            verts.append((r*math.cos(a),r*math.sin(a),z+depth/2 if k<2 else z-depth/2))
    faces=[]
    for i in range(N):
        j=(i+1)%N
        faces += [(i,j,N+j,N+i),(2*N+i,3*N+i,3*N+j,2*N+j),(i,2*N+i,2*N+j,j),(N+i,N+j,3*N+j,3*N+i)]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(material);bevel(o,.055);smooth(o)
    return o
def spoke(name,p1,p2,r,z,m):
    p1,p2=Vector((*p1,z)),Vector((*p2,z));d=p2-p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d.length,location=(p1+p2)/2)
    o=bpy.context.object;o.name=name;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);bevel(o,.05);smooth(o)
def light(name,loc,power,size):
    bpy.ops.object.light_add(type='AREA',location=loc)
    o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=128;sc.cycles.use_denoising=False
    sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX'
    sc.world=bpy.data.worlds.new('Soft cream studio');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.78,.83,.89,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.5
    bpy.ops.object.camera_add(location=(0,0,8));cam=bpy.context.object;cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';sc.camera=cam
    light('Large softbox',(-3,4,5),330,4.5);light('Cream bounce',(3,-1,4),190,4);light('Gloss strip',(1,4,2),120,2.0)
    return sc
def render(name,size,kind):
    sc=setup()
    ivory=mat('Warm porcelain',(.91,.83,.66),0,.25)
    silver=mat('Pearl silver',(.75,.81,.85),.16,.25)
    mint=mat('Mint enamel',(.28,.68,.46),.02,.25)
    aqua=mat('Sky enamel',(.30,.63,.81),.02,.26)
    pale=mat('Pale sky enamel',(.66,.84,.92),0,.29)
    if kind in ('big','small'):
        enamel=mint if kind=='big' else aqua
        ring('Rounded gear rim',1.0,.48,.30,0,enamel,True,12 if kind=='big' else 8)
        ring('Inset porcelain trim',.74,.67,.09,.19,ivory)
        for i in range(4):
            a=i*math.pi/2+math.pi/4;spoke('Rounded spoke',(.24*math.cos(a),.24*math.sin(a)),(.60*math.cos(a),.60*math.sin(a)),.14,0,silver)
        cyl('Central axle',.34,.34,.04,pale);cyl('Porcelain axle cap',.24,.10,.26,ivory)
        cyl('Center button',.115,.055,.33,enamel)
    else:
        ring('Rounded handwheel',1.0,.78,.26,0,aqua)
        ring('Porcelain inlay',.91,.85,.055,.155,ivory)
        for a in [math.pi/2,math.pi/2+2*math.pi/3,math.pi/2+4*math.pi/3]:
            spoke('Molded wheel spoke',(.19*math.cos(a),.19*math.sin(a)),(.86*math.cos(a),.86*math.sin(a)),.13,0,mint)
        cyl('Centered spindle',.34,.27,.045,silver);cyl('Spindle cap',.22,.12,.24,ivory)
        cyl('Raised toddler grip',.185,.50,.28,mint,(.0,.60));cyl('Grip pearl cap',.14,.09,.57,ivory,(0,.60))
    # Center of the actual axle is the center of the orthographic canvas.
    sc.camera.data.ortho_scale=2.0*size/(size-52)
    sc.render.resolution_x=sc.render.resolution_y=size
    sc.render.filepath=os.path.join(OUT,name+'.png');bpy.ops.render.render(write_still=True)
for n,s,k in [('upm_gear_big',384,'big'),('upm_gear_small',256,'small'),('upm_crank',384,'crank')]:
    render(n,s,k)
