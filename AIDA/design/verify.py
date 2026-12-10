"""Read the delivered STL files and check envelope, gear, cam and mesh metrics."""
import csv, json
from math import pi, sin, cos, radians, sqrt
from pathlib import Path
import numpy as np
import trimesh
from parameters import *
ROOT=Path(__file__).resolve().parents[1]
METADATA=json.loads((ROOT/'design/parts.json').read_text())
GRID=np.linspace(0,360,3601)
V=ROOT/'verification'
ASSEMBLY=ROOT/'design/step'

def asset(name):
    return trimesh.load_mesh(ASSEMBLY/f'{name}.stl')

def mesh_check():
    output={}
    for name,data in METADATA.items():
        mesh=trimesh.load_mesh(ROOT/'manufacturing/parts'/f'{name}.stl')
        dimensions=np.asarray(mesh.extents)
        output[name]={
            'watertight':bool(mesh.is_watertight),'winding_consistent':bool(mesh.is_winding_consistent),
            'connected':len(mesh.split(only_watertight=False))==1,
            'degenerate_faces':int(np.sum(mesh.area_faces<1e-10)),
            'triangles':int(len(mesh.faces)),
            'dimensions_mm':dimensions.round(3).tolist(),
            'size_delta_mm':float(np.max(abs(dimensions-data['plate_dimensions_mm']))),
            'positive_volume':bool(mesh.volume>0),
            'volume_delta_pct':round(abs(mesh.volume/data['volume_mm3']-1)*100,3),
            'provisional_usable_174mm_footprint':bool(max(dimensions[:2])<=174 and dimensions[2]<=180),
        }
    (V/'mesh_qa.json').write_text(json.dumps(output,indent=2)+'\n')
    return output

def rmax(vertices):
    return float(np.linalg.norm(vertices[:,:2],axis=1).max())

def box_vertices(x,y,z,w,d,h):
    return np.array([[x+i*w/2,y+j*d/2,z+k*h/2]
                     for i in (-1,1) for j in (-1,1) for k in (-1,1)])

def pitch_vertices(vertices, degrees):
    points=vertices-np.array([0,EYE_Y,EYE_Z])
    a=radians(degrees)
    return points@np.array([[1,0,0],[0,cos(a),sin(a)],[0,-sin(a),cos(a)]])+[0,EYE_Y,EYE_Z]

def min_segment_distance(points,ring):
    starts=ring[:-1]
    vec=np.diff(ring,axis=0)
    path=[]
    for subset in np.array_split(points,16):
        delta=subset[:,None,:]-starts
        t=np.clip(np.sum(delta*vec,axis=-1)/np.sum(vec*vec,axis=-1),0,1)
        dist=np.linalg.norm(delta-t[:,:,None]*vec,axis=-1)
        path.extend(np.min(dist,axis=1).tolist())
    return np.asarray(path)

def mesh_loops(mesh,z):
    cut=mesh.section(plane_origin=(0,0,z),plane_normal=(0,0,1))
    if cut is None:
        raise RuntimeError(f'No section at {z}')
    return [np.asarray(loop)[:,:2] for loop in cut.discrete]

def cam_check():
    cam=asset('closed_track_cam')
    loops=sorted(mesh_loops(cam,78),key=lambda p:np.linalg.norm(p,axis=1).max())
    assert len(loops)==8,len(loops)
    inner,outer,rim=loops[-3:]
    track=np.array([polar(FOLLOWER_R+lift(angle),angle) for angle in GRID])
    gap_in=min_segment_distance(track,inner)
    gap_out=min_segment_distance(track,outer)
    theta=radians(RAMP)
    max_slope=2*TRAVEL/1000/theta
    phase=np.linspace(0,1,2001)
    r=(FOLLOWER_R+TRAVEL*(phase-np.sin(2*pi*phase)/(2*pi)))/1000
    slope=TRAVEL/1000*(1-np.cos(2*pi*phase))/theta
    second=TRAVEL/1000*2*pi*np.sin(2*pi*phase)/(theta**2)
    curvature=np.divide(abs(r*r+2*slope*slope-r*second),(r*r+slope*slope)**1.5)
    return {'nominal_outside_radius_mm':rmax(cam.vertices),
            'path_samples_per_rev':len(GRID),
            'minimum_as_built_track_clearance_mm':float(min(gap_in.min(),gap_out.min())-FOLLOWER_OD/2),
            'outside_wall_lower_bound_mm':float(np.linalg.norm(rim,axis=1).min()-np.linalg.norm(outer,axis=1).max()),
            'minimum_curvature_radius_mm':float(1000/curvature.max()),
            'peak_pressure_angle_deg':float(np.degrees(np.arctan(abs(slope)/r)).max()),
            'max_dr_dtheta_m_per_rad':max_slope}

