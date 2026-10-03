"""Mosso miniature study. String geometry adapted from the preserved project model.
Standalone study: no production assets are edited.
"""
import bpy,math,os,sys
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
OUT=Path(__file__).resolve().parent/'blender'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)

def material(name,color,metal=0,rough=.35):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
wood=material('Amber varnished spruce',(.32,.075,.018),0,.28)
n=wood.node_tree.nodes;l=wood.node_tree.links;p=n.get('Principled BSDF');p.inputs['Coat Weight'].default_value=.4;p.inputs['Coat Roughness'].default_value=.23
tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=4;tex.inputs['Detail'].default_value=4;tex.inputs['Roughness'].default_value=.75
coord=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(27,9,1.4);l.new(coord.outputs['Generated'],mapping.inputs[0]);l.new(mapping.outputs[0],tex.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(.07,.012,.003,1);ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=(.54,.22,.052,1);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.09;bump.inputs['Distance'].default_value=.015;l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])
ebony=material('Ebony',(.009,.007,.006),0,.25);dark=material('Sound holes',(.0015,.001,.0005),0,.85)
edge=material('Maple edge',(.39,.19,.065),0,.3);blackedge=material('Purfling',(.024,.008,.002),0,.5)
bridge=material('Carved maple bridge',(.65,.42,.20),0,.6);silver=material('Wound silver strings',(.5,.49,.44),.8,.25)

objects=[]
def track(o,mat):
 if mat:o.data.materials.append(mat)
 objects.append(o);return o
def mesh(name,v,f,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
 for poly in me.polygons:poly.use_smooth=True
 return track(o,mat)
def curve(name,pts,r,mat):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=16;c.bevel_depth=r;c.bevel_resolution=3
 s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,co in zip(s.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);return track(o,mat)
def sphere(name,loc,scale,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc);o=bpy.context.object;o.name=name;o.scale=scale
 for p in o.data.polygons:p.use_smooth=True
 return track(o,mat)
def rod(name,a,b,r,mat,r2=None):
 a,b=Vector(a),Vector(b);v=b-a
 bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r if r2 is None else r2,depth=v.length,location=(a+b)/2)
 o=bpy.context.object;o.name=name;o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 for p in o.data.polygons:p.use_smooth=True
 return track(o,mat)
def catmull(points,sub=10,closed=False):
 pts=[Vector(p) for p in points];out=[]
 for i in range(len(pts) if closed else len(pts)-1):
  p0=pts[(i-1)%len(pts)] if closed or i else pts[0];p1=pts[i];p2=pts[(i+1)%len(pts)];p3=pts[(i+2)%len(pts)] if closed or i+2<len(pts) else pts[-1]
  for j in range(sub):
   t=j/sub;out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t))
 if not closed:out.append(pts[-1])
 return out

