"""Generate revision D01 STEP, STL and part metadata. Use the qualified CAD interpreter."""
from pathlib import Path
from math import atan2, cos, pi, sin, sqrt
import json
import sys
from build123d import (
    Align, Axis, Box, Cylinder, Compound, Face, Plane, Solid, Wire,
    Sphere, Text, Pos, Rot, Vector, export_stl, export_step, extrude, loft,
)
from parameters import *

ROOT = Path(__file__).resolve().parents[1]
PARTS = {}
A = Align.CENTER
MN = Align.MIN

def box(x, y, z, w, d, h):
    return Pos(x, y, z) * Box(w, d, h, align=(A,A,MN))

def cyl(x,y,z,r,h):
    return Pos(x,y,z)*Cylinder(r,h,align=(A,A,MN))

def along_y(x,y,z,r,h):
    return Pos(x,y,z)*Rot(-90,0,0)*Cylinder(r,h,align=(A,A,MN))

def along_x(x,y,z,r,h):
    return Pos(x,y,z)*Rot(0,90,0)*Cylinder(r,h,align=(A,A,MN))

def solid_polygon(points):
    return Face(Wire.make_polygon(points, close=True))

def prism(points,z,h):
    return extrude(solid_polygon([(x,y,z) for x,y in points]),amount=h,dir=(0,0,1))

def panel_poly(points,y,depth):
    return extrude(solid_polygon([(x,y,z) for x,z in points]),amount=depth,dir=(0,1,0))

def line_rib(a,b,y,width,depth):
    dx,dz=b[0]-a[0],b[1]-a[1]
    length=sqrt(dx*dx+dz*dz)
    ox,oz=-dz*width/(2*length),dx*width/(2*length)
    return panel_poly([(a[0]+ox,a[1]+oz),(b[0]+ox,b[1]+oz),
                       (b[0]-ox,b[1]-oz),(a[0]-ox,a[1]-oz)],y,depth)

def rounded_face(x,y,z,rx,rz,depth):
    return panel_poly([(x+rx*cos(i*pi/32),z+rz*sin(i*pi/32)) for i in range(64)],y,depth)

def holes(body, coords, r, z, h):
    for x,y in coords:
        body -= cyl(x,y,z,r,h)
    return body

def add(name,shape,quantity=1,material="PETG",color="#553d2d",orientation=None):
    print(name,flush=True)
    solids = shape.solids()
    assert len(solids)==1 and shape.is_valid and shape.volume>0, (name,len(solids),shape.volume)
    export_step(shape,str(ROOT/"design/step"/f"{name}.step"))
    oriented = orientation(shape) if orientation else shape
    b = oriented.bounding_box()
    plate = Pos(-(b.min.X+b.max.X)/2,-(b.min.Y+b.max.Y)/2,-b.min.Z)*oriented
    export_stl(plate,str(ROOT/"manufacturing/parts"/f"{name}.stl"),tolerance=.035,angular_tolerance=.13)
    export_stl(shape,str(ROOT/"design/step"/f"{name}.stl"),tolerance=.05,angular_tolerance=.15)
    PARTS[name]={"quantity":quantity,"material":material,"color":color,
                 "volume_mm3":shape.volume,"plate_dimensions_mm":list(plate.bounding_box().size),
                 "assembly_bounds_mm":[list(shape.bounding_box().min),list(shape.bounding_box().max)]}

def involute_gear(teeth, z, thick):
    m=GEAR_MODULE
    pitch=m*teeth/2
    root=pitch-1.25*m
    outer=pitch+m
    base=pitch*cos(pi/9)
    def involute(radius):
        t=sqrt(max(0,(radius/base)**2-1))
        return t-atan2(t,1)
    half=(pi*m/2-.16)/(2*pitch)
    points=[]
    for tooth in range(teeth):
        centre=2*pi*tooth/teeth
        low=max(base,root)
        radii=[low+(outer-low)*i/5 for i in range(6)]
        angles=[half+involute(pitch)-involute(r) for r in radii]
        section=[(root,-pi/teeth),(root,-angles[0])]
        section += list(zip(radii,[-a for a in angles]))
        section += list(zip(radii[::-1],angles[::-1]))
        section += [(root,angles[0])]
        for radius,a in section:
            point=(radius*cos(a+centre),radius*sin(a+centre))
            if not points or abs(point[0]-points[-1][0])+abs(point[1]-points[-1][1])>1e-7:
                points.append(point)
    return prism(points,z,thick)