def collate_motion():
    mask_meshes=[asset(f'mask_{i}') for i in range(1,5)]
    z_overlap_fixed=['fixed_core_bridge','pitch_pivot_stand','pitch_servo_tab','mouth_board_saddle','breakout_tray']
    fixed_xyz=[asset(name).vertices for name in z_overlap_fixed]
    fixed_xyz.extend([asset('pitch_pivot_stand').vertices+[-104,0,0],
        box_vertices(0,91,129,51.6,11.65,42),box_vertices(0,27,125,70,56,17),
        box_vertices(-46,46,153.5,25,25,13),box_vertices(-62,56,146,4,31,5),
        # Stationary wire reserve constrained to the inboard side of both rods.
        box_vertices(0,25,130,36,50,26)])
    fixed=max(rmax(x) for x in fixed_xyz)
    moving_xyz=np.vstack([asset('pitch_cradle').vertices,asset('pitch_crank').vertices,
          box_vertices(23,63,191.5,13.2,24.5,25),box_vertices(-23,63,191.5,13.2,24.5,25),
          box_vertices(0,51,185,33,16,22)])
    pitch_steps=np.linspace(-PITCH,PITCH,177)
    sweep=max(rmax(pitch_vertices(moving_xyz,p)) for p in pitch_steps)
    rotation_interpolation=float(np.linalg.norm(moving_xyz[:,1:]-[EYE_Y,EYE_Z],axis=1).max()*radians(.125))
    analytic_globes=sqrt(EYE_X**2+EYE_Y**2)+GLOBE
    core=max(fixed,sweep+rotation_interpolation,analytic_globes)
    inner=np.array([m.vertices[:,1].min() for m in mask_meshes])
    outer=np.array([rmax(m.vertices+[0,TRAVEL,0]) for m in mask_meshes])
    asym=[]
    for mesh in mask_meshes:
        angular=np.degrees(np.arctan2(abs(mesh.vertices[:,0]),mesh.vertices[:,1]))
        asym.append(float(angular.max()))
    cross_collision_lower=float(min(inner))*sin(radians(90-2*max(asym)))
    rows=[]
    for angle in GRID:
        lifts=[lift(float(angle)-90*i) for i in range(4)]
        rows.append([round(float(angle),2),*map(lambda v:round(v,5),lifts),
                     round(float(min(inner+lifts)-core),5)])
    with (V/'rotor_sweep.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['rotor_deg','stage0_radial_mm','stage1_radial_mm','stage2_radial_mm',
                    'stage3_radial_mm','mask_to_core_radial_lower_bound_mm'])
        w.writerows(rows)
    axial_plate_top=float(asset('stepper_plate').bounds[1,2])
    axial_gear_bottom=float(asset('gear_84t').bounds[0,2])
    guide_plane=float(asset('dual_rod_bridge').bounds[1,2])
    bridge_bottom=111.0 # collar bottom is radially inboard of the guides
    return {
         'fixed_core_max_r_mm':fixed,'combined_motion_core_max_r_mm':core,
         'pitch_samples':len(pitch_steps),'pitch_inter_sample_bound_mm':rotation_interpolation,
         'yaw_globe_rotation_proof':'spherical bound is invariant over each full yaw × pitch range',
         'minimum_mask_core_lower_bound_mm':float(inner.min()-core),
         'mask_core_tolerances_mm':{'rotor play':.25,'printed mask':.35,'fixed core and bracket':.35,'wire/flex reserve':.50},
         'minimum_mask_core_with_tolerance_mm':float(inner.min()-core-1.45),
         'adjacent_mask_horizontal_lower_bound_mm':cross_collision_lower,
         'mask_swept_r_mm':float(outer.max()),
         'minimum_jar_diameter_with_3mm_radial_margin_mm':float(2*(outer.max()+3)),
         'jar_clearance_mm':float(JAR_ID/2-outer.max()),
         'jar_radial_clearance_with_2mm_stack_mm':float(JAR_ID/2-outer.max()-2),
         'cam_to_stanchion_nominal_radial_mm':91-CAM_OUTER,
         'guide_top_to_bridge_nominal_vertical_mm':bridge_bottom-guide_plane,
         'motor_plate_to_ring_gear_nominal_mm':axial_gear_bottom-axial_plate_top,
         'carrier_base_to_guide_running_vertical_mm':float(asset('radial_carriage').bounds[0,2])-95,
         'follower_shoulder_opening_operating_reserve_mm':round(min(FOLLOWER_R-(68.1-37/2),68.1+37/2-(FOLLOWER_R+TRAVEL))-2.5,2),
         'legal_forward_index_steps':[f'{k}->{(k+1)%4}' for k in range(4)]}