def build(kind):
 global objects;objects=[]
 wide=1.10 if kind=='viola' else 1;long=1.09 if kind=='cello' else 1
 right=[(0,1.45),(.29,1.43),(.52,1.22),(.59,.88),(.51,.61),(.48,.56),(.34,.40),(.28,.20),(.33,-.02),(.49,-.13),(.60,-.18),(.74,-.56),(.73,-1.01),(.51,-1.36),(0,-1.48)]
 outline=catmull(right+[(-x,z) for x,z in right[-2:0:-1]],10,True);outline=[(p.x*wide,p.y*long) for p in outline];N=len(outline)
 for side in [-1,1]:
  vs=[];rings=22
  for j in range(rings+1):
   r=j/rings
   for x,z in outline:
    arch=.13*(1-r*r)**.85
    vs.append((x*r,side*(.12+arch),z*r))
  fs=[]
  for j in range(rings):
   for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
  mesh(kind+' arched plate',vs,fs,wood)
 vs=[(x,y,z) for y in [-.12,.12] for x,z in outline];fs=[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)];mesh(kind+' ribs',vs,fs,wood)
 for side in [-1,1]:
  for r,rad,mat in [(1,.015,edge),(.958,.006,blackedge),(.974,.004,blackedge)]:curve('Inlaid edge',[(x*r,side*(.122+.13*(1-r*r)**.85),z*r) for x,z in outline+[outline[0]]],rad,mat)
 # Neck and fingerboard, with a mild taper toward the scroll.
 rod('Maple neck',(0,.008,1.27*long),(0,-.025,2.62*long),.10,wood,.074)
 v=[(-.145,-.31,.15),(.145,-.31,.15),(.072,-.205,2.68*long),(-.072,-.205,2.68*long),(-.145,-.245,.15),(.145,-.245,.15),(.072,-.15,2.68*long),(-.072,-.15,2.68*long)]
 mesh('Ebony fingerboard',v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(1,5,6,2),(0,3,7,4)],ebony)
 # Scroll, pegbox and four tuning pegs.
 rod('Pegbox',(0,.015,2.54*long),(0,.06,3.03*long),.10,wood,.07)
 for i in range(4):
  z=(2.58+i*.105)*long;sgn=1 if i%2 else -1
  rod('Tuning peg shaft',(-.17,.018,z),(.17,.018,z),.026,ebony)
  sphere('Tuning peg',(sgn*.207,.015,z),(.064,.034,.052),ebony)
 pts=[]
 for j in range(160):
  a=j/159*4.7*pi;r=.12*(1-j/180);pts.append((r*cos(a),-.065,3.03*long+r*sin(a)))
 curve('Hand carved scroll',pts,.026,wood)
 sphere('Scroll core',(0,.014,3.04*long),(.10,.085,.12),wood)
 # F-holes conform to the arched soundboard as flat dark apertures.
 def surface_y(x,z):
  angle=math.atan2(z,x)
  ox,oz=min(outline,key=lambda p:abs(math.atan2(math.sin(math.atan2(p[1],p[0])-angle),math.cos(math.atan2(p[1],p[0])-angle))))
  r=min(.995,math.hypot(x,z)/math.hypot(ox,oz))
  return -.12-.13*(1-r*r)**.85-.002
 shape=[(.215,.23),(.19,.14),(.205,.02),(.285,-.20),(.37,-.43),(.40,-.59),(.36,-.67)]
 for sgn in [-1,1]:
  pts=catmull([(sgn*x*wide,z*long) for x,z in shape],12);vs=[]
  for q in pts:
   for offset in [-.017,.017]:
    xx=q.x+offset;vs.append((xx,surface_y(xx,q.y),q.y))
  mesh('F sound hole aperture',vs,[(j*2,j*2+1,j*2+3,j*2+2) for j in range(len(pts)-1)],dark)
  for x,z in [shape[0],shape[-1]]:
   xx=sgn*x*wide;zz=z*long;sphere('F hole eye',(xx,surface_y(xx,zz)-.001,zz),(.034,.002,.035),dark)
 # Tailpiece with four fine tuners.
 verts=[(-.16,-.235,-1.20*long),(.16,-.235,-1.20*long),(.09,-.335,-.62*long),(-.09,-.335,-.62*long),(-.13,-.18,-1.20*long),(.13,-.18,-1.20*long),(.07,-.29,-.62*long),(-.07,-.29,-.62*long)]
 mesh('Ebony tailpiece',verts,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(3,2,6,7),(0,3,7,4)],ebony)
 curve('Tailgut',[(-.08,-.18,-1.16*long),(-.055,-.1,-1.48*long),(.055,-.1,-1.48*long),(.08,-.18,-1.16*long)],.012,ebony)
 # Bridge feet and curved crown, small heart and kidneys.
 for x in [-.11,.11]:rod('Bridge foot',(x,-.26,-.26*long),(x,-.42,-.25*long),.026,bridge)
 curve('Bridge crown',[(-.18,-.41,-.22*long),(-.12,-.455,-.23*long),(0,-.475,-.235*long),(.12,-.455,-.23*long),(.18,-.41,-.22*long)],.03,bridge)
 for x in [-.09,.09]:sphere('Bridge cutout',(x,-.452,-.235*long),(.026,.011,.034),dark)
 for j in range(4):
  u=(j-1.5)/1.5
  curve('String '+str(j+1),[(u*.055,-.353,-.69*long),(u*.108,-.477+abs(u)*.018,-.235*long),(u*.055,-.223,2.64*long)],.0026+(3-j)*.0006,silver)
  sphere('Fine tuner',(u*.055,-.363,-.70*long),(.018,.014,.02),silver)
 if kind=='cello':rod('Cello endpin',(0,0,-1.45*long),(0,0,-2.18*long),.024,silver)
 else:sphere('Chin rest',(-.35,-.22,-1.15),(.25,.074,.16),ebony)
 return list(objects)


