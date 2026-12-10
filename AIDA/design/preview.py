"""Portable assembly GLB and CPU imagery from the delivered CAD tessellations."""
import argparse
import json
import math
from math import sin
from pathlib import Path
import struct
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh
from trimesh.transformations import rotation_matrix as rot
from parameters import *
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'previews'
PARTS=json.loads((ROOT/'design/parts.json').read_text())
Z=(0,0,1)
X=(1,0,0)
COLORS={}
SHAPES={}
MODELS=[]

def T(x=0,y=0,z=0):
    m=np.eye(4)
    m[:3,3]=[x,y,z]
    return m

def R(degrees,axis=Z):
    return rot(math.radians(degrees),axis)

def quality_mesh(m):
    m.remove_unreferenced_vertices()
    assert m.is_winding_consistent or m.is_watertight, 'invalid preview primitive'
    return m

def color(text,alpha=255):
    return np.array([int(text[i:i+2],16) for i in (1,3,5)]+[alpha],dtype=np.uint8)

def model(name,matrix=None,group='fixed',tag=None):
    if name not in SHAPES:
        SHAPES[name]=trimesh.load_mesh(ROOT/'design/step'/f'{name}.stl')
        COLORS[name]=color(PARTS[name]['color'])
    MODELS.append((name,tag or f'{name}_{len(MODELS):02d}',group,np.eye(4) if matrix is None else matrix))

def hardware(name,shape,c,matrix=None,group='fixed',alpha=255):
    SHAPES[name]=quality_mesh(shape)
    COLORS[name]=color(c,alpha)
    model(name,matrix,group,name)

def block(name,extents,where,c,group='fixed'):
    hardware(name,trimesh.creation.box(extents),c,T(*where),group)

def pipe(name,r0,r1,h,where,c,group='fixed',direction=0,alpha=255):
    shape=trimesh.creation.annulus(r_min=r0,r_max=r1,height=h,sections=72)
    if direction:
        shape.apply_transform(R(direction,X))
    hardware(name,shape,c,T(*where),group,alpha)