def base_parts():
    main=box(0,0,0,158,158,6)
    main=holes(main,[(x,y) for x in (-62,62) for y in (-62,62)]+
               [(0,70),(70,0),(0,-70),(-70,0)]+
               [(25,0),(-25,0),(0,25),(0,-25)]+[(-39,-34),(-39,-21),(39,-34),(39,-21),
                (-12,72),(12,72),(-23,-MOTOR_CENTER+23),(23,-MOTOR_CENTER+23)],1.7,-1,9)
    main-=box(0,-MOTOR_CENTER,3.2,43,43,4)
    add("base_deck",main)
    foot=box(0,118+JAR_OD_SHIFT/2,0,40,78+JAR_OD_SHIFT,6)
    foot+=box(0,153+JAR_OD_SHIFT,5,30,8,9)
    foot=holes(foot,[(0,85),(0,141+JAR_OD_SHIFT),(0,116),(-16,85),(16,85)],1.8,-1,18)
    add("vessel_foot",foot,3)
    back=foot-box(0,82.5,3.2,43,9,4)
    back=holes(back,[(-16,90),(16,90)],1.65,-1,9)
    add("rear_vessel_foot",back)
    skirt=cyl(0,0,0,JAR_OD/2-1.0,5) & box(84,84,-1,126,126,8)
    skirt-=box(0,0,-1,158.35,158.35,8)
    for x,y in ((100,85),(85,100),(110,72),(72,110)):
        skirt-=box(x,y,-1,10,2.8,8)
    skirt+=box(34,85,4,26,11,4)
    skirt+=box(85,34,4,11,26,4)
    skirt+=box(31.5,85,6,31,11,2)
    skirt+=box(85,31.5,6,11,31,2)
    skirt=holes(skirt,[(16,85),(85,16)],1.6,3,5)
    add("vented_floor_sector",skirt,4)
    top=box(0,148,216,30,15,5)
    top+=box(0,152,203,26,5,14)
    top-=box(0,148,202,31,5.6,11)
    top=Pos(0,JAR_OD_SHIFT,LID_RIM_Z-213+LID_THICKNESS-3)*top
    add("rim_clip",top,4,orientation=lambda p:p.rotate(Axis.X,180))
    collar=cyl(0,0,6,29,10)-cyl(0,0,9,20.25,8)-cyl(0,0,5,15,14)
    collar=holes(collar,[(25,0),(-25,0),(0,25),(0,-25)],1.7,5,14)
    for angle in (0,90):
        collar-=along_x(17,0,13,1.35,14).rotate(Axis.Z,angle)
    add("mast_socket",collar)
    motor=box(0,-MOTOR_CENTER,43,54,53,5)-cyl(0,-MOTOR_CENTER,42,11.45,8)
    motor=holes(motor,[(x,-MOTOR_CENTER+y) for x in (-15.5,15.5)
                     for y in (-15.5,15.5)]+[(x,-MOTOR_CENTER+23) for x in (-23,23)],1.7,42,8)
    add("stepper_plate",motor)
    tower=box(0,31,6,9,9,37)-cyl(0,31,5,1.7,40)
    add("motor_spacer",tower,2)
    guard=box(0,-87,6,59,3,36)+box(0,-87,6,59,12,4)
    guard=holes(guard,[(x,-90) for x in (-16,16)],1.7,5,8)
    add("drive_service_guard",guard)
    badge=box(0,143,15,118,3,16)+box(0,143,13,34,12,3)
    badge=holes(badge,[(0,141)],1.7,12,5)
    for wording,size,z in [('AIDA',6.1,26),('Assisted Intelligence Deterioration Apparatus',3.55,19.5)]:
        lettering=Pos(0,145.4,z)*extrude(Text(wording,size,font="DejaVu Sans",font_style=__import__("build123d").FontStyle.BOLD),amount=1.5).rotate(Axis.X,90)
        badge-=lettering
    add("nameplate_blank",Pos(0,JAR_OD_SHIFT,0)*badge,material="PLA",color="#b79452",
        orientation=lambda p:p.rotate(Axis.X,90))