"""Additional miniature geometry and studio renderer; appended to the base script."""

def torus(name, center, radius, tube, mat, rotation=(pi/2,0,0)):
 bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,location=center,major_radius=radius,minor_radius=tube,rotation=rotation)
 o=bpy.context.object;o.name=name
 for f in o.data.polygons:f.use_smooth=True
 return track(o,mat)

def lathe(name, profile, mat, segments=72):
 # Radius / height pairs; a double wall is included in the profile for bells.
 v=[(r*cos(2*pi*i/segments),r*sin(2*pi*i/segments),z) for r,z in profile for i in range(segments)]
 f=[]
 for j in range(len(profile)-1):
  for i in range(segments):
   a=j*segments+i;b=j*segments+(i+1)%segments
   f.append((a,b,b+segments,a+segments))
 return mesh(name,v,f,mat)

def cup(name,x,z,r=.16,y=-.34,ring=False):
 rod(name+' stem',(x,-.12,z),(x,y,z),.045,silver)
 sphere(name+' silver cup',(x,y,z),(r,.055,r),silver)
 if ring:sphere(name+' open center',(x,y-.051,z),(r*.59,.014,r*.59),dark)

def collars(zs,r=.29,mat=None):
 for z in zs:torus('Joint collar',(0,0,z),r,.027,mat or silver,(0,0,0))

def keywork(zs,body_radius=.27,open_keys=False):
 for i,z in enumerate(zs):
  x=.045 if i%2 else -.045
  cup('Key '+str(i+1),x,z,.158,-body_radius-.07,open_keys)
 rod('Long key axle',(.26,-.1,min(zs)-.07),(.26,-.1,max(zs)+.11),.033,silver)
 for i in [0,2,4]:
  if i>=len(zs):continue
  z=zs[i];curve('Key lever',[(.27,-.11,z),(.39,-.21,z-.04),(.38,-.35,z-.13)],.027,silver)
  sphere('Lever pad',(.38,-.35,z-.13),(.095,.035,.055),silver)

def flute():
 rod('Stocky silver flute',(0,0,0),(0,0,3.45),.25,silver)
 collars([.08,.38,2.36,3.33],.257)
 sphere('Headjoint cap',(0,0,3.45),(.27,.27,.07),silver)
 # A large oval lip plate and dark embouchure are the identification feature.
 sphere('Oval lip plate',(0,-.24,2.91),(.44,.12,.27),silver)
 sphere('Embouchure hole',(0,-.355,2.91),(.17,.017,.10),dark)
 for i,z in enumerate([.5,.8,1.1,1.4,1.7,2.0]):cup('Oversized flute key',.09 if i%2 else -.07,z,.18,-.3)
 rod('Flute key axle',(.30,-.08,.36),(.30,-.08,2.14),.037,silver)
 for z in [.61,1.24,1.85]:
  curve('Flute key arm',[(.31,-.08,z),(.40,-.22,z),(.38,-.34,z-.09)],.032,silver)
  sphere('Flute touch',(.38,-.34,z-.09),(.11,.045,.07),silver)
 torus('Foot opening',(0,0,0),.24,.042,silver,(0,0,0))
 rod('Foot bore',(0,0,-.008),(0,0,.01),.194,dark)

def oboe():
 lathe('Oboe rounded bell',[(.245,.65),(.26,.4),(.34,.16),(.39,.06),(.39,0),(.34,-.015),(.30,.07),(.24,.22),(.205,.54)],ebony)
 rod('Short ebony oboe',(0,0,.48),(0,0,2.73),.275,ebony,.225)
 collars([.61,1.77,2.67],.265)
 keywork([.82,1.13,1.44,1.88,2.17,2.45],.25)
 rod('Reed socket',(0,0,2.7),(0,0,2.92),.11,ebony,.09)
 rod('Reed binding',(0,0,2.9),(0,0,3.12),.085,reed_thread)
 for z in [2.92,2.97,3.02,3.07]:torus('Reed winding',(0,0,z),.087,.01,reed_thread,(0,0,0))
 # Two flattened cane blades: prominent enough to differentiate at tiny size.
 for side in [-1,1]:
  v=[(-.07,side*.052,3.10),(.07,side*.052,3.10),(.13,side*.03,3.64),(-.13,side*.03,3.64)]
  mesh('Double reed blade',v,[(0,1,2,3)],cane)
 rod('Reed slit',(-.125,-.032,3.635),(.125,-.032,3.635),.009,dark)

