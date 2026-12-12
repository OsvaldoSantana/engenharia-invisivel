"""Local VTK adapter for the additive hydraulic/mechanical teaching catalog."""
import argparse
import math
import os
import platform
import subprocess
import time
from pathlib import Path
from .contracts import ROOT, check, load
from .panel import fingerprint, write_new
from .hydromech import SCENES, COLORS, make_plan, build, frame, add, rz
from .render_benchmark import WIDTH, HEIGHT, FPS, FRAMES, SCENE_HEIGHT, probe_media
from .vtk_bench_worker import _libs, _fonts, BG, FG, MUTED, CYAN, AMBER, OFFSET


def polydata(vtk,points,faces):
    pts=vtk.vtkPoints();pts.SetDataTypeToDouble()
    for p in points:pts.InsertNextPoint(*p)
    cells=vtk.vtkCellArray()
    for face in faces:
        cells.InsertNextCell(len(face))
        for i in face:cells.InsertCellPoint(i)
    pd=vtk.vtkPolyData();pd.SetPoints(pts);pd.SetPolys(cells)
    normals=vtk.vtkPolyDataNormals();normals.SetInputData(pd);normals.ConsistencyOn();normals.AutoOrientNormalsOn();normals.SetFeatureAngle(45);normals.Update()
    return normals.GetOutput()