def setup():
    for n in ('base_deck','mast_socket','stepper_plate','drive_service_guard','nameplate_blank',
              'closed_track_cam','cam_mast_clamp','fixed_core_bridge','pitch_servo_tab',
              'mouth_board_saddle','breakout_tray','driver_wire_tray','index_sensor_stand'):
        model(n)
    for k in range(4):
        for n in ('rear_vessel_foot' if k==2 else 'vessel_foot','rim_clip','foot_joint_strap','vented_floor_sector'):
            model(n,R(k*90))
        for n in ('rotor_spoke','dual_rod_bridge',f'code_flag_{k}'):
            model(n,group=f'arm_{k}')
        for j,x in enumerate((-ROD_X,ROD_X)):
            pipe(f'Guide_rod_{k}_{j}',.02,3,82,(x,85,RAIL_Z),'#aeb9ad',f'arm_{k}',-90)
        for n in ('radial_carriage',f'mask_{k+1}'):
            model(n,group=f'slide_{k}')
        pipe(f'Cam_roller_{k}',1.5,5,4,(0,FOLLOWER_R,77.55),'#bfa46d',f'slide_{k}')
        pipe(f'Follower_shaft_{k}',.02,1.5,20,(0,FOLLOWER_R,85.55),'#adaca0',f'slide_{k}')
    for x in (-23,23):
        model('motor_spacer',T(x,-MOTOR_CENTER+23-31,0))
    model('pitch_pivot_stand')
    model('pitch_pivot_stand',T(-104,0,0))
    model('gear_84t',group='rotor')
    model('rotor_bearing_hub',group='rotor')
    model('gear_18t',group='pinion')
    model('pitch_cradle',T(0,-EYE_Y,-EYE_Z),'pitch')
    model('pitch_crank',T(0,-EYE_Y,-EYE_Z),'pitch')
    for k,x in enumerate((EYE_X,-EYE_X)):
        g=f'eye_{k}'
        model('globe_half',group=g)
        model('globe_half',R(180,X),g)
        model('globe_horn_adapter',T(0,0,17),g)
        block(f'Yaw_servo_{k}_envelope',(12.2,23,24),(x,-6,34.5),'#255551','pitch')
        for label,r,c in [('Iris',6.9,'#465d4c'),('Pupil',3.4,'#151b16')]:
            nr,na=5,48
            coords=[[0,16.55+(0.08 if label=="Pupil" else 0),0]]
            faces=[]
            for j in range(1,nr+1):
                for i in range(na):
                    d=r*j/nr
                    a=2*pi*i/na
                    coords.append([d*cos(a),math.sqrt(16.55**2-d*d)+(0.08 if label=='Pupil' else 0),d*sin(a)])
            for i in range(na):
                faces.append((0,1+(i+1)%na,1+i))
                for j in range(nr-1):
                    a=1+j*na+i
                    b=1+j*na+(i+1)%na
                    faces.extend([(a,b,b+na),(a,b+na,a+na)])
            hardware(f'{label}_{k}',trimesh.Trimesh(coords,faces,process=False),c,group=g)
        block(f'Eye_glint_{k}',(1,.35,1),(-1.4,16.63,1.6),'#fff5de',g)
    block('NEMA_17_envelope',(42,42,39),(0,-MOTOR_CENTER,23.5),'#293e37')
    block('Shared_pitch_servo_envelope',(23,23,12.2),(-45,46,153.5),'#255551')
    block('Pitch_link_reference',(2.1,25,2.1),(-61,55,146),'#b59e6e')
    block('Microbit_PCB_outline',(51.6,1.6,42),(0,91,129),'#203e3a')
    block('Breakout_reserve',(56,48,6),(0,25,123),'#30514a')
    block('Stepper_driver_reserve',(23,18,6),(54,-34,12),'#2b4c42')
    for r in (109,116,123):
        block(f'Optical_{r}_envelope',(4.2,6.4,5.4),(0,r,53.3),'#222c28')
    for row in range(5):
        for col in range(5):
            light=(row,col) in {(1,0),(2,1),(2,2),(2,3),(1,4)}
            block(f'Native_matrix_{row}_{col}',(2.1,1.4,2.1),
                  (4*(col-2),MATRIX_Y,MATRIX_Z+4*(2-row)),'#ff4e2e' if light else '#6a2420','mouth')
    pipe('Mast_aluminum_reference',17,20,102,(0,0,60),'#7f928b')
    for z in (45.5,61.5):
        pipe(f'6808_bearing_{z}',20,26,7,(0,0,z),'#959e94')
    for z,h in ((39.5,5),(66.5,3)):
        pipe(f'Axial_stop_{z}',20,25,h,(0,0,z),'#766b5b')
    pipe('Clear_tube_reference',JAR_ID/2,JAR_OD/2,JAR_CLEAR_HEIGHT,(0,0,COVER_BASE_Z+JAR_CLEAR_HEIGHT/2),'#86b6ad','cover',alpha=28)
    pipe('Clear_lid_reference',.02,JAR_OD/2,LID_THICKNESS,(0,0,LID_RIM_Z+LID_THICKNESS/2),'#86b6ad','cover',alpha=36)

def rotor_children():
    return ['rotor','pinion',*(f'arm_{k}' for k in range(4)),*(f'slide_{k}' for k in range(4))]

def expressive_pose(stage):
    return [(0,0,0),(.46,-.43,.35),(-.54,-.45,-.55),(.48,.05,-.66)][stage]

def group_matrix(g,angle,pose=(0,0,0),world=True):
    if g=='rotor':
        return R(angle)
    if g=='pinion':
        return T(0,-MOTOR_CENTER)@R(-angle*RING_TEETH/PINION_TEETH)
    if g.startswith('arm_'):
        return R(-90*int(g[-1])+(angle if world else 0))
    if g.startswith('slide_'):
        k=int(g[-1])
        radial=T(0,lift(angle-90*k))
        return (R(angle-90*k)@radial) if world else radial
    if g=='pitch':
        return T(0,EYE_Y,EYE_Z)@R(pose[2]*PITCH,X)
    if g.startswith('eye_'):
        k=int(g[-1])
        move=T(EYE_X if k==0 else -EYE_X)@R(pose[k]*YAW)
        return (group_matrix('pitch',angle,pose)@move) if world else move
    return np.eye(4)

def to_metres(matrix):
    result=matrix.copy()
    result[:3,3]/=1000
    return result