def clarinet():
 lathe('Clarinet flared bell',[(.285,.78),(.30,.56),(.37,.30),(.55,.06),(.59,.015),(.59,-.025),(.53,-.04),(.40,.14),(.30,.38),(.24,.70)],ebony)
 torus('Silver bell rim',(0,0,-.008),.576,.024,silver,(0,0,0))
 rod('Short clarinet body',(0,0,.65),(0,0,2.62),.275,ebony)
 collars([.72,1.74,2.55],.278)
 keywork([.90,1.18,1.45,1.89,2.17,2.43],.275,True)
 lathe('Pronounced barrel',[(.275,2.59),(.32,2.68),(.325,2.83),(.27,2.94)],ebony)
 collars([2.63,2.91],.283)
 # Curved mouthpiece has a rounded back and sloping front, with visible ligature.
 v=[];rings=18;segments=48
 for j in range(rings):
  t=j/(rings-1);z=2.92+.78*t;r=.24*(1-.68*t)
  for i in range(segments):
   a=2*pi*i/segments;v.append((r*cos(a),r*sin(a)+.13*t*t,z))
 f=[]
 for j in range(rings-1):
  for i in range(segments):f.append((j*segments+i,j*segments+(i+1)%segments,(j+1)*segments+(i+1)%segments,(j+1)*segments+i))
 f.append(tuple((rings-1)*segments+i for i in range(segments)))
 mesh('Curved black mouthpiece',v,f,ebony)
 sphere('Single cane reed',(0,-.196,3.25),(.12,.024,.29),cane)
 for z in [3.06,3.21]:torus('Silver ligature band',(0,.007,z),.24,.03,silver,(0,0,0))
 for z in [3.08,3.20]:rod('Ligature screw',(.2,-.11,z),(.32,-.11,z),.034,silver)

def horn():
 cx=-.38;cz=1.28
 for radius in [1.01,.77]:
  torus('Continuous round brass coil',(cx,.08,cz),radius,.112,brass)
 # A smaller return loop connects directly into the valve block.
 curve('Valve return loop',catmull([(-.71,.10,1.24),(-.84,.10,.77),(-.38,.10,.59),(.12,.10,.78),(.02,.10,1.24)],20),.092,brass)
 # Three distinct rotary valve cylinders and touch levers.
 for i in range(3):
  x=-.66+i*.30
  rod('Rotary valve',(x,-.10,1.23),(x,-.39,1.23),.16,brass)
  sphere('Rotary valve face',(x,-.405,1.23),(.15,.035,.15),brass_light)
  curve('Valve lever',[(x,-.39,1.34),(x,-.41,1.63),(x+.04,-.44,1.81)],.031,silver)
  sphere('Valve touch',(x+.04,-.44,1.83),(.105,.045,.07),silver)
  curve('Connected valve branch',catmull([(x,-.1,1.24),(x,.18,1.44),(x+.12,.18,1.80)],12),.065,brass)
 curve('Mouthpiece leadpipe',catmull([(-1.31,.04,1.40),(-1.50,.03,1.93),(-1.25,-.02,2.40),(-.95,-.03,2.50),(-.81,-.03,2.74)],15),.075,brass)
 rod('Mouthpiece shank',(-.81,-.03,2.7),(-.81,-.03,2.88),.068,silver)
 lathe_obj=lathe('Mouthpiece cup',[(.06,0),(.12,.12),(.12,.15),(.085,.13),(.03,.025)],silver)
 lathe_obj.location=(-.81,-.03,2.85)
 curve('Bell branch',catmull([(.08,.1,.38),(.62,.06,.40),(.95,.01,.69),(1.03,-.05,.92)],15),.15,brass)
 profile=[(.15,0),(.17,.20),(.22,.43),(.34,.68),(.55,.94),(.83,1.12),(.87,1.16),(.87,1.20),(.81,1.19),(.54,1.01),(.31,.76),(.20,.46),(.125,.12)]
 bell=lathe('Broad French horn bell',profile,brass)
 bell.location=(.87,-.03,.75)
 axis=Vector((.76,-.58,.61)).normalized();bell.rotation_euler=axis.to_track_quat('Z','Y').to_euler()
 # A rolled rim catches the same studio light as the coiled body.
 rim=torus('Rolled bell rim',(0,0,0),.852,.035,brass_light,(0,0,0))
 rim.rotation_euler=bell.rotation_euler
 rim.location=Vector(bell.location)+axis*1.18
 for a,b in [((-.42,.05,.34),(-.42,.05,.68)),((-.48,.05,2.00),(-.48,.05,2.25))]:rod('Coil brace',a,b,.035,brass_light)

