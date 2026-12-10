"""Check export scale, geometry identities, animation framing and local package evidence."""
import json
import re
import struct
import subprocess
from pathlib import Path
from hashlib import sha256
import trimesh
ROOT=Path(__file__).resolve().parents[1]
V=ROOT/'verification'

def main():
    parts=json.loads((ROOT/'design/parts.json').read_text())
    report=json.loads((V/'digital_results.json').read_text())
    assert not report['mesh_screen_failed'],report['mesh_screen_failed']
    state=json.loads((ROOT/'interface/aida_hardware.json').read_text())
    traces=json.loads((ROOT/'interface/motion_traces.json').read_text())['traces']
    assert all(len(trace['verified_sequence'])==(trace['target']-trace['source'])%4 for trace in traces)
    assert len(traces)==16 and len(state['index']['stages'])==4
    assembly=ROOT/'design/AIDA_D01_Assembly.step'
    text=assembly.read_text(encoding='ascii',errors='replace')
    assert re.search(r'SI_UNIT\(\.MILLI\.,\.METRE\.\)',text)
    solids=len(re.findall(r'= MANIFOLD_SOLID_BREP\(',text))
    occurrences=len(re.findall(r'= NEXT_ASSEMBLY_USAGE_OCCURRENCE\(',text))
    assert solids>=len(parts) and occurrences>=87,(solids,occurrences)
    glb=ROOT/'previews/AIDA_D01.glb'
    raw=glb.read_bytes()
    magic,version,length,jlen=struct.unpack_from('<4sIII',raw)
    assert (magic,version,length)==(b'glTF',2,len(raw))
    tree=json.loads(raw[20:jlen+20])
    scene=trimesh.load_scene(glb)
    dimensions=scene.extents.tolist()
    assert .29<dimensions[0]<.36 and .21<dimensions[1]<.24 and .29<dimensions[2]<.36,dimensions
    assert len(tree['animations'])==1 and len(tree['animations'][0]['channels'])==6
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_format',
          '-show_streams',str(ROOT/'previews/AIDA_D01_motion.mp4')]))
    assert abs(float(probe['format']['duration'])-20)<.1
    video=next(s for s in probe['streams'] if s['codec_type']=='video')
    assert int(video['nb_frames'])==300,video
    path=ROOT/'manufacturing/packages/AIDA-D01'
    manifest=json.loads((path/'PRODUCT_MANIFEST.json').read_text())
    assert manifest['approved'] is False and len(manifest['components'])==len(parts)
    for item in manifest['components']:
        component=path/item['file']
        original=ROOT/'manufacturing/parts'/component.name
        assert sha256(component.read_bytes()).hexdigest()==sha256(original.read_bytes()).hexdigest()==item['sha256']
    evidence={'cad_unit':'mm','unique_solid_entities':solids,'component_occurrences':occurrences,'parts':len(parts),
      'glb_unit':'m','glb_extents_x_y_z_m':dimensions,'glb_mesh_count':len(scene.geometry),
      'animation_tracks':len(tree['animations'][0]['channels']),
      'video_duration_s':float(probe['format']['duration']),'video_frames':int(video['nb_frames']),
      'interface_traces':len(traces),'manifest_model_hashes_match':True,
      'physical_validation':False}
    (V/'delivery_audit.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps(evidence))

if __name__=='__main__':
    main()