def transmission():
    driven=involute_gear(RING_TEETH,49,8)-cyl(0,0,48,30.25,11)
    driven=holes(driven,[(x,y) for x,y in [(34.5,0),(0,34.5),(-34.5,0),(0,-34.5)]],1.7,48,11)
    add("gear_84t",driven)
    # Phase so pitch-line teeth interleave at the south-side motor.
    pinion=involute_gear(PINION_TEETH,49,8)+cyl(0,0,56,8,7)
    pinion-=cyl(0,0,48,2.55,17)
    pinion-=along_x(0,0,60,1.30,10)
    add("gear_18t",pinion)
    hub=cyl(0,0,42,30,23)+cyl(0,0,57,38,4)
    hub-=cyl(0,0,41,22,25)
    hub-=cyl(0,0,41,26.10,8.25)
    hub-=cyl(0,0,57.75,26.10,8)
    hub=holes(hub,[(34.5,0),(0,34.5),(-34.5,0),(0,-34.5)],1.7,55,8)
    hub=holes(hub,[(x*cos(k*pi/2)-33*sin(k*pi/2),x*sin(k*pi/2)+33*cos(k*pi/2))
                   for k in range(4) for x in (-7,7)],1.25,57,10)
    add("rotor_bearing_hub",hub)
    arm=box(0,65,61,31,80,6)+box(0,99,66,25,16,25)
    arm+=box(0,112,61,35,26,5)
    arm-=cyl(0,0,59,30.25,11)
    arm=holes(arm,[(0,34.5),(-7,33),(7,33),(0,97),(-8,97),(8,97),
                    (-10,112),(10,112)],1.65,60,37)
    add("rotor_spoke",arm,4)
    guide=box(0,85,91,47,80,4)+box(0,48,94,47,7,12)+box(0,122,94,47,7,12)
    for x in (-ROD_X,ROD_X):
        guide-=along_y(x,43,RAIL_Z,3.10,85)
    guide-=box(0,68.1,89,10.0,37,8)
    guide=holes(guide,[(0,97),(-8,97),(8,97)],1.7,89,10)
    for x in (-ROD_X,ROD_X):
        for y in (48,122):
            guide-=cyl(x,y,99,1.30,9)
    add("dual_rod_bridge",guide,4)
    slider=box(0,74,95.5,44,39,11.5)+box(0,95,106,32,38,4)
    for x in (-ROD_X,ROD_X):
        slider-=along_y(x,52,RAIL_Z,3.24,46)
    slider-=cyl(0,FOLLOWER_R,94,1.7,16)
    slider=holes(slider,[(-10,100+MASK_OFFSET_Y),(10,100+MASK_OFFSET_Y)],1.65,103,9)
    add("radial_carriage",slider,4)
    web_outer=cyl(0,0,CAM_Z,CAM_OUTER,CAM_HEIGHT)
    web_inner=cyl(0,0,CAM_Z-1,20.25,CAM_HEIGHT+2)
    # Branch-free positive capture: two wall sides milled by polygonal swept slot.
    angles=[i/2 for i in range(720)]
    path=[polar(FOLLOWER_R+lift(a),a) for a in angles]
    def offset(i, r):
        x,y=path[i]
        ax,ay=path[(i-1)%len(path)]
        bx,by=path[(i+1)%len(path)]
        tx,ty=bx-ax,by-ay
        speed=sqrt(tx*tx+ty*ty)
        return x+r*ty/speed,y-r*tx/speed
    outer=prism([offset(i,GROOVE_WIDTH/2) for i in range(len(path))],CAM_Z+3,CAM_HEIGHT)
    inner=prism([offset(i,-GROOVE_WIDTH/2) for i in range(len(path))],CAM_Z+2,CAM_HEIGHT+2)
    cam=web_outer-web_inner-(outer-inner)
    # Reinforce the floor across the slot and fasten the stationary disk to a mast collar.
    cam=holes(cam,[(0,31),(31,0),(0,-31),(-31,0)],1.7,71,14)
    add("closed_track_cam",cam)
    clamp=cyl(0,0,68,36,4)-cyl(0,0,64,20.25,9)
    clamp=holes(clamp,[(0,31),(31,0),(0,-31),(-31,0)],1.35,64,10)
    for a in (0,180):
        clamp-=along_x(19,0,70,1.25,19).rotate(Axis.Z,a)
    add("cam_mast_clamp",clamp)
    for k,code in enumerate(GRAY):
        flag=box(0,114,57,26,27,4)
        for r,b in ((109,code&1),(116,code&2),(123,True)):
            if b:
                flag+=box(0,r,53,3.7,2,5)
        flag=holes(flag,[(-10,112),(10,112)],1.7,52,11)
        add(f"code_flag_{k}",flag,material="PLA",color="#312924")
    sensor=box(0,116,6,26,30,4)+box(0,130,9,22,5,37)+box(0,116,45,26,31,4)
    sensor=holes(sensor,[(0,116),(-9,110),(9,110),(-9,124),(9,124)],1.65,5,47)
    add("index_sensor_stand",sensor)

