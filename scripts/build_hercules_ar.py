"""TouRathi's original interpretive Temple of Hercules study model, Blender 4.x.
The 43 x 27 m podium, six-column facade and 13.5 m columns follow ACOR.
Roof/cella, stair treatment and decorative details are hypotheses, not surveyed geometry.
Export at 1:50 for tabletop AR; all construction coordinates below are in metres.
Run: blender -b -t 4 --python scripts/build_hercules_ar.py -- web/ar
"""
import bpy, math, sys, random
from pathlib import Path
from mathutils import Vector
out = Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'web/ar').resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(9)

def material(name, color, roughness=.85):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=roughness
    return m
stone=[material('Local limestone '+str(i),c) for i,c in enumerate([
    (.74,.62,.45),(.79,.67,.49),(.70,.59,.43),(.82,.71,.54),(.76,.65,.48)])]
trim=material('Pale carved limestone',(.87,.76,.58))
dark=material('Weathered joint',(.43,.34,.23))
roof=material('Conjectural clay roof',(.38,.20,.12))
roof_light=material('Clay roof ridge',(.47,.26,.16))
inner=material('Shaded cella entrance',(.22,.16,.10))
floor=material('Limestone paving',(.66,.55,.40))

def box(name, x,y,z,sx,sy,sz,mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x,y,z))
    o=bpy.context.object;o.name=name;o.dimensions=(sx,sy,sz)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    return o

