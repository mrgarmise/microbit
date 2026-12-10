"""Build a metre-scale Blender and animated GLB from the assembly STL datums."""
from pathlib import Path
from math import cos, sin, pi, radians
from mathutils import Vector
from itertools import count
import bpy, json, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'design'))
from parameters import *
for old in list(bpy.data.objects):
    bpy.data.objects.remove(old,do_unlink=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
materials={}
meshes={}
parts=json.loads((ROOT/'design/parts.json').read_text())

def rgb(hexcolor):
    raw=[int(hexcolor[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in raw)

def mat(color,alpha=1,metal=0,emission=0):
    key=(color,alpha,metal,emission)
    if key not in materials:
        m=bpy.data.materials.new('M_'+color[1:])
        m.diffuse_color=(*rgb(color),alpha)
        m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=(*rgb(color),1)
        p.inputs['Roughness'].default_value=.38
        p.inputs['Alpha'].default_value=alpha
        p.inputs['Metallic'].default_value=metal
        p.inputs['Emission Color'].default_value=(*rgb(color),1)
        p.inputs['Emission Strength'].default_value=emission
        if alpha<1:
            m.surface_render_method='BLENDED'
        materials[key]=m
    return materials[key]

def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None)
    scene.collection.objects.link(o)
    o.parent=parent
    o.location=Vector(loc)/1000
    return o

def stl(name,parent=None,loc=(0,0,0),rot=(0,0,0)):
    if name not in meshes:
        bpy.ops.wm.stl_import(filepath=str(ROOT/'design/step'/f'{name}.stl'),global_scale=.001)
        o=bpy.context.object
        meshes[name]=o.data
        o.data.materials.append(mat(parts[name]['color']))
    else:
        o=bpy.data.objects.new(name,meshes[name])
        scene.collection.objects.link(o)
    o.name=name
    o.parent=parent
    o.location=Vector(loc)/1000
    o.rotation_euler=tuple(map(radians,rot))
    return o

def cube(name,loc,dimensions,color,parent=None,emission=0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object
    o.name=name
    for vert in o.data.vertices:
        for i,dim in enumerate(dimensions):
            vert.co[i]*=dim/1000
    o.parent=parent
    o.location=Vector(loc)/1000
    o.data.materials.append(mat(color,emission=emission))
    return o

def tube(name,loc,outer,inner,h,color,parent=None,alpha=1,rot=(0,0,0)):
    count=96
    rings=[(outer,0),(outer,h),(inner,h),(inner,0)]
    xyz=[(r*cos(2*pi*i/count)/1000,r*sin(2*pi*i/count)/1000,z/1000)
         for r,z in rings for i in range(count)]
    faces=[]
    for j in range(4):
        for i in range(count):
            faces.append((j*count+i,j*count+(i+1)%count,((j+1)%4)*count+(i+1)%count,((j+1)%4)*count+i))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(xyz,[],faces)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth=poly.index//count in (0,2)
    o=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(o)
    o.name=name
    o.parent=parent
    o.location=Vector(loc)/1000
    o.rotation_euler=tuple(map(radians,rot))
    mesh.materials.append(mat(color,alpha,.18 if alpha==1 else 0))
    return o

fixed=empty('Stationary_datum')
for name in ('base_deck','mast_socket','stepper_plate','drive_service_guard','nameplate_blank',
             'closed_track_cam','cam_mast_clamp','index_sensor_stand','fixed_core_bridge',
             'pitch_servo_tab','mouth_board_saddle','breakout_tray','driver_wire_tray'):
    stl(name,fixed)
for dest in (-23,23):
    stl('motor_spacer',fixed,(dest,-MOTOR_CENTER+23-31,0))
for k in range(4):
    for name in ('rear_vessel_foot' if k==2 else 'vessel_foot','rim_clip','foot_joint_strap','vented_floor_sector'):
        stl(name,fixed,rot=(0,0,k*90))
stl('pitch_pivot_stand',fixed)
stl('pitch_pivot_stand',fixed,(-104,0,0))
tube('Mast_40x34', (0,0,9),20,17,102,'#798481',fixed)
for z in (42,58):
    tube('6808_reference',(0,0,z),26,20,7,'#929c9a',fixed)
tube('Shaft_collar_lower',(0,0,37),25,20,5,'#333834',fixed)
tube('Shaft_collar_upper',(0,0,65),24,20,3,'#333834',fixed)
jar=tube('Clear_cover_reference',(0,0,6),JAR_OD/2,JAR_ID/2,207,'#93c3bb',fixed,.095)
lid=tube('Clear_lid_reference',(0,0,213),JAR_OD/2,.01,3,'#93c3bb',fixed,.12)
cube('Step_motor_envelope',(0,-MOTOR_CENTER,24.5),(42,42,37),'#222d2b',fixed)
pinion=empty('Motor_pinion',fixed,(0,-MOTOR_CENTER,0))
stl('gear_18t',pinion)
cube('microbit_body_envelope',(0,91,129),(51.6,1.6,42),'#293939',fixed)
cube('breakout_envelope',(0,25,123),(56,48,6),'#2c4940',fixed)
cube('Driver_envelope',(54,-34,12),(23,18,6),'#2c4940',fixed)
pixels=[]
for row in range(5):
    for col in range(5):
        bright=(row,col) in {(1,0),(2,1),(2,2),(2,3),(1,4)}
        pixels.append(cube('Matrix_LED',(4.0*(col-2),MATRIX_Y,MATRIX_Z+4.0*(2-row)),
                           (2.2,1.4,2.2),'#f62e1b' if bright else '#4a1511',fixed,2 if bright else 0))
for r in (109,116,123):
    cube('Photo_interrupter_reference',(0,r,53.3),(4.2,6.4,5.4),'#202728',fixed)
pitch=empty('Shared_pitch_axis',fixed,(0,EYE_Y,EYE_Z))
stl('pitch_cradle',pitch,(0,-EYE_Y,-EYE_Z))
stl('pitch_crank',pitch,(0,-EYE_Y,-EYE_Z))
cube('Pitch_servo_envelope',(-45,46,153.5),(23,23,12.2),'#244747',fixed)
rod=tube('Pitch_rod_reference',(-61,42,146),.97,.01,27,'#aa9c70',fixed,rot=(-90,0,0))
eyes=[]
for i,x in enumerate((EYE_X,-EYE_X)):
    yaw=empty('Audience_left_yaw' if i==0 else 'Audience_right_yaw',pitch,(x,0,0))
    eyes.append(yaw)
    stl('globe_half',yaw)
    stl('globe_half',yaw,rot=(180,0,0))
    stl('globe_horn_adapter',yaw,(0,0,17))
    cube('Yaw_servo_envelope',(x,-6,34.5),(12.2,23,24),'#244747',pitch)
    # Painted iris reference; lies fractionally proud to avoid z-fighting.
    for name,r,y,h,col in (('Iris',6.9,14.49,.8,'#546f5d'),('Pupil',3.4,15.89,.42,'#162421')):
        o=tube(name,(0,y,0),r,.012,h,col,yaw,rot=(-90,0,0))
    cube('Eye_glint',(-1.35,16.25,1.7),(1.05,.5,1.05),'#fff9e7',yaw,.15)
rotor=empty('Carousel_angular_drive')
for name in ('gear_84t','rotor_bearing_hub'):
    stl(name,rotor)
slides=[]
for k in range(4):
    hub=empty(f'Stage_{k}_fixed_carrier',rotor)
    hub.rotation_euler.z=radians(-90*k)
    for name in ('rotor_spoke','dual_rod_bridge',f'code_flag_{k}'):
        stl(name,hub)
    for x in (-ROD_X,ROD_X):
        tube('Guide_rod',(x,44,RAIL_Z),3,.01,82,'#aeb9ad',hub,rot=(-90,0,0))
    slide=empty(f'Stage_{k}_radial_slide',hub)
    slides.append(slide)
    stl('radial_carriage',slide)
    stl(f'mask_{k+1}',slide)
    tube('Captured_MR103',(0,FOLLOWER_R,75.55),5,1.5,4,'#ae9b65',slide)
    tube('Follower_shoulder',(0,FOLLOWER_R,75.55),1.50,.01,20.4,'#b7b4a3',slide)

print("CAD placement complete",flush=True)
scene.frame_start=1
scene.render.fps=15
frames_per_stage=60
poses=((0,0,0),(.25,-.25,.10),(-.55,-.40,-.40),(.30,0,-.32),(0,0,0))
for step in range(4):
    for i in range(frames_per_stage+1):
        f=step*frames_per_stage+i+1
        frac=min(1,max(0,(i-6)/54))
        angle=(step+frac)*90
        rotor.rotation_euler.z=radians(angle)
        rotor.keyframe_insert(data_path='rotation_euler',frame=f)
        pinion.rotation_euler.z=-radians(angle)*RING_TEETH/PINION_TEETH
        pinion.keyframe_insert(data_path='rotation_euler',frame=f)
        for k,slide in enumerate(slides):
            slide.location.y=lift(angle-90*k)/1000
            slide.keyframe_insert(data_path='location',frame=f)
        gain=max(0,1-i/6)
        for j,eye in enumerate(eyes):
            eye.rotation_euler.z=radians(poses[step][j]*YAW*gain)
            eye.keyframe_insert(data_path='rotation_euler',frame=f)
        pitch.rotation_euler.x=radians(poses[step][2]*PITCH*gain)
        pitch.keyframe_insert(data_path='rotation_euler',frame=f)
scene.frame_end=1+4*frames_per_stage
for o in (rotor,pinion,*slides,*eyes,pitch):
    action=o.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            channelbag=strip.channelbag(o.animation_data.action_slot)
            for fc in channelbag.fcurves:
                for key in fc.keyframe_points:
                    key.interpolation='LINEAR'

print("Animation keyed",flush=True)
bad=[]
for name,mesh in meshes.items():
    invalid=mesh.validate(verbose=False)
    if invalid:
        bad.append(name)
assert not bad,bad
for o in list(scene.objects):
    assert o.scale==(1.0,1.0,1.0),o.name
scene.frame_set(1)
print("Exporting scene",flush=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'previews/AIDA_D01.glb'),export_format='GLB',
                         export_animations=True,export_animation_mode='SCENE',
                         export_cameras=False,export_lights=False)

bpy.ops.object.camera_add()
camera=bpy.context.object
scene.camera=camera
camera.data.type='ORTHO'
def aim(where,target,scale):
    camera.location=Vector(where)
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=scale

aim((.27,.56,.34),(0,0,.105),.385)
scene.render.engine='BLENDER_WORKBENCH'
shade=scene.display.shading
shade.light='STUDIO'
shade.studiolight_rotate_z=.4
shade.color_type='MATERIAL'
shade.show_shadows=True
shade.show_cavity=True
shade.cavity_type='BOTH'
shade.show_specular_highlight=True
shade.background_type='WORLD'
scene.world=bpy.data.worlds.new('Charcoal')
scene.world.color=(.055,.068,.060)
scene.view_settings.view_transform='Standard'
scene.render.resolution_x=800
scene.render.resolution_y=720
scene.render.resolution_percentage=100
jar.hide_render=True
lid.hide_render=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'previews/AIDA_D01.blend'))

if '--render' in sys.argv:
    aim((0,.50,.175),(0,.10,.154),.143)
    scene.render.resolution_x=680
    scene.render.resolution_y=680
    for k in range(4):
        scene.frame_set(1+k*frames_per_stage)
        scene.render.filepath=str(ROOT/'previews'/f'stage_{k+1}.png')
        bpy.ops.render.render(write_still=True)
    scene.frame_set(1)
    aim((.27,.56,.34),(0,0,.105),.375)
    scene.render.filepath=str(ROOT/'previews'/'assembly.png')
    bpy.ops.render.render(write_still=True)
    scene.render.resolution_x=560
    scene.render.resolution_y=496
    aim((.26,.47,.30),(0,.01,.108),.34)
    scene.render.filepath=str(ROOT/'previews'/'frames'/'frame_')
    bpy.ops.render.render(animation=True)
