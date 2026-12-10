"""Reopen the Blender review source and check imported solids and animated carriage travel."""
from pathlib import Path
import json
import re
import bpy
import bmesh
ROOT=Path(__file__).resolve().parents[1]
parts=json.loads((ROOT/'design/parts.json').read_text())
scene=bpy.context.scene
tested=[]
issues=[]
for obj in scene.objects:
    stem=re.sub(r'_\d+$','',obj.name)
    if obj.type!='MESH' or stem not in parts:
        continue
    mesh=bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.remove_doubles(mesh,verts=list(mesh.verts),dist=1e-7)
    defects=sum(not edge.is_manifold for edge in mesh.edges)
    zero=sum(face.calc_area()<1e-14 for face in mesh.faces)
    if defects or zero:
        issues.append({'object':obj.name,'nonmanifold_edges':defects,'near_zero_faces':zero})
    tested.append(obj.name)
    mesh.free()
carriage=scene.objects.get('slide_0')
assert carriage is not None
scene.frame_set(1)
initial=carriage.matrix_basis.translation.copy()
scene.frame_set(97)
stroke=(carriage.matrix_basis.translation-initial).length
assert .0159<stroke<.0161,str(stroke)
assert len(tested)>=64,len(tested)
results={'objects':len(scene.objects),'print_mesh_instances_tested':len(tested),
         'mesh_edge_issues':issues,'slide_zero_travel_mm':round(stroke*1000,4),
         'scope':'Native Blender file on-disk reimport; original STL is the manufacturing geometry'}
(ROOT/'verification/blender_review.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results),flush=True)
