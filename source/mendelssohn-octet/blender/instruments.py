"""Original procedural string-instrument portraits for Mozart Quartet V2."""
import bpy,math,os,sys
from mathutils import Vector
from math import sin,cos,pi
R='/private/tmp/quartet-v2'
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

scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=64;scene.cycles.use_denoising=True
scene.render.resolution_x=640;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
scene.world.color=(.10,.10,.10);scene.view_settings.view_transform='AgX'
scene.render.threads_mode='FIXED';scene.render.threads=6

def area(name,loc,power,size,color):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;o.rotation_euler=(Vector((0,0,.4))-o.location).to_track_quat('-Z','Y').to_euler()
area('Warm softbox',(-3,-4,5),470,4,(1,.79,.55));area('Cool rim',(3,1,3),650,3,(.62,.76,1));area('Front fill',(1,-5,-1),110,3,(1,.89,.75))
bpy.ops.object.camera_add(location=(2,-12,3.2));cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=5.1
allinst=[]
for kind in ['violin','viola','cello']:
 obs=build(kind);allinst.append(obs)
 col=bpy.data.collections.new(kind.title());scene.collection.children.link(col)
 for o in obs:
  for old in list(o.users_collection):old.objects.unlink(o)
  col.objects.link(o)
 for o in obs:o.hide_render=True
for i,(name,idx) in enumerate([('violin-1',0),('violin-2',0),('viola',1),('cello',2)]):
 obs=allinst[idx]
 for o in obs:o.hide_render=False
 target=Vector((0,0,.65 if idx<2 else .42));cam.location=(1.4 if i%2==0 else -1.5,-12,2.6);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=5.05 if idx<2 else 5.8
 scene.render.filepath=R+'/'+name+'.png'
 if '--models-only' not in sys.argv:bpy.ops.render.render(write_still=True)
 for o in obs:o.hide_render=True
for idx,obs in enumerate(allinst):
 for o in obs:o.hide_render=(idx!=0);o.hide_set(idx!=0)
cam.location=(1.4,-12,2.6);cam.rotation_euler=(Vector((0,0,.65))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=5.05
bpy.ops.wm.save_as_mainfile(filepath=R+'/Quartet instruments.blend')
print('Finished quartet instrument portraits',flush=True)