def glb():
    scene=trimesh.Scene(base_frame='AIDA_D01_Z_up')
    def parent(g):
        if g.startswith('arm_'): return 'rotor'
        if g.startswith('slide_'): return 'arm_'+g[-1]
        if g.startswith('eye_'): return 'pitch'
        return scene.graph.base_frame
    groups=['fixed','cover','mouth','rotor','pinion','pitch','eye_0','eye_1']
    groups += [f'{g}_{k}' for k in range(4) for g in ('arm','slide')]
    def y_up(m):
        return R(-90,X)@m
    for g in groups:
        matrix=group_matrix(g,0,world=False)
        if parent(g)==scene.graph.base_frame:
            matrix=y_up(matrix)
        scene.graph.update(frame_to=g,frame_from=parent(g),matrix=to_metres(matrix))
    for n,tag,g,m in MODELS:
        mesh=SHAPES[n].copy()
        mesh.apply_scale(.001)
        material=trimesh.visual.material.PBRMaterial(
             name=n,baseColorFactor=COLORS[n],roughnessFactor=.58,
             alphaMode='BLEND' if COLORS[n][3]<255 else 'OPAQUE',doubleSided=COLORS[n][3]<255)
        if n.startswith('Native_matrix_') and COLORS[n][0]>100:
            material.emissiveFactor=[.75,.04,.01]
        mesh.visual=trimesh.visual.TextureVisuals(material=material)
        scene.add_geometry(mesh,node_name=tag,geom_name=tag,parent_node_name=g,transform=to_metres(m))
    raw=trimesh.exchange.gltf.export_glb(scene,include_normals=True)
    jlen=struct.unpack_from('<I',raw,12)[0]
    tree=json.loads(raw[20:20+jlen])
    buffer=bytearray(raw[28+jlen:])
    node_index={node['name']:i for i,node in enumerate(tree['nodes'])}
    anim={'name':'Four stage changes and wraparound','channels':[],'samplers':[]}
    times=np.linspace(0,16.0,241,dtype='<f4')

    def accessor(values,kind):
        data=np.asarray(values,dtype='<f4')
        view=len(tree['bufferViews'])
        tree['bufferViews'].append({'buffer':0,'byteOffset':len(buffer),'byteLength':data.nbytes})
        buffer.extend(data.tobytes())
        idx=len(tree['accessors'])
        entry={'bufferView':view,'componentType':5126,'count':len(data),'type':kind}
        if kind=='SCALAR':
            entry|={'min':[float(data.min())],'max':[float(data.max())]}
        tree['accessors'].append(entry)
        return idx

    def channel(g,prop,values,kind):
        idx=len(anim['samplers'])
        anim['samplers'].append({'input':clock,'output':accessor(values,kind),'interpolation':'LINEAR'})
        anim['channels'].append({'sampler':idx,'target':{'node':node_index[g],'path':prop}})

    clock=accessor(times,'SCALAR')
    angles=np.array([angle_at(float(t))[0] for t in times])
    def quaternion(degrees,axis):
        r=math.radians(degrees)/2
        return [*(math.sin(r)*np.asarray(axis)),math.cos(r)]
    for g in ('rotor','pinion'):
        node=tree['nodes'][node_index[g]]
        node.pop('matrix',None)
        if g=='pinion':
            node['translation']=[0,0,MOTOR_CENTER/1000]
        # Quaternions implement the pre-rotated Z-up root convention in glTF Y-up.
        quats=[]
        for a in angles:
            if g=='pinion':
                a=-a*RING_TEETH/PINION_TEETH
            src=R(-90,X)@R(a)
            w,x,y,z=trimesh.transformations.quaternion_from_matrix(src)
            val=np.array([x,y,z,w])
            if quats and np.dot(val,quats[-1])<0:
                val=-val
            quats.append(val.tolist())
        node['rotation']=quats[0]
        channel(g,'rotation',quats,'VEC4')
    for k in range(4):
        g=f'slide_{k}'
        node=tree['nodes'][node_index[g]]
        node.pop('matrix',None)
        node['translation']=[0,lift(-k*90)/1000,0]
        channel(g,'translation',[[0,lift(a-k*90)/1000,0] for a in angles],'VEC3')
    tree['animations']=[anim]
    tree['buffers'][0]['byteLength']=len(buffer)
    encoded=json.dumps(tree,separators=(',',':')).encode()
    encoded+=b' '*(-len(encoded)%4)
    out=struct.pack('<4sIIII',b'glTF',2,28+len(encoded)+len(buffer),len(encoded),0x4E4F534A)
    out+=encoded+struct.pack('<II',len(buffer),0x004E4942)+buffer
    (OUT/'AIDA_D01.glb').write_bytes(out)