def masks():
    outer=[(-14,110),(-28,116),(-38,132),(-45,152),(-45,172),(-40,183),(-32,191),
           (-20,197),(0,199),(20,197),(32,191),(40,183),(45,172),(45,152),(38,132),
           (28,116),(14,110)]
    for i,color in enumerate(("#eee0bd","#d7ba90","#b6bca7","#a88965")):
        profile=panel_poly(outer,MASK_BACK,4)
        profile+=box(0,100.5,110,31,7,5)
        profile+=rounded_face(0,100.5,166,36,28,2)
        profile+=rounded_face(0,102,146,7,13,6)
        profile+=rounded_face(0,100,117,19,6,2.5)
        for sign in (-1,1):
            profile+=rounded_face(sign*32,100,138,8,5,3)
            brow_z=(179,177,174,172)[i]
            if i!=1 or sign>0:
                profile+=line_rib((sign*12,brow_z+(2 if i==1 else 0)),
                                   (sign*33,brow_z+(2 if i in (0,2) else -2)),100.5,3.2,4)
        for k in range(7):
            x=(k-3)*7
            z=185-abs(k-3)*1.0+(0 if i<2 else ((k*7)%5-2))
            profile+=line_rib((x,z),(x+(5 if i==2 else 3),z+5),100.5,2.2,3.5)
        if i==1:
            for sign in (-1,1):
                z=157+sign*.85
                profile+=along_y(sign*23,100,z,20,3)
            profile+=line_rib((-8,161),(9,163),100.5,2.5,4)
        if i==2:
            for a,b in [((-32,182),(-36,175)),((-36,175),(-34,170)),
                        ((31,136),(27,133)),((27,133),(29,128))]:
                profile-=line_rib(a,b,100,1.25,8)
        if i==3:
            profile-=panel_poly([(34,181),(42,170),(42,141),(34,138),(35,153)],100,11)
            for k in range(4):
                profile+=rounded_face(35,97.5,138+k*3.1,4,1.25,5.5)
            profile+=rounded_face(-34,99,141,5,5,5)
            profile-=line_rib((-36,143),(-31,140),102,1.3,6)
        for x in (-EYE_X,EYE_X):
            profile-=along_y(x,94,EYE_Z,18.4,23)
        profile-=box(0,104,115,28,25,25)
        # Marks placed on lower left where the shell stays wide enough.
        for n in range(i+1):
            profile+=box(-9+n*2.5,101.3,111,1.15,1.6,3)
        profile=holes(profile,[(-10,100),(10,100)],1.7,107,8)
        add(f"mask_{i+1}",Pos(0,MASK_OFFSET_Y,0)*profile,material="PLA",color=color,
            orientation=lambda p:p.rotate(Axis.X,90))

