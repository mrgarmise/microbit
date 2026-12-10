"""Slice ordered, single-material A1 mini plates using the installed Bambu system presets."""
import json, os, re, subprocess, sys, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'manufacturing/plates'
BBL=Path.home()/'.var/app/com.bambulab.BambuStudio/config/BambuStudio/system/BBL'
CLI=Path.home()/'Projects/PRINTING/bambu-studio-cli'
PARTS=ROOT/'manufacturing/parts'
PLATES=[
    ('01_eyes','PLA',['globe_half']*4),
    ('02_eye_frame','PETG',['fixed_core_bridge','pitch_cradle','pitch_pivot_stand','pitch_pivot_stand',
         'pitch_servo_tab','pitch_crank','globe_horn_adapter','globe_horn_adapter']),
    ('03_base','PETG',['base_deck']),
    ('04_base_fittings','PETG',['vessel_foot']*3+['rear_vessel_foot']+['foot_joint_strap']*4),
    ('04b_floor_a','PETG',['vented_floor_sector']*2),
    ('04c_floor_b','PETG',['vented_floor_sector']*2),
    ('05_cam','PETG',['closed_track_cam']),
    ('06_drive','PETG',['gear_84t','gear_18t','rotor_bearing_hub','cam_mast_clamp','mast_socket','stepper_plate']),
    ('07_carrier_a','PETG',['rotor_spoke','dual_rod_bridge','radial_carriage']*2),
    ('08_carrier_b','PETG',['rotor_spoke','dual_rod_bridge','radial_carriage']*2),
    ('09_wiring','PETG',['driver_wire_tray','breakout_tray','mouth_board_saddle','index_sensor_stand']),
    ('10_covers','PETG',['rim_clip']*4+['drive_service_guard','motor_spacer','motor_spacer']),
    ('11_factory','PLA',['mask_1','nameplate_blank','code_flag_0']),
    ('12_overworked','PLA',['mask_2','code_flag_1']),
    ('13_disillusioned','PLA',['mask_3','code_flag_2']),
    ('14_expired','PLA',['mask_4','code_flag_3']),
]
def profile(kind,name):
    directory=BBL/kind
    def load(n):
        path=directory/(n+'.json')
        data=json.loads(path.read_text())
        parent=data.get('inherits')
        return {**(load(parent) if parent else {}),**data}
    data=load(name)
    data.pop('inherits',None)
    return data

def main():
    OUT.mkdir(exist_ok=True)
    (OUT/'profiles').mkdir(exist_ok=True)
    profiles={
      'machine':profile('machine','Bambu Lab A1 mini 0.4 nozzle'),
      'process':profile('process','0.20mm Standard @BBL A1M'),
      'PLA':profile('filament','Bambu PLA Basic @BBL A1M'),
      'PETG':profile('filament','Bambu PETG HF @BBL A1M'),
    }
    profiles['process'].update({'wall_loops':'3','sparse_infill_density':'20%',
         'enable_support':'1','support_type':'normal(auto)','support_on_build_plate_only':'1',
         'curr_bed_type':'Textured PEI Plate','brim_type':'no_brim','prime_tower_enable':'0'})
    paths={name:OUT/'profiles'/f'{name}.json' for name in profiles}
    for name,data in profiles.items():
        paths[name].write_text(json.dumps(data,indent=2)+'\n')
    for name,material,parts in PLATES:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        folder=OUT/name
        folder.mkdir(exist_ok=True)
        cmd=[str(CLI),'--load-settings',f"{paths['machine']};{paths['process']}",
             '--load-filaments',str(paths[material]),'--arrange','1','--slice','0',
             '--mstpp','90','--outputdir',str(folder),'--export-3mf',name+'.3mf',
             *[str(PARTS/(part+'.stl')) for part in parts]]
        print(name,flush=True)
        with (folder/'slice.log').open('w') as log:
            try:
                subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=160,check=True,
                               env={**os.environ,'OMP_NUM_THREADS':'2','TBB_NUM_THREADS':'2'})
            except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as error:
                log.write(str(error)+'\n')
                print('FAILED',name,flush=True)

if __name__=='__main__':
    main()