def angle_at(seconds):
    stage=min(3,int(seconds//4))
    local=seconds-stage*4
    f=max(0,min(1,(local-.4)/3.6))
    if local<.4:
        pose=tuple(v*(1-local/.4) for v in expressive_pose(stage))
    else:
        pose=(0,0,0)
    return 90*(stage+f),pose

def label(draw,xy,text,size,fill):
    fonts=Path('/usr/share/fonts/truetype/dejavu')
    fontpath=fonts/'DejaVuSans.ttf'
    draw.text(xy,text,fill=fill,font=ImageFont.truetype(str(fontpath),size) if fontpath.exists() else None)

def render(angle,pose,eye,target,span,w,h,step_label=None,explode=False,with_cover=False,closeup=False):
    up=np.array([0,0,1.])
    eye=np.array(eye)
    target=np.array(target)
    axis=eye-target
    axis=axis/np.linalg.norm(axis)
    right=np.cross(up,axis)
    right/=np.linalg.norm(right)
    up=np.cross(axis,right)
    view=np.column_stack((right,up,axis))
    image=Image.new('RGB',(w,h),'#1a201e')
    draw=ImageDraw.Draw(image)
    for y in range(h):
        v=y/h
        draw.line((0,y,w,y),fill=(int(23+10*v),int(31+9*v),int(27+9*v)))
    pix=[]
    depths=[]
    shades=[]
    light=np.array([-.45,.55,.70])
    for name,tag,g,base in MODELS:
        if g=='cover' or (not with_cover and name=='rim_clip') or (closeup and name.startswith(('vessel_foot','rim_clip','vented_floor','nameplate','base_deck'))):
            continue
        if closeup and g.startswith(('arm_','slide_')):
            k=int(g[-1])
            if abs((angle-k*90+180)%360-180)>103:
                continue
        transform=group_matrix(g,angle,pose)@base
        if explode:
            z=45 if name.startswith(('mask_','radial_carriage')) else 0
            z+=55 if name.startswith(('fixed_core','pitch_','globe','Yaw_servo','Shared_pitch','Iris','Pupil')) else 0
            z+=19 if name.startswith(('rotor_','dual_rod','closed_track')) else 0
            transform=T(z=z)@transform
        mesh=SHAPES[name]
        verts=mesh.vertices@transform[:3,:3].T+transform[:3,3]
        v=(verts-target)@view
        v[:,:2]*=w/span
        v[:,0]+=w/2
        v[:,1]=h/2-v[:,1]
        normal=mesh.face_normals@transform[:3,:3].T
        tris=v[mesh.faces]
        use=(normal@axis>0.001)&(tris[:,:,0].max(axis=1)>=0)&(tris[:,:,0].min(axis=1)<=w)&(tris[:,:,1].max(axis=1)>=0)&(tris[:,:,1].min(axis=1)<=h)
        tris=tris[use]
        if not len(tris):
            continue
        rect=tris[:,:,:2].max(axis=1)-tris[:,:,:2].min(axis=1)
        large=(rect[:,0]*rect[:,1])>.16
        tris=tris[large]
        lum=np.clip(.60+.4*(normal[use][large]@light),.30,1)
        col=COLORS[name][:3].astype(float)
        if name.startswith('Native_matrix_') and g=='mouth' and abs(angle%90)>.1 and step_label:
            col=np.array([75.,24.,21.])
        if name.startswith('mask_'):
            relief=mesh.triangles_center[use][large]
            # Color-stage concept shows raised hair/brow relief and patina on the same physical mesh.
            hair=(relief[:,2]>180)&(relief[:,1]>MASK_BACK+MASK_OFFSET_Y+6.0)
            nose=(abs(relief[:,0])<8)&(relief[:,2]<158)&(relief[:,1]>MASK_BACK+MASK_OFFSET_Y+7)
            brows=(relief[:,2]>=169)&(relief[:,2]<=181)&(relief[:,1]>MASK_BACK+MASK_OFFSET_Y+6.0)&(~nose)
            nominal=np.broadcast_to(col,(len(relief),3)).copy()
            nominal[hair|brows]=np.array([115,81,50]) if name in ('mask_1','mask_2') else np.array([74,88,66])
            if name=='mask_2':
                spectacles=np.minimum(
                    np.hypot(relief[:,0]-23,relief[:,2]-157.85),
                    np.hypot(relief[:,0]+23,relief[:,2]-156.15))
                nominal[(spectacles>=18.3)&(spectacles<=20.01)&(relief[:,1]>MASK_BACK+MASK_OFFSET_Y+5.5)]=[153,120,71]
            rgb=np.clip(lum[:,None]*nominal,0,255)
        else:
            rgb=np.clip(lum[:,None]*col,0,255)
        pix.append(tris[:,:,:2].astype(np.int32))
        depths.append(tris[:,:,2].mean(axis=1))
        shades.append(rgb.astype(np.uint8))
    if pix:
        pixels=np.concatenate(pix)
        dark=np.concatenate(shades)
        for i in np.argsort(np.concatenate(depths)):
            draw.polygon(list(zip(pixels[i,:,0].tolist(),pixels[i,:,1].tolist())),
                         fill=tuple(dark[i].tolist()))
    if with_cover:
        overlay=Image.new('RGBA',image.size)
        glass=ImageDraw.Draw(overlay)
        def project(points):
            xy=(np.asarray(points)-target)@view
            return [(w/2+p[0]*w/span,h/2-p[1]*w/span) for p in xy]
        for radius,z,alpha in ((JAR_OD/2,COVER_BASE_Z,76),(JAR_OD/2,LID_RIM_Z+LID_THICKNESS,115),
                               (JAR_ID/2,LID_RIM_Z+.6,65)):
            pts=project([(radius*cos(a),radius*sin(a),z) for a in np.linspace(0,2*pi,100)])
            glass.line(pts,fill=(162,212,199,alpha),width=2)
        for offset in (-1,1):
            x,y=right[:2]*offset*(JAR_OD/2)
            glass.line(project([(x,y,COVER_BASE_Z),(x,y,LID_RIM_Z)]),fill=(170,224,207,100),width=2)
        image=Image.alpha_composite(image.convert('RGBA'),overlay).convert('RGB')
        draw=ImageDraw.Draw(image)
    if step_label:
        draw.rounded_rectangle((11,11,w-11,52),radius=7,fill='#141b17')
        label(draw,(24,23),step_label,16,'#eee1bf')
    return image

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--stills-only',action='store_true')
    parser.add_argument('--glb-only',action='store_true')
    args=parser.parse_args()
    setup()
    glb()
    if args.glb_only:
        return
    for k in range(4):
        render(k*90,expressive_pose(k),(0,485,158),(0,105,153),120,615,580,
               f'{["I","II","III","IV"][k]}   {STAGES[k]}').save(OUT/f'stage_{k+1}.png')
    render(0,(0,0,0),(240,490,288),(0,0,108),350,800,720,
           'AIDA   /   D01 assembly',with_cover=True).save(OUT/'assembly.png')
    render(0,(0,0,0),(280,510,380),(0,0,133),382,800,760,
           'AIDA   /   Exploded layers',explode=True).save(ROOT/'assembly'/'exploded.png')
    if args.stills_only:
        return
    fps=3
    video=OUT/'AIDA_D01_motion_build.mp4'
    with subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe',
           '-framerate',str(fps),'-i','-','-vf','fps=15','-c:v','libx264','-threads','2','-crf','20','-pix_fmt','yuv420p',
           '-movflags','+faststart',str(video)],stdin=subprocess.PIPE) as f:
        try:
            for i in range(60):
                t=min(16,i/fps)
                if i<48:
                    angle,pose=angle_at(t)
                    tag=f'{STAGES[int(t//4)]}  →  {STAGES[(int(t//4)+1)%4]}'
                    image=render(angle,pose,(270,490,307),(0,0,106),340,440,376,tag)
                else:
                    local=(i-48)/11
                    angle=90*local
                    image=render(angle,(0,0,0),(222,318,306),(0,63,101),265,440,376,
                                 'Close-up   /   captive follower and radial travel',closeup=True)
                image.save(f.stdin,format='PNG',compress_level=1)
            f.stdin.close()
            assert f.wait()==0
            video.replace(OUT/'AIDA_D01_motion.mp4')
        finally:
            if f.poll() is None:
                f.terminate()

if __name__=='__main__':
    main()
