"""Stage the held Print Manager product and build an integrity-checked mission archive."""
from collections import Counter
from hashlib import sha256, md5
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile
from slice import PLATES
ROOT=Path(__file__).resolve().parents[1]
PM=Path.home()/'Projects/PRINTING/PrintManager'
SKILLS=Path.home()/'Projects/SkillLibrary'
PKG=ROOT/'manufacturing/packages/AIDA-D01'
V=ROOT/'verification'
RELEASE=ROOT/'release'

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def jsonwrite(p,d):
    p.write_text(json.dumps(d,indent=2)+'\n')

def print_extents(gcode):
    low=[float('inf')]*3
    high=[float('-inf')]*3
    xyze=[0.,0.,0.,0.]
    e_relative=True
    xyz_relative=False
    feature='Custom'
    extrusion=0
    arcs=0
    for line in gcode.decode('utf8',errors='replace').splitlines():
        if line.startswith('; FEATURE:'):
            feature=line.split(':',1)[1].strip()
        tokens=line.split(';',1)[0].strip().split()
        if not tokens:
            continue
        cmd=tokens[0]
        if cmd in ('M82','M83'):
            e_relative=cmd=='M83'
        if cmd in ('G90','G91'):
            xyz_relative=cmd=='G91'
        if cmd not in ('G0','G1','G2','G3','G92'):
            continue
        fields={t[0]:float(t[1:]) for t in tokens[1:]
                if re.fullmatch('[XYZEFIJ][-+]?([0-9]+([.][0-9]*)?|[.][0-9]+)',t)}
        before=xyze[:]
        for i,k in enumerate('XYZE'):
            if k in fields:
                relative=(e_relative if k=='E' else xyz_relative) and cmd!='G92'
                xyze[i]=fields[k]+(before[i] if relative else 0)
        if cmd=='G92' or 'E' not in fields or xyze[3]<=before[3] or feature in ('Custom','Undefined'):
            continue
        if before[:2]==xyze[:2] and cmd not in ('G2','G3'):
            continue
        points=[before,xyze]
        if cmd in ('G2','G3') and 'I' in fields and 'J' in fields:
            cx,cy=before[0]+fields['I'],before[1]+fields['J']
            r=math.hypot(fields['I'],fields['J'])
            start=math.atan2(before[1]-cy,before[0]-cx)
            end=math.atan2(xyze[1]-cy,xyze[0]-cx)
            sign=1 if cmd=='G3' else -1
            sweep=(sign*(end-start))%(2*math.pi) or 2*math.pi
            for a in (0,math.pi/2,math.pi,3*math.pi/2):
                if (sign*(a-start))%(2*math.pi)<=sweep:
                    points.append([cx+r*math.cos(a),cy+r*math.sin(a),xyze[2]])
            arcs+=1
        for point in points:
            for i in range(3):
                low[i]=min(low[i],point[i])
                high[i]=max(high[i],point[i])
        extrusion+=1
    return {'min_mm':low,'max_mm':high,'deposition_moves':extrusion,'arc_moves':arcs}

def slices(parts):
    total_s=total_g=0.0
    rows=[]
    counts=Counter(n for _,_, names in PLATES for n in names)
    for part,data in parts.items():
        assert counts[part]==data['quantity'],(part,counts[part],data['quantity'])
    for slug,material,names in PLATES:
        folder=ROOT/'manufacturing/plates'/slug
        result=json.loads((folder/'result.json').read_text())
        assert result['return_code']==0 and result['sliced_plates'], slug
        actual=Counter(Path(d['name']).stem for plate in result['sliced_plates'] for d in plate['objects'])
        assert actual==Counter(names),(slug,actual,Counter(names))
        project=folder/(slug+'.3mf')
        with zipfile.ZipFile(project) as container:
            assert container.testzip() is None
            settings=json.loads(container.read('Metadata/project_settings.config'))
            for plate in result['sliced_plates']:
                number=plate['id']
                gcode=folder/f'plate_{number}.gcode'
                internal=container.read(f'Metadata/plate_{number}.gcode')
                assert md5(internal).hexdigest()==md5(gcode.read_bytes()).hexdigest()
                first=json.loads(container.read(f'Metadata/plate_{number}.json'))
                assert all(0<=v<=180 for v in first['bbox_all']), (slug,first['bbox_all'])
                extents=print_extents(internal)
                assert extents['deposition_moves']>0 and all(
                    -.01<=v<=180.01 for v in extents['min_mm']+extents['max_mm']), (slug,number,extents)
                coords=[o['bbox'] for o in first['bbox_objects']]
                bins=plate.get('feature_type_times',{})
                support=sum(v for k,v in bins.items() if 'support' in k.lower())
                grams=sum(f['total_used_g'] for f in plate['filaments'])
                main=sum(f['main_used_g'] for f in plate['filaments'])
                seconds=plate['total_predication']
                total_s+=seconds
                total_g+=grams
                rows.append({'plate':f'{slug}/{number}','material':material,'part_count':len(plate['objects']),
                             'first_layer_object_bbox_mm':coords,'gcode_deposition_extents':extents,'time_s':round(seconds),
                             'material_g':round(grams,2),'support_s':round(support),
                             'filament_changes':plate['filament_change_times'],
                             'slicer_purge_g':0.0 if plate['filament_change_times']==0 else round(max(0,grams-main),3),
                             'warning':plate.get('warning_message',''),
                             'nozzle_diameter':settings.get('nozzle_diameter'),
                             'machine':settings.get('printer_settings_id'),
                             'project_sha256':digest(project)})
    output={'plate_count':len(rows),'part_count':sum(counts.values()),'total_seconds':round(total_s),
            'total_hours':round(total_s/3600,3),'total_material_g':round(total_g,2),
            'purge_g':sum(row['slicer_purge_g'] for row in rows),
            'support_seconds':sum(row['support_s'] for row in rows),'plates':rows}
    jsonwrite(V/'slice_summary.json',output)
    header=['# A1 mini digital slicing · D01','','Installed Bambu Studio 02.09.02.62 system A1 mini 0.4 mm nozzle profile, Textured PEI, three walls, 20% infill, 0.20 mm layer height. Timings and weights are slicer predictions. Purge below is slicer-reported color-change purge and excludes initial nozzle purge.','',
            '| Plate | Material | Pieces | Time min | Filament g | Support min |','|---|---|---:|---:|---:|---:|']
    for row in rows:
        header.append(f"| {row['plate']} | {row['material']} | {row['part_count']} | {row['time_s']/60:.1f} | {row['material_g']:.1f} | {row['support_s']/60:.1f} |")
    header+=['',f"**Total** {len(rows)} plates, {output['part_count']} pieces, {output['total_hours']:.2f} hours, {total_g:.1f} g. All projects contain same-hash sliced G-code. Placement bounds and part quantities were checked against each slicer result. The host wrapper cannot initialize X11 for plate thumbnails. Read slicer logs and review layer previews interactively before physical release."]
    (ROOT/'manufacturing/plates/SLICE_REPORT.md').write_text('\n'.join(header)+'\n')

