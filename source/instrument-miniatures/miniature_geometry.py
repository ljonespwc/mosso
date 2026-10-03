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
