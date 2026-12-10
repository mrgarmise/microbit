"""Import the portable AIDA GLB into a fresh Blender document (background only)."""
from pathlib import Path
import bpy
assert bpy.app.background, 'Use Blender background mode to preserve existing scenes'
root=Path(__file__).resolve().parents[1]
for old in list(bpy.data.objects):
    bpy.data.objects.remove(old,do_unlink=True)
bpy.ops.import_scene.gltf(filepath=str(root/'previews/AIDA_D01.glb'))
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
scene.frame_end=385
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'previews/AIDA_D01.blend'))
print(f'Imported {len(scene.objects)} objects',flush=True)