def lathe(name,x,y,z,profile,mat,flutes=0):
    # Profile is [(z, radius)] with z in metres, optionally with fluted perimeter.
    n=64 if flutes else 32
    vs=[]; fs=[]
    for i,(h,r) in enumerate(profile):
        for j in range(n):
            a=2*math.pi*j/n
            rr=r*(1-.032*(1+math.cos(flutes*a)) if flutes else 1)
            vs.append((x+rr*math.cos(a),y+rr*math.sin(a),z+h))
    for i in range(len(profile)-1):
        for j in range(n):
            k=(j+1)%n
            fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    fs.extend([tuple(reversed(range(n))),tuple((len(profile)-1)*n+j for j in range(n))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    for p in o.data.polygons:
        if len(p.vertices)==4:p.use_smooth=True
    return o

def prism(name,w,front,back,eave,ridge,mat):
    vs=[(-w/2,front,eave),(w/2,front,eave),(0,front,ridge),
        (-w/2,back,eave),(w/2,back,eave),(0,back,ridge)]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vs,[],[(0,2,1),(3,4,5),(0,1,4,3),(0,3,5,2),(1,2,5,4)])
    mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(mat)
    return o

# Overall podium footprint: 27 x 43 m.
box('Podium foot — 27 × 43 m',0,0,.32,27,43,.64,dark)
box('Lower plinth',0,0,.7,26.7,42.7,.22,trim)
# Upper podium covers cella, with broad stair access from front (y=-21.5).
box('Main upper podium',0,3.05,1.72,26.2,36.7,1.84,stone[0])
# Masonry seams and slight natural stone variation around visible podium.
for y in [-15.3,21.3]:
    for row in range(2):
        for j in range(9):
            box('Podium facing',-11.65+j*2.9,y,1.10+row*.77,2.86,.14,.73,stone[(j+row)%5])
for x in [-13.12,13.12]:
    for row in range(2):
        for j in range(12):
            box('Podium side facing',x,-13.7+j*3,1.10+row*.77,.14,2.96,.73,stone[(j+row)%5])
box('Podium cornice',0,3.05,2.74,26.6,37.1,.25,trim)
for i in range(8):
    # Solid risers rise from the lower plinth to the upper podium.
    top=.80+(i+1)*.265
    box('Approach step',0,-21.04+i*.78,(.64+top)/2,24.9,.94,top-.64,stone[i%5])
# Paving deliberately understated to keep the architectural silhouette readable.
for ix in range(8):
    for iy in range(11):
        box('Paving slab',-11.4+ix*3.25,-13.7+iy*3.15,2.89,3.21,3.11,.11,stone[(ix+iy)%5])

# Six columns at the front, documented combined height 13.5 m.
base_z=2.95
for i,x in enumerate([-10.2,-6.12,-2.04,2.04,6.12,10.2]):
    y=-11.75
    box('Square column plinth',x,y,base_z+.23,2.55,2.55,.46,trim)
    lathe('Attic base',x,y,base_z+.46,[(0,1.13),(.15,1.26),(.33,1.26),(.45,1.08),(.64,1.07),(.76,1.15)],trim)
    for d in range(5):
        lo=1.22+d*2.16; hi=lo+2.13
        r0=1.065-.18*d/5;r1=1.065-.18*(d+1)/5
        lathe('Fluted shaft drum',x,y,base_z,[(lo,r0),(lo+.07,r0),(hi-.05,r1),(hi,r1)],stone[(i+d)%5],flutes=16)
    lathe('Capital neck',x,y,base_z,[(11.98,.88),(12.10,.91),(12.22,1.03),(12.36,1.05)],trim)
    lathe('Interpretive capital',x,y,base_z,[(12.36,1.04),(12.48,1.17),(12.75,1.0),(12.98,1.18),(13.19,1.32)],trim)
    box('Capital abacus',x,y,base_z+13.345,2.63,2.63,.31,trim)

# Cella with open doorway and stone coursing — probable massing only.
wall_bottom=2.95; wall_top=16.45
for side,x in [('west',-9.8),('east',9.8)]:
    for row in range(7):
        for j in range(9):
            box('Cella '+side+' ashlar',x,-5.65+j*2.72,wall_bottom+.96+row*1.92,1.45,2.69,1.89,stone[(j+row)%5])
for row in range(7):
    for j in range(7):
        box('Cella rear ashlar',-8.58+j*2.86,18.3,wall_bottom+.96+row*1.92,2.82,1.5,1.89,stone[(j+row+2)%5])
# Door opening is framed by two masonry wings.
for side in [-1,1]:
    for row in range(7):
        for j in range(3):
            box('Cella front wing',side*(4.7+j*2.55),-6.35,wall_bottom+.96+row*1.92,2.51,1.4,1.89,stone[(j+row+1)%5])
    box('Door jamb',side*3.25,-6.98,7.05,.72,.35,8.2,trim)
box('Door lintel',0,-6.85,11.48,7.2,.9,1.05,trim)
box('Cella wall over doorway',0,-6.35,14.22,7.0,1.4,4.4,stone[2])
box('Recessed entrance',0,-5.35,7.1,5.8,.18,8.0,inner)
# Layered entablature and triangular pediment; exact historic forms unknown.
for z,w,d,h,m in [(16.72,25.0,34.1,.55,trim),(17.17,25.0,34.1,.35,stone[1]),(17.85,25.3,34.4,1.0,stone[2]),(18.48,25.7,34.8,.28,trim),(18.79,26.1,35.1,.32,trim)]:
    box('Entablature course',0,2.2,z,w,d,h,m)
for x in range(-11,12):
    box('Cornice dentil',x,-15.05,18.29,.48,.36,.31,trim)
prism('Front and rear pediment mass',25.4,-15.2,19.55,18.95,24.05,stone[1])
# Roof sits just above pediment; two clay-toned slopes (hypothetical).
angle=math.atan2(5.38,13)
for sign in [-1,1]:
    o=box('Interpretive roof slope',sign*6.5,2.17,21.93,math.hypot(13,5.38)+.35,35.35,.32,roof)
    o.rotation_euler[1]=sign*angle
# Limestone raking cornices on front face.
for sign in [-1,1]:
    o=box('Raking cornice',sign*6.5,-15.55,21.78,math.hypot(13,5.38)+.35,.48,.50,trim)
    o.rotation_euler[1]=sign*angle
box('Ridge cap',0,2.17,24.5,.48,35.5,.28,roof_light)

# Join components by material to limit draw calls; scale to miniaturised AR.
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
groups={m:[o for o in meshes if len(o.data.materials) and o.data.materials[0]==m] for m in bpy.data.materials}
for m,group in groups.items():
    if not group:continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in group:o.select_set(True)
    bpy.context.view_layer.objects.active=group[0]
    if len(group)>1:bpy.ops.object.join()
    o=bpy.context.object;o.name=m.name
bpy.ops.object.select_all(action='SELECT')
# Apply world-space bounds scaling around origin, not by local object pivot.
for o in list(bpy.context.selected_objects):
    if o.type=='MESH':
        from mathutils import Matrix
        o.matrix_world=Matrix.Scale(.02,4) @ o.matrix_world
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
bpy.ops.export_scene.gltf(filepath=str(out/'hercules.glb'),export_format='GLB',use_selection=True,export_apply=True)
# Model Viewer generates the native USDZ for Apple Quick Look when needed.
# Render a poster of the actual GLB geometry, not an unrelated photo.
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.object.camera_add(location=(1.32,-1.72,1.1))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.23))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=1.27
scene=bpy.context.scene;scene.camera=cam;scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO';scene.display.shading.studiolight_rotate_z=.4
scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True
scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH'
scene.display.shading.show_specular_highlight=True
scene.display.shading.background_type='WORLD'
scene.world=bpy.data.worlds.new('Warm studio');scene.world.color=(.14,.17,.15)
scene.render.resolution_x=1200;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(out/'hercules-poster.png')
scene.render.film_transparent=False
bpy.ops.render.render(write_still=True)
print('COMPLETE',out)
# Convert the rendered PNG to WebP with Pillow after this script exits.