def sweep_mesh(g):
    """Watertight annular sweep for an individual straight or planar curved sleeve.
    Intersecting tee sleeves are not Boolean-unioned. No engineering mesh approval.
    """
    path=g['path_m'];n=g['sides'];k=len(path);points=[];faces=[]
    for radius in (g['outer_radius_m'],g['inner_radius_m']):
        for i,p in enumerate(path):
            a,b=path[max(0,i-1)],path[min(k-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1]
            if 'end_tangents_xy' in g and i in (0,k-1):dx,dy=g['end_tangents_xy'][0 if i==0 else 1]
            l=math.hypot(dx,dy);check(l>0,'degenerate sweep tangent');nx,ny=-dy/l,dx/l
            for j in range(n):
                th=2*math.pi*j/n;points.append([p[0]+nx*radius*math.cos(th),p[1]+ny*radius*math.cos(th),p[2]+radius*math.sin(th)])
    def ix(layer,i,j):return layer*k*n+i*n+j%n
    for i in range(k-1):
        for j in range(n):
            q=[ix(0,i,j),ix(0,i,j+1),ix(0,i+1,j+1),ix(0,i+1,j)];faces.append(q)
            q=[ix(1,i,j),ix(1,i+1,j),ix(1,i+1,j+1),ix(1,i,j+1)];faces.append(q)
    for i in (0,k-1):
        for j in range(n):
            q=[ix(0,i,j),ix(1,i,j),ix(1,i,j+1),ix(0,i,j+1)];faces.append(q if i==0 else q[::-1])
    return points,faces


def shell(vtk,g):return polydata(vtk,*sweep_mesh(g))


def gear_mesh(g):
    p=g['outline_xy_m'];n=len(p);z=g['face_width_m']/2
    points=[[x,y,h] for h in (-z,z) for x,y in p]+[[0,0,-z],[0,0,z]];faces=[]
    for i in range(n):
        j=(i+1)%n;faces.extend([[2*n,j,i],[2*n+1,n+i,n+j],[i,j,n+j,n+i]])
    return points,faces


def gear(vtk,g):return polydata(vtk,*gear_mesh(g))


class Stage:
    def __init__(self,vtk,p,sid):
        self.vtk=vtk;self.sid=sid;self.a=p['scenes'][sid];self.r=vtk.vtkRenderer();self.r.SetBackground(*(c/255 for c in BG));self.r.SetBackground2(.09,.16,.22);self.r.GradientBackgroundOn()
        self.win=vtk.vtkRenderWindow();self.win.SetOffScreenRendering(1);self.win.SetSize(WIDTH,SCENE_HEIGHT);self.win.SetMultiSamples(0);self.win.AddRenderer(self.r)
        self.r.SetUseDepthPeeling(True);self.r.SetMaximumNumberOfPeels(24);self.r.SetOcclusionRatio(.1);self.win.SetAlphaBitPlanes(1)
        self.r.AutomaticLightCreationOff();self.rot=[];self.branch_lines=[];self.gate_actor=None
        cam=self.r.GetActiveCamera()
        if sid=='hydraulic_branch':
            target=[-.55,.45,.0];position=[.2,-2.5,5.5];scale=1.27
            for part in self.a['parts']:
                for j,g in enumerate(part['geometry']):
                    rgba=COLORS['coupling' if part['asset_id']=='coupling' else 'pipe'];a=self.actor(shell(vtk,g),rgba);a.SetPosition(*part['origin_m']);a.RotateZ(part['yaw_deg'])
                    # Colored centerlines represent availability, not actual flowing water.
                    if j==0 and part['instance_id'] not in ('valve','branch_out'):
                        line=self.line(g['path_m'],.013,(.20,.87,.91,1.));line.SetPosition(*part['origin_m']);line.RotateZ(part['yaw_deg'])
                    elif part['instance_id'] in ('valve','branch_out'):
                        line=self.line(g['path_m'],.013,(.20,.87,.91,1.));line.SetPosition(*part['origin_m']);line.RotateZ(part['yaw_deg']);self.branch_lines.append(line)
                if part['asset_id']=='tee':
                    g=part['geometry'][1];line=self.line(g['path_m'],.013,(.20,.87,.91,1.));line.SetPosition(*part['origin_m']);line.RotateZ(part['yaw_deg'])
                if part['asset_id']=='gate_valve':
                    self.gate_actor=self.box(part['meta']['gate_size_m'],COLORS['gate']);self.gate_actor.RotateZ(part['yaw_deg']);self.stem=self.cylinder(.014,.22,COLORS['shaft'])
        else:
            parts=self.a['parts'];mid=parts[-1]['origin_m'][1]/2;target=[0,mid,0];position=[.7,mid-1.1,4.8];scale=.72 if sid=='gear_pair' else 1.02
            for i,(part,shaft) in enumerate(zip(parts,self.a['legacy_shafts'])):
                c=part['origin_m'];g=part['geometry'][0];r=part['meta']['pitch_radius_m'];color=COLORS[('bronze','gear_blue','gear_gray')[i]]
                a=self.actor(gear(vtk,g),color);a.SetPosition(*c)
                # Reuse EI-06.1a round-member shaft geometry verbatim.
                sh=shaft['primitives'][0];shaft_a=self.cylinder(sh['radius_m'],sh['length_m'],COLORS['shaft']);shaft_a.SetPosition(*sh['center_m'])
                hub=self.cylinder(r*.27,g['face_width_m']+.032,COLORS['shaft']);hub.SetPosition(*c)
                marker=self.cylinder(r*.065,.012,(.98,.94,.70,1.));self.rot.append((a,marker,c,r*.64,g['face_width_m']/2+.008))
                # Thin dashed reference ring is drawn in 2D composition, not tooth contact.
        cam.SetPosition(*position);cam.SetFocalPoint(*target);cam.SetViewUp(0,1,0);cam.ParallelProjectionOn();cam.SetParallelScale(scale)
        for delta,intensity,color in [((2,-4,6),1.,(.96,.98,1)),((-3,2,4),.55,(.58,.82,1)),((3,4,2),.5,(1,.84,.59))]:
            l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.SetPosition(*add(target,[x*scale for x in delta]));l.SetFocalPoint(*target);l.SetIntensity(intensity);l.SetColor(*color);self.r.AddLight(l)
        self.update(frame(p,sid,0));self.r.ResetCameraClippingRange();self.win.Render()
        self.grab=vtk.vtkWindowToImageFilter();self.grab.SetInput(self.win);self.grab.SetInputBufferTypeToRGB();self.grab.ReadFrontBufferOff();self.grab.ShouldRerenderOff()

    def actor(self,pd,rgba):
        mapper=self.vtk.vtkPolyDataMapper();mapper.SetInputData(pd);a=self.vtk.vtkActor();a.SetMapper(mapper);prop=a.GetProperty();prop.SetColor(*rgba[:3]);prop.SetOpacity(rgba[3]);prop.SetAmbient(.24);prop.SetDiffuse(.76);prop.SetSpecular(.32);prop.SetSpecularPower(26);self.r.AddActor(a);return a
    def box(self,size,color):
        s=self.vtk.vtkCubeSource();s.SetXLength(size[0]);s.SetYLength(size[1]);s.SetZLength(size[2]);s.Update();return self.actor(s.GetOutput(),color)
    def cylinder(self,r,l,color):
        s=self.vtk.vtkCylinderSource();s.SetResolution(48);s.SetRadius(r);s.SetHeight(l);s.Update();a=self.actor(s.GetOutput(),color);a.RotateX(90);return a
    def line(self,path,r,color):
        pts=self.vtk.vtkPoints();l=self.vtk.vtkCellArray();l.InsertNextCell(len(path))
        for j,p in enumerate(path):pts.InsertNextPoint(*p);l.InsertCellPoint(j)
        pd=self.vtk.vtkPolyData();pd.SetPoints(pts);pd.SetLines(l);t=self.vtk.vtkTubeFilter();t.SetInputData(pd);t.SetRadius(r);t.SetNumberOfSides(16);t.CappingOn();t.Update();return self.actor(t.GetOutput(),color)
    def update(self,f):
        s=f['state']
        if self.sid=='hydraulic_branch':
            c=s['gate_center_m'];self.gate_actor.SetPosition(*c);self.stem.SetPosition(*add(c,[0,0,.15]))
            for line in self.branch_lines:line.SetVisibility(s['outlet_paths']['branch_out']=='path_available')
        else:
            for (a,marker,c,r,z),th in zip(self.rot,s['angles_rad']):a.SetOrientation(0,0,math.degrees(th));marker.SetPosition(*add(c,[r*math.cos(th),r*math.sin(th),z]))
    def project(self,xyz):
        self.r.SetWorldPoint(*xyz,1.);self.r.WorldToDisplay();x,y,_=self.r.GetDisplayPoint();return x,OFFSET+SCENE_HEIGHT-y
    def render(self,f,convert,Image):
        self.update(f);self.win.Render();self.grab.Modified();self.grab.Update();a=convert(self.grab.GetOutput().GetPointData().GetScalars()).reshape(SCENE_HEIGHT,WIDTH,3)[::-1].copy();return Image.fromarray(a)
    def close(self):self.win.Finalize()


def compose(Image,ImageDraw,fonts,stage,raw,f):
    im=Image.new('RGB',(WIDTH,HEIGHT),BG);im.paste(raw,(0,OFFSET));d=ImageDraw.Draw(im);s=f['state'];sid=f['scene_id']
    def tx(x,y,text,size=30,color=FG,bold=False,anchor=None):
        font=fonts[size,bold];b=d.textbbox((x,y),text,font=font,anchor=anchor);check(0<=b[0] and b[2]<=WIDTH and 0<=b[1] and b[3]<=HEIGHT,'label outside frame');d.text((x,y),text,font=font,fill=color,anchor=anchor)
    tx(62,50,'ENGENHARIA INVISÍVEL  /  EI-06.2a',26,CYAN,True)
    if sid=='hydraulic_branch':
        title='Isolando um ramal';subtitle='Tê, luva, curva de 90° e válvula gaveta'
        for key,label in [('feed','ENTRADA'),('main_out','PRINCIPAL'),('branch_out','RAMAL')]:
            p=next(x for x in stage.a['parts'] if x['instance_id']==key);xyz=p['ports']['in' if key=='feed' else 'out']['position_m'];x,y=stage.project(xyz);x=max(120,min(WIDTH-120,x));y=max(OFFSET+48,min(OFFSET+SCENE_HEIGHT-48,y-36));tx(x,y,label,26,CYAN,True,'mm')
        st=s['outlet_paths']['branch_out'];status={'path_available':'ABERTO','isolated_ideal':'ISOLADO','indeterminate_transition':'TRANSIÇÃO'}[st]
        # Front section of the bore, scaled from the same inner radius and gate lift.
        v=next(x for x in stage.a['parts'] if x['asset_id']=='gate_valve');r=v['params']['inner_radius_m'];px=48/r;cx,cy=216,584;w=v['meta']['gate_size_m'][1]*px/2;h=v['meta']['gate_size_m'][2]*px/2;gy=cy-s['gate_lift_m']*px
        d.rounded_rectangle((60,364,371,690),radius=20,fill=(24,38,51),outline=(66,93,108),width=2);tx(216,399,'CORTE DA GAVETA',25,MUTED,True,'mm');d.ellipse((cx-59,cy-59,cx+59,cy+59),fill=(104,140,154));d.ellipse((cx-48,cy-48,cx+48,cy+48),fill=(38,123,146));d.rectangle((cx-w,gy-h,cx+w,gy+h),fill=AMBER,outline=(255,219,147),width=2);tx(216,665,'Obturador em amarelo',25,MUTED,False,'mm')
        left=('LINHA PRINCIPAL','ABERTA');right=('RAMAL',status);formula='Gaveta: '+str(round(s['opening_fraction']*100))+'% do curso';note='Ciano: caminho disponível (não indica vazão).';limit='Sem previsão de pressão, vazão ou estanqueidade.'
    else:
        title='Engrenagens em contato' if sid=='gear_pair' else 'O efeito da intermediária';subtitle='Círculos primitivos · rotação externa ideal'
        for i,(p,rpm) in enumerate(zip(stage.a['parts'],s['rpm'])):
            x,y=stage.project(add(p['origin_m'],[0,0,.075]));r=p['meta']['pitch_radius_m'];pts=[stage.project(add(p['origin_m'],[r*math.cos(k*2*math.pi/96),r*math.sin(k*2*math.pi/96),.035])) for k in range(97)]
            for k in range(0,96,4):d.line(pts[k:k+3],fill=AMBER,width=3)
            edge=max(q[0] for q in pts)+16;label_x=min(1008,edge+30);label_y=max(OFFSET+45,min(OFFSET+SCENE_HEIGHT-45,y));txt=f'{p["meta"]["teeth"]} dentes';tw=d.textlength(txt,font=fonts[26,True]);label_x=min(label_x,1018-tw);d.line([(edge,label_y),(label_x-5,label_y)],fill=MUTED,width=2);tx(label_x,label_y,txt,26,FG,True,'lm')
        left=('ENTRADA',f'{s["rpm"][0]:+.0f} rpm');right=('SAÍDA',f'{s["rpm"][-1]:+.0f} rpm');formula='ω saída / ω entrada = '+('-1/2' if sid=='gear_pair' else '+1/2');note='Sinal: sentido em torno do eixo Z (positivo/negativo).';limit='Dentes ilustrativos; sem cálculo de contato ou resistência.'
    tx(62,123,title,58,FG,True);tx(62,222,subtitle,33,MUTED);d.line([(62,292),(1018,292)],fill=(47,73,88),width=2)
    d.rounded_rectangle((62,1390,1018,1750),radius=28,fill=(24,38,51),outline=(48,74,91),width=2)
    tx(100,1426,left[0],26,MUTED,True);tx(565,1426,right[0],26,MUTED,True);tx(100,1475,left[1],44,AMBER,True);tx(565,1475,right[1],44,CYAN,True);d.line([(100,1558),(980,1558)],fill=(49,73,89),width=2);tx(100,1580,formula,44,FG,True);tx(100,1665,note,26,MUTED)
    tx(62,1790,limit,26,MUTED);tx(62,1840,'MODELO IDEAL · DEMONSTRAÇÃO · SEM ÁUDIO',25,CYAN,True);return im


def render(directory,sid):
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation');directory=Path(directory);check(directory.is_dir(),'output directory required');dst=directory/f'{sid}.mp4';tmp=directory/f'{sid}.partial.mp4';rep=directory/f'{sid}.json';check(not any(x.exists() for x in (dst,tmp,rep)),'output exists')
    p=make_plan();report=build(p);tr=next(x for x in report['artifact']['traces'] if x['scene_id']==sid);vtk,np,psutil,convert,Image,ImageDraw,ImageFont=_libs();fonts,font_hashes=_fonts(ImageFont);stage=Stage(vtk,p,sid);proc=None;t=time.perf_counter();peak=0;hashes=[]
    try:
        cap=stage.win.ReportCapabilities();renderer=next((x.split(':',1)[-1].strip() for x in cap.splitlines() if 'OpenGL renderer string:' in x),'unknown');proc=subprocess.Popen(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WIDTH}x{HEIGHT}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(tmp)],stdin=subprocess.PIPE)
        for n in range(FRAMES):
            f=frame(p,sid,n);check(f['frame_sha256']==tr['frame_hashes'][n],'trace mismatch');im=compose(Image,ImageDraw,fonts,stage,stage.render(f,convert,Image),f);proc.stdin.write(im.tobytes());hashes.append(f['frame_sha256']);peak=max(peak,psutil.Process().memory_info().rss)
        proc.stdin.close();check(proc.wait(timeout=60)==0,'encode failed');elapsed=time.perf_counter()-t;media=probe_media(tmp);check(fingerprint(hashes)==tr['trace_sha256'],'frame coverage mismatch');os.link(tmp,dst);tmp.unlink();check(probe_media(dst)==media,'video changed')
        row={'origin':'local_vtk_hydromech','scene_id':sid,'plan_sha256':p['plan_sha256'],'report_sha256':report['artifact_sha256'],'trace_sha256':tr['trace_sha256'],'media':media,'render_encode_seconds':elapsed,'sampled_process_rss_bytes':peak,'vtk':vtk.vtkVersion.GetVTKVersion(),'python':platform.python_version(),'renderer':renderer,'font_sha256':font_hashes,'independent_review':False,'production_authorized':False,'publication_authorized':False};write_new(rep,dict(row,evidence_sha256=fingerprint(row)));print(sid,round(elapsed,3),media['sha256'],flush=True)
    finally:
        if proc is not None and proc.poll() is None:proc.kill();proc.wait(timeout=10)
        stage.close()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',required=True,type=Path);p.add_argument('--scene',required=True,choices=SCENES);a=p.parse_args();render(a.directory,a.scene)

if __name__=='__main__':main()