def stage(parts):
    (PKG/'models').mkdir(parents=True,exist_ok=True)
    manifest={'schema_version':'2.1','product_id':'AIDA','revision':'D01',
              'name':'AIDA D01 digital prototype — held for measurement','approved':False,'components':[]}
    for name,data in sorted(parts.items()):
        src=ROOT/'manufacturing/parts'/f'{name}.stl'
        dst=PKG/'models'/src.name
        shutil.copyfile(src,dst)
        manifest['components'].append({'component_id':name,'file':f'models/{src.name}',
            'quantity':data['quantity'],'sha256':digest(dst),
            'constraints':{'geometry_locked':True,'material':data['material'],
                           'allowed_orientations':['original'],'layer_height':.2,
                           'supports_allowed':True,'batching_allowed':True},
            'preferences':{'minimize_purge':True}})
    doc=PKG/'PRODUCT_MANIFEST.json'
    jsonwrite(doc,manifest)
    ledger=V/'print_manager_ledger.json'
    jsonwrite(ledger,{'product_id':'AIDA','revision':'D01','manifest_sha256':digest(doc),
                      'mandatory_by_component':{c['component_id']:c['constraints'] for c in manifest['components']}})
    # Products use the installed 2.1 schema and an offline validator. Nothing is written in Print Manager.
    with (V/'print_manager_contract.json').open('w') as out:
        subprocess.run([sys.executable,'-B',str(PM/'product_contract.py'),str(doc)],
                       stdout=out,check=True)
    review_output=V/'print_manager_ice.next.json'
    review_output.unlink(missing_ok=True)
    subprocess.run([str(SKILLS/'environments/ice-handoff/bin/python'),'-B',
                    str(SKILLS/'tools/ice_pm_interop.py'),str(PKG),'--ledger',str(ledger),
                    '--out',str(review_output)],check=True,stdout=subprocess.DEVNULL)
    review_output.replace(V/'print_manager_ice.json')
    review=json.loads((V/'print_manager_ice.json').read_text())
    assert review['status']=='local_review_only' and not review['errors'],review['errors']

def archive():
    zip_path=RELEASE/'AIDA_D01_Digital_Prototype.zip'
    manifest=RELEASE/'SHA256SUMS.txt'
    exclusions={zip_path,manifest,RELEASE/'ZIP.sha256'}
    items=sorted(p for p in ROOT.rglob('*') if p.is_file() and p not in exclusions and
                 '__pycache__' not in p.parts and 'frames' not in p.parts)
    manifest.write_text(''.join(f'{digest(p)}  {p.relative_to(ROOT)}\n' for p in items))
    with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as out:
        for p in (*items,manifest):
            out.write(p,Path('AIDA')/p.relative_to(ROOT))
    with zipfile.ZipFile(zip_path) as out:
        assert out.testzip() is None
        assert len(out.namelist())==len(items)+1
        for entry in manifest.read_text().splitlines():
            expected,name=entry.split('  ',1)
            assert sha256(out.read('AIDA/'+name)).hexdigest()==expected,name
    (RELEASE/'ZIP.sha256').write_text(f'{digest(zip_path)}  {zip_path.name}\n')

if __name__=='__main__':
    if '--zip' in sys.argv:
        archive()
    else:
        pieces=json.loads((ROOT/'design/parts.json').read_text())
        slices(pieces)
        stage(pieces)