def gear_check():
    from shapely.geometry import Polygon
    from shapely.affinity import rotate, translate
    ring=Polygon(max(mesh_loops(asset('gear_84t'),52.0),key=lambda p:np.linalg.norm(p,axis=1).max()))
    pinion=Polygon(max(mesh_loops(asset('gear_18t'),52.0),key=lambda p:np.linalg.norm(p,axis=1).max()))
    values=[]
    gaps=[]
    for a in np.linspace(0,360/RING_TEETH,121):
        big=rotate(ring,a,origin=(0,0))
        small=translate(rotate(pinion,-a*RING_TEETH/PINION_TEETH,origin=(0,0)),yoff=-MOTOR_CENTER)
        values.append(float(big.intersection(small).area))
        gaps.append(float(big.distance(small)))
    return {'mesh_samples_per_tooth':len(values),'nominal_center_mm':MOTOR_CENTER,
         'intersection_area_max_mm2':max(values),'gap_range_mm':[min(gaps),max(gaps)]}

def interface_check():
    sphere_extent=EYE_X+GLOBE
    pivot=asset('pitch_pivot_stand')
    # The cradle's axis of rotation is X, so these actual mesh X extrema hold throughout pitch.
    cradle=asset('pitch_cradle')
    spoke=asset('rotor_spoke')
    hub=asset('rotor_bearing_hub')
    gear=asset('gear_84t')
    gear_loops=sorted(mesh_loops(gear,54),key=lambda loop:rmax(loop))
    gear_bore=np.linalg.norm(next(loop for loop in gear_loops if 29.8 < rmax(loop) < 31.0),axis=1).min()
    hub_radius=max(rmax(loop) for loop in mesh_loops(hub,54))
    spoke_radius=min(np.linalg.norm(loop,axis=1).min() for loop in mesh_loops(spoke,63))
    upper_hub_radius=max(rmax(loop) for loop in mesh_loops(hub,63))
    yaw_regions={'neutral':[0,0,0],'left':[-1,-1,0],'right':[1,1,0],
      'crossed':[.72,-.72,0],'wall_eyed':[-.72,.72,0],'side_eye':[.75,0,0],
      'up':[0,0,1],'down':[0,0,-1],'up_and_side':[.7,.0,.9]}
    aperture={}
    for name,(left,right,pitch) in yaw_regions.items():
        rays=[]
        for yaw in (left,right):
            az=radians(yaw*YAW)
            el=radians(pitch*PITCH)
            dx=-GLOBE*sin(az)
            dz=GLOBE*cos(az)*sin(el)
            rays.append([round(dx,3),round(dz,3)])
        aperture[name]={'normalized':[left,right,pitch], 'iris_center_offsets_xz_mm':rays}
    a=radians(YAW)
    b=radians(PITCH)
    max_offset=GLOBE*sqrt(sin(a)**2+(cos(a)*sin(b))**2)
    return {'pitch_cradle_to_bearing_stand_clearance_mm_at_axis':
             float(45.5-cradle.bounds[1,0]),
            'globe_to_cradle_side_wall_mm':39.5-sphere_extent,
            'globe_to_cradle_upper_plate_z_mm':176-(EYE_Z+GLOBE),
            'ring_gear_bore_to_hub_radial_mm':float(gear_bore-hub_radius),
            'spoke_notch_to_hub_radial_mm':float(spoke_radius-upper_hub_radius),
            'sensor_center_budget_deg':{'microstep_quantization':.0242,'mechanical_backlash':.25,
                                       'leading_edge_calibration':.2,'creep_and_debounce':.1},
            'globe_to_board_nominal_y_mm':91-.8-(EYE_Y+GLOBE),
            'optic_slot_raw_clearance_per_side_mm':.5,
            'three_pwm_channels_tested_on_device':False,
            'frontal_iris_aperture_margin_mm_before_tolerance':18.4-max_offset-6.9,
            'poses':aperture}