def miniature_violin():
 obs=build('violin')
 # Sculpt the entire existing model consistently; shorten the neck and broaden body.
 for o in obs:
  if o.type=='CURVE':
   bpy.context.view_layer.objects.active=o;o.select_set(True)
   bpy.ops.object.convert(target='MESH');o.select_set(False)
  if o.type=='MESH':
   matrix=o.matrix_world.copy()
   for v in o.data.vertices:
    q=matrix@v.co
    q.x*=1.28
    q.z=q.z*.88 if q.z<1.4 else 1.232+(q.z-1.4)*.52
    v.co=q
   o.matrix_world.identity()
 return obs

def area(name,loc,power,size,color,target):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name
 o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color
 o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()

def render_one(name):
 global objects,brass,brass_light,cane,reed_thread
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);objects=[]
 brass=material('Satin golden brass',(.62,.34,.085),.82,.27)
 brass_light=material('Polished brass edge',(.76,.48,.16),.88,.20)
 cane=material('Warm cane reed',(.63,.39,.14),0,.52)
 reed_thread=material('Reed thread',(.30,.12,.045),0,.7)
 ebony.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.022,.017,.012,1)
 silver.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.66,.70,.74,1)
 silver.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.28
 if name=='violin':miniature_violin()
 else:globals()[name]()
 # Collect actual mesh/curve objects after conversion, and give each a coherent pose.
 obs=[o for o in bpy.context.scene.objects if o.type in {'MESH','CURVE'}]
 bpy.ops.object.empty_add();parent=bpy.context.object;parent.name=name.title()+' miniature'
 for o in obs:o.parent=parent
 parent.rotation_euler[1]=math.radians(-43 if name=='flute' else -10 if name!='horn' else 0)
 bpy.context.view_layer.update()
 corners=[o.matrix_world@Vector(v) for o in obs for v in o.bound_box]
 center=Vector([(min(p[i] for p in corners)+max(p[i] for p in corners))/2 for i in range(3)])
 direction=Vector((.22,-1,.17)).normalized()
 bpy.ops.object.camera_add(location=center+direction*12);cam=bpy.context.object
 cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO'
 bpy.context.scene.camera=cam
 right=cam.rotation_euler.to_matrix()@Vector((1,0,0));up=cam.rotation_euler.to_matrix()@Vector((0,1,0))
 w=max(p.dot(right) for p in corners)-min(p.dot(right) for p in corners)
 h=max(p.dot(up) for p in corners)-min(p.dot(up) for p in corners)
 cam.data.ortho_scale=max(w,h)*1.15
 area('Warm key',center+Vector((-3,-4,5)),520,4,(1,.84,.66),center)
 area('Cool rim',center+Vector((3,1,3)),650,3,(.68,.82,1),center)
 area('Broad front fill',center+Vector((1,-5,0)),260,4,(.90,.94,1),center)
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=True
 scene.render.resolution_x=1024;scene.render.resolution_y=1024;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
 scene.render.threads_mode='FIXED';scene.render.threads=6
 scene.world.color=(.18,.18,.18);scene.view_settings.view_transform='AgX'
 scene.render.filepath=str(OUT/(name+'.png'))
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')))
 bpy.ops.render.render(write_still=True)
 print('MINIATURE_DONE '+name,flush=True)

names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['flute','oboe','clarinet','violin','horn']
for name in names:render_one(name)
