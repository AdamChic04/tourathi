"""Create a metric Blender scene and eye-height walk-through from any TouRathi GLB.
Run: blender -b --python tools/ar/blender_walkthrough.py -- model.glb output.blend
This is an offline visual review, not camera AR and not an archaeological survey.
The app's original custom evidence attributes are never modified.
"""
import bpy, json, struct, sys, tempfile, math
from pathlib import Path
from mathutils import Vector

def compatibility_copy(src, dst):
    raw = Path(src).read_bytes()
    magic, version, total = struct.unpack_from("<4sII", raw)
    if magic != b"glTF" or version != 2 or total != len(raw):
        raise ValueError("Expected GLB 2.0")
    size, kind = struct.unpack_from("<I4s", raw, 12)
    if kind != b"JSON": raise ValueError("Missing JSON chunk")
    doc = json.loads(raw[20:20+size])
    # The app uses custom byte-encoded shader attributes, not standard Blender materials.
    # Removing those attributes on a temporary copy avoids Blender 4.3's scalar importer issue.
    for mesh in doc["meshes"]:
        for primitive in mesh["primitives"]:
            primitive["attributes"] = {k:v for k,v in primitive["attributes"].items() if not k.startswith("_")}
    data = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    data += b" " * (-len(data) % 4)
    tail = raw[20+size:]
    Path(dst).write_bytes(struct.pack("<4sII",magic,version,20+len(data)+len(tail))+
                         struct.pack("<I4s",len(data),b"JSON")+data+tail)

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    src, output=map(Path,args[:2])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with tempfile.TemporaryDirectory() as tmp:
        clean=Path(tmp)/"preview.glb"; compatibility_copy(src,clean)
        bpy.ops.import_scene.gltf(filepath=str(clean))
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1
    objects=[o for o in scene.objects if o.type=='MESH']
    if not objects: raise RuntimeError("No imported geometry")
    bounds=[o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    lo=Vector(tuple(min(v[i] for v in bounds) for i in range(3)))
    hi=Vector(tuple(max(v[i] for v in bounds) for i in range(3)))
    print("WALKTHROUGH_MODEL",json.dumps({"mesh_objects":len(objects),"vertices":sum(len(o.data.vertices) for o in objects),"triangles":sum(len(o.data.polygons) for o in objects),"bounds_m":[list(lo),list(hi)]}),flush=True)
    # Vertex alpha in the input encodes evidence, not surface transparency.
    for mat in bpy.data.materials:
        if not mat.use_nodes: continue
        for node in mat.node_tree.nodes:
            if node.type=='BSDF_PRINCIPLED':
                alpha=node.inputs['Alpha']
                for link in list(alpha.links): mat.node_tree.links.remove(link)
                alpha.default_value=1
                node.inputs['Roughness'].default_value=.9
    world=bpy.data.worlds.new('Jordan daylight');scene.world=world;world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.92,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.4
    bpy.ops.object.light_add(type='SUN',location=(10,-15,20))
    sun=bpy.context.object; sun.rotation_euler=(math.radians(32),math.radians(-28),math.radians(-40));sun.data.energy=2.5;sun.data.angle=math.radians(5)
    # GLTF +Z visitor-facing maps to Blender -Y; walk outside the model's front along a
    # wide inspection arc, not a suggested real-world route. Real path access requires site survey.
    evidence_vertices=[]
    for o in objects:
        color=o.data.color_attributes.active_color
        if color and color.domain=='CORNER':
            indices={loop.vertex_index for loop in o.data.loops if color.data[loop.index].color[3] >= .32}
            evidence_vertices.extend(o.matrix_world @ o.data.vertices[i].co for i in indices)
    if evidence_vertices:
        lo=Vector(tuple(min(v[i] for v in evidence_vertices) for i in range(3)))
        hi=Vector(tuple(max(v[i] for v in evidence_vertices) for i in range(3)))
    cx=(lo.x+hi.x)/2
    width=max(hi.x-lo.x,8)
    front=lo.y
    y=front-max(width*.55,7)
    depsgraph=bpy.context.evaluated_depsgraph_get()
    def floor_at(x,y):
        hit,p,*_=scene.ray_cast(depsgraph,Vector((x,y,hi.z+30)),Vector((0,0,-1)))
        return p.z if hit else lo.z

    bpy.ops.object.camera_add()
    camera=bpy.context.object;camera.name='Eye height 1.65 m';camera.data.lens=25;camera.data.clip_end=500;scene.camera=camera
    for frame,x,yy in [(1,cx-width*.64,y+width*.18),(81,cx,y),(161,cx+width*.64,y+width*.18)]:
        camera.location=(x,yy,floor_at(x,yy)+1.65)
        target=Vector((cx,front+1,max(1.65,(hi.z+lo.z)*.40)))
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        camera.keyframe_insert(data_path='location',frame=frame)
        camera.keyframe_insert(data_path='rotation_euler',frame=frame)
    scene.frame_start=1;scene.frame_end=161;scene.render.fps=24
    scene.render.engine='CYCLES';scene.cycles.samples=96;scene.cycles.use_denoising=False
    scene.render.resolution_x=900;scene.render.resolution_y=540;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX'
    scene.frame_set(81)
    output.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()))
    if '--stills' in args:
        for frame in (1,81,161):
            scene.frame_set(frame);scene.render.filepath=str(output.with_name(f'walk-{frame:03}.png'))
            bpy.ops.render.render(write_still=True)

if __name__=='__main__':main()