def design_load(cam):
    d=cam['max_dr_dtheta_m_per_rad']
    pressure=radians(cam['peak_pressure_angle_deg'])
    cases=[]
    for description,force,extra in [('aligned',2.0,.045),('upper normal',3.5,.08),('contaminated',7,.11)]:
        cam_torque=force*d
        rotor_torque=cam_torque+extra
        motor_torque=rotor_torque/((RING_TEETH/PINION_TEETH)*.75)
        cases.append({'case':description,'radial_resistance_n':force,'cam_normal_n':force/cos(pressure),
                     'rotor_torque_nm':rotor_torque,'motor_required_nm':motor_torque,
                     'motor_assumed_nm':.13,'margin_ratio':.13/motor_torque})
    steel_density=7.85e-3
    petg_density=1.27e-3
    pla_density=1.24e-3
    rotating=('rotor_bearing_hub','gear_84t','rotor_spoke','dual_rod_bridge',
              'radial_carriage','code_flag_0','code_flag_1','code_flag_2','code_flag_3',
              'mask_1','mask_2','mask_3','mask_4')
    solid_est=0
    z_moment=0
    for name,entry in METADATA.items():
        density=petg_density if entry['material']=='PETG' else pla_density
        grams=entry['quantity']*entry['volume_mm3']*density
        solid_est+=grams
        z_moment+=grams*asset(name).center_mass[2]
    for case in cases:
        r_mm=.005
        bearing_width=.0035
        young=1.7e9
        contact=case['cam_normal_n']
        b=sqrt(4*contact*r_mm/(pi*bearing_width*young))
        case['ideal_hertz_peak_mpa']=2*contact/(pi*b*bearing_width)/1e6
    acrylic_grams=1.18e-3*pi*((JAR_OD/2)**2-(JAR_ID/2)**2)*JAR_CLEAR_HEIGHT
    lid_grams=1.18e-3*pi*(JAR_OD/2)**2*LID_THICKNESS
    fixed_mass=[(acrylic_grams,109.5),(lid_grams,214.5),(8*pi*9*82*steel_density,99),
                (280,43),(128,32),(68,85),(27,187)]
    mass_scenarios=[]
    for frac in (.36,.62):
        grams=sum(m for m,z in fixed_mass)+solid_est*frac
        cg=(sum(m*z for m,z in fixed_mass)+z_moment*frac)/grams
        mass_scenarios.append({'mass_kg':grams/1000,'center_of_gravity_z_mm':cg,
            'tip_threshold_g_conservative':(95-8)/cg})
    return {'mass_cg_scenarios':mass_scenarios,'case_results':cases,'plastic_solid_upper_g':solid_est,
      'plastic_solid_mass_moment_gmm':z_moment,
      'plastic_infill_effective_fraction':[.36,.62],
      'printed_rotor_solid_upper_g':sum(METADATA[n]['quantity']*METADATA[n]['volume_mm3']*
            (petg_density if METADATA[n]['material']=='PETG' else pla_density) for n in rotating),
      'guide_rods_g':8*pi*3**2*82*steel_density,
      'average_rotor_speed_rpm':60/(4*SEAT_TIME_S),
      'average_motor_speed_rpm':60/(4*SEAT_TIME_S)*RING_TEETH/PINION_TEETH,
      'test_inferred_strobe_center_resolution_deg':1.8/8/(RING_TEETH/PINION_TEETH)}

def main():
    mesh=mesh_check()
    cam=cam_check()
    motion=collate_motion()
    report={'asset_count':len(mesh),'mesh_screen_failed':[name for name,entry in mesh.items() if
        not all(entry[k] for k in ('watertight','winding_consistent','connected','positive_volume',
                                  'provisional_usable_174mm_footprint')) or entry['degenerate_faces']],
        'cam':cam,'motion':motion,'interfaces':interface_check(),'gear_mesh':gear_check(),'loads':design_load(cam)}
    (V/'digital_results.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    main()
