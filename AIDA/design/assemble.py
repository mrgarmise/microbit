"""Create a named, metre-zero CAD assembly in STEP at any requested rotor angle."""
from pathlib import Path
import argparse
from build123d import Align, Box, Compound, Cylinder, Location, Pos, Rot, export_step, import_step
from parameters import *
ROOT=Path(__file__).resolve().parents[1]
A=Align.CENTER
M=Align.MIN
LIBRARY={}

def part(name,identifier=None,transform=None):
    if name not in LIBRARY:
        LIBRARY[name]=import_step(str(ROOT/'design/step'/f'{name}.step'))
    instance=(transform or Location())*LIBRARY[name]
    instance.label=identifier or name
    return instance

def group(name,objects):
    node=Compound(label=name,children=objects)
    return node

def tube(label,x,y,z,outer,inner,h):
    at=Pos(x,y,z)
    solid=at*(Cylinder(outer,h,align=(A,A,M))-Cylinder(inner,h+1,align=(A,A,M)))
    solid.label=label
    return solid

def box(label,x,y,z,w,d,h):
    shape=Pos(x,y,z)*Box(w,d,h)
    shape.label=label
    return shape

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--angle',type=float,default=0)
    args=parser.parse_args()
    angle=args.angle
    base=[part(n) for n in ['base_deck','mast_socket','stepper_plate','drive_service_guard',
        'nameplate_blank','closed_track_cam','cam_mast_clamp','index_sensor_stand',
        'fixed_core_bridge','pitch_servo_tab','mouth_board_saddle','breakout_tray','driver_wire_tray']]
    for k in range(4):
        for name in ('rear_vessel_foot' if k==2 else 'vessel_foot','rim_clip','foot_joint_strap','vented_floor_sector'):
            base.append(part(name,f'{name}_{k}',Rot(0,0,k*90)))
    for sx in (-23,23):
        base.append(part('motor_spacer',f'motor_spacer_{sx}',Pos(sx,-MOTOR_CENTER+23-31,0)))
    base.extend([part('pitch_pivot_stand','positive_X_pitch_stand'),
                part('pitch_pivot_stand','negative_X_pitch_stand',Pos(-104,0,0)),
                tube('Mast 40 x 34',0,0,9,20,17,102),
                tube('6808 lower',0,0,42,26,20,7),
                tube('6808 upper',0,0,58,26,20,7),
                box('Motor body envelope',0,-MOTOR_CENTER,23.5,42,42,39),
                box('Microbit PCB envelope',0,91,129,51.6,1.6,42),
                box('Breakout provisional mounting envelope',0,25,123,56,48,6)])
    core=[part('pitch_cradle'),part('pitch_crank')]
    for i,x in enumerate((EYE_X,-EYE_X)):
        p=Pos(x,EYE_Y,EYE_Z)
        core.extend([part('globe_half',f'globe_{i}_top',p),
                     part('globe_half',f'globe_{i}_bottom',p*Rot(180,0,0)),
                     part('globe_horn_adapter',f'globe_{i}_adapter',p*Pos(0,0,17)),
                     box(f'YawServo{i} envelope',x,63,191.5,12.2,23,24)])
    core.append(box('Pitch servo envelope',-45,46,153.5,23,23,12.2))
    rotate=Rot(0,0,angle)
    rotor=[part('rotor_bearing_hub',transform=rotate),part('gear_84t',transform=rotate),
           part('gear_18t',transform=Pos(0,-MOTOR_CENTER,0)*Rot(0,0,-angle*RING_TEETH/PINION_TEETH))]
    for k in range(4):
        phase=angle-k*90
        lok=Rot(0,0,phase)
        trans=lok*Pos(0,lift(phase),0)
        stage=[part(name,f'{name}_{k}',lok) for name in ('rotor_spoke','dual_rod_bridge',f'code_flag_{k}')]
        stage.extend([part('radial_carriage',f'slide_{k}',trans),part(f'mask_{k+1}',transform=trans)])
        for x in (-ROD_X,ROD_X):
            rod=lok*Pos(x,44,RAIL_Z)*Rot(-90,0,0)*Cylinder(3,82,align=(A,A,M))
            rod.label=f'Slide rod {k} {x}'
            stage.append(rod)
        stage.append(trans*tube(f'MR103_{k}',0,FOLLOWER_R,75.55,5,1.5,4))
        rotor.append(group(f'Stage {k}: {STAGES[k]}',stage))
    disc=Pos(0,0,LID_RIM_Z)*Cylinder(JAR_OD/2,LID_THICKNESS,align=(A,A,M))
    disc.label='Clear lid'
    cover=group('Provisional acrylic cover',[tube('Clear tube 294 ID',0,0,COVER_BASE_Z,JAR_OD/2,JAR_ID/2,JAR_CLEAR_HEIGHT),disc])
    assembly=group('AIDA D01',[group('Fixed frame',base),group('Eye cartridge',core),
                               group('Carousel and drive',rotor),cover])
    output=ROOT/'design'/('AIDA_D01_Assembly.step' if angle==0 else f'AIDA_D01_Assembly_{angle:g}deg.step')
    assert export_step(assembly,str(output))
    print(f'{output.name}: {len(assembly.solids())} solids in {len(assembly.children)} groups')

if __name__=='__main__':
    main()