def expression():
    bridge=box(0,34,111,65,87,5)-cyl(0,0,110,16,7)
    bridge+=box(0,66,111,118,26,5)
    bridge=holes(bridge,[(-23,6),(23,6),(-20,68),(20,68)]+[(x,y) for x in (-52,52) for y in (58,74)]+[(-54,57)],1.7,110,8)
    bridge+=cyl(0,0,106,23,7)-cyl(0,0,105,20.25,9)
    add("fixed_core_bridge",bridge)
    bracket=box(52,66,116,13,24,43)+box(52,66,115,18,28,4)
    bracket-=along_x(42,EYE_Y,EYE_Z,1.65,20)
    angles=[k*pi/180 for k in range(-32,33,2)]
    points=[(44,EYE_Y+r*sin(a),EYE_Z-r*cos(a))
            for r,direction in [(10.3,angles),(7.7,angles[::-1])] for a in direction]
    bracket-=extrude(solid_polygon(points),amount=16,dir=(1,0,0))
    bracket=holes(bracket,[(52,58),(52,74)],1.65,114,9)
    add("pitch_pivot_stand",bracket,2)
    pitch_mount=box(-44,51,116,15,20,5)+box(-49,48,120,5,26,46)
    pitch_mount-=box(-49,46,147,8,23.6,13.0)
    for y in (30.5,61.5):
        pitch_mount-=along_x(-54,y,153.5,1.3,10)
    pitch_mount=holes(pitch_mount,[(-44,57)],1.7,115,8)
    pitch_mount=Pos(-10,0,0)*pitch_mount
    add("pitch_servo_tab",pitch_mount,orientation=lambda p:p.rotate(Axis.Y,90))
    pitch_arm=along_x(-53,EYE_Y,EYE_Z-11,4.6,4)+along_x(-53,EYE_Y,EYE_Z,5.8,4)
    pitch_arm+=box(-51,EYE_Y,EYE_Z-11,4,6,12)
    pitch_arm-=along_x(-54,EYE_Y,EYE_Z,1.55,6)
    pitch_arm-=along_x(-54,EYE_Y,EYE_Z-11,1.12,6)
    pitch_arm-=cyl(-51,EYE_Y,EYE_Z-4,1.0,9)
    pitch_arm=Pos(-10,0,0)*pitch_arm
    add("pitch_crank",pitch_arm,orientation=lambda p:p.rotate(Axis.Y,90))
    cradle=box(0,63,176,89,14,4)+box(0,63,134,89,14,4)
    for x in (-42,42):
        cradle+=box(x,65,136,5,16,42)
        cradle-=along_x(x-4,EYE_Y,EYE_Z,1.60,8)
        cradle-=along_x(x-4,EYE_Y,EYE_Z-9,1.0,8)
    for x in (-EYE_X,EYE_X):
        cradle+=box(x,69,135,13,16,3)
        cradle-=cyl(x,EYE_Y,133,1.65,7)
        cradle-=cyl(x,EYE_Y,175,3.5,7)
        cradle=holes(cradle,[(x-8.5,64),(x+8.5,64)],1.25,175,7)
        for side in (-1,1):
            cradle+=box(x+side*8.8,61.0,174,2.1,4.5,2.4)
    add("pitch_cradle",cradle)
    globe=Sphere(GLOBE)-Sphere(13.6)
    hemisphere=globe & box(0,0,0,40,40,18)
    hemisphere+=cyl(0,0,13,5.4,2.9)
    hemisphere-=cyl(0,0,12.5,1.57,5)
    add("globe_half",hemisphere,4,material="PLA",color="#f4e8cb")
    coupler=cyl(0,0,0,7,3)+cyl(0,0,-3,1.48,4)+box(0,-8,1,2.1,5,2)
    coupler=holes(coupler,[(-4.5,0),(4.5,0)],1.02,-1,6)
    add("globe_horn_adapter",coupler,2)
    mouth=box(0,94.5,110,58,5,40)-box(0,94.5,117,28,9,23)
    mouth-=box(0,94.5,139,46,8,13)
    for x in (-26.5,26.5):
        mouth+=box(x,84,110,5,22,8)
        mouth+=box(x,91,114,4,8,35)
    mouth+=box(0,75,115,65,14,3)
    mouth=holes(mouth,[(-20,68),(20,68)],1.65,114,6)
    for x in (-27,27):
        mouth-=along_y(x,86,141,1.3,13)
        mouth-=along_y(x,86,141-19,1.3,13)
    add("mouth_board_saddle",mouth)
    tray=box(0,25,116,71,55,3)
    for x in (-25,-12,0,12,25):
        tray-=box(x,25,115,3.4,37,5)
    tray=holes(tray,[(-23,6),(23,6)],1.65,115,6)
    add("breakout_tray",tray)
    vent=box(54,-34,6,38,45,7)
    vent-=box(54,-33,7,33,40,8)
    for y in (-42,-34,-26):
        vent-=along_x(32,y,10,1.3,43)
    vent=holes(vent,[(39,-34),(39,-21)],1.65,5,9)
    add("driver_wire_tray",vent)
    add("foot_joint_strap",holes(box(0,77,6,18,34,3),[(0,70),(0,85)],1.7,5,6),4)


if __name__=="__main__":
    groups=(base_parts,transmission,masks,expression)
    prior=ROOT/"design/parts.json"
    if sys.argv[1:] and prior.exists():
        PARTS.update(json.loads(prior.read_text()))
    for group in groups:
        if not sys.argv[1:] or group.__name__ in sys.argv[1:]:
            group()
    (ROOT/"design/parts.json").write_text(json.dumps(PARTS,indent=2)+"\n")
