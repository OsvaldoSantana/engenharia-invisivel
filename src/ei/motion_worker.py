"""Render the reconstructed EI-06.1b frame trace using reusable VTK actors.

Only local media, bounded geometry and labels. Not a general scene compiler.
"""
import argparse
import os
import platform
import subprocess
import time
from pathlib import Path
from .contracts import ROOT, check, load
from .panel import write_new, fingerprint
from .render_benchmark import WIDTH, HEIGHT, FPS, FRAMES, SCENE_HEIGHT, probe_media, file_sha
from .motion import make_plan, build, frame
from .vtk_bench_worker import _libs, _fonts, _draw_arrow, BG, FG, MUTED, CYAN, AMBER, OFFSET


class Stage:
    def __init__(self,vtk,catalog,first):
        self.r=vtk.vtkRenderer();self.r.SetBackground(*(c/255 for c in BG));self.r.SetBackground2(.09,.16,.22);self.r.GradientBackgroundOn()
        self.win=vtk.vtkRenderWindow();self.win.SetOffScreenRendering(1);self.win.SetSize(WIDTH,SCENE_HEIGHT);self.win.SetMultiSamples(4);self.win.AddRenderer(self.r)
        self.r.AutomaticLightCreationOff();c=first['camera'];t=c['target_m'];scale=c['parallel_scale_m']*1.18
        for direction,intensity,color in [((3,-5,6),1,(.95,.97,1)),((-4,-2,5),.5,(.55,.8,1)),((2,4,4),.55,(1,.83,.61))]:
            light=vtk.vtkLight();light.SetLightTypeToSceneLight();light.SetPosition(*(t[i]+scale*direction[i] for i in range(3)));light.SetFocalPoint(*t);light.SetIntensity(intensity);light.SetColor(*color);self.r.AddLight(light)
        cam=self.r.GetActiveCamera();cam.SetPosition(*c['position_m']);cam.SetFocalPoint(*t);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();cam.SetParallelScale(scale)
        self.items={}
        for p in first['instances']:
            for j,g in enumerate(p['primitives']):
                shape=g['shape']
                if shape=='box':src=vtk.vtkCubeSource()
                elif shape=='cylinder':src=vtk.vtkCylinderSource();src.SetResolution(g['resolution'])
                elif shape=='sphere':src=vtk.vtkSphereSource();src.SetThetaResolution(g['resolution']);src.SetPhiResolution(g['resolution'])
                else:raise ValueError('unknown primitive')
                mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(src.GetOutputPort());actor=vtk.vtkActor();actor.SetMapper(mapper);prop=actor.GetProperty();prop.SetColor(*catalog['materials'][p['material']]['rgb']);prop.SetAmbient(.25);prop.SetDiffuse(.75);prop.SetSpecular(.30);prop.SetSpecularPower(28);self.r.AddActor(actor)
                self.items[p['instance_id'],j]=(src,actor,shape)
        self.update(first);self.r.ResetCameraClippingRange();self.win.Render()
        self.grab=vtk.vtkWindowToImageFilter();self.grab.SetInput(self.win);self.grab.SetInputBufferTypeToRGB();self.grab.ReadFrontBufferOff();self.grab.ShouldRerenderOff()

    def update(self,f):
        keys=set()
        for p in f['instances']:
            for j,g in enumerate(p['primitives']):
                key=(p['instance_id'],j);keys.add(key);src,actor,shape=self.items[key];check(shape==g['shape'],'worker primitive changed')
                actor.SetPosition(*g['center_m']);actor.SetOrientation(0,0,0)
                if shape=='box':src.SetXLength(g['size_m'][0]);src.SetYLength(g['size_m'][1]);src.SetZLength(g['size_m'][2])
                elif shape=='cylinder':
                    src.SetRadius(g['radius_m']);src.SetHeight(g['length_m'])
                    if g['axis']=='z':actor.RotateX(90)
                    elif g['axis']=='x':actor.RotateZ(-90)
                    else:raise ValueError('unknown cylinder axis')
                else:src.SetRadius(g['radius_m'])
                # Rotation is only used on boxes/spheres in this contract.
                check(shape!='cylinder' or g['orientation_z_deg']==0,'unsupported rotating cylinder')
                actor.RotateZ(g['orientation_z_deg']);actor.GetProperty().SetOpacity(p['display_opacity'])
        check(keys==set(self.items),'worker topology changed')

    def project(self,xyz):
        self.r.SetWorldPoint(*xyz,1);self.r.WorldToDisplay();x,y,_=self.r.GetDisplayPoint();return x,OFFSET+SCENE_HEIGHT-y

    def render(self,f,convert,Image):
        self.update(f);self.win.Render();self.grab.Modified();self.grab.Update();rgb=convert(self.grab.GetOutput().GetPointData().GetScalars()).reshape(SCENE_HEIGHT,WIDTH,3)[::-1].copy()
        return Image.fromarray(rgb)

    def close(self):self.win.Finalize()


def compose(Image,ImageDraw,fonts,stage,raw,f):
    im=Image.new('RGB',(WIDTH,HEIGHT),BG);im.paste(raw,(0,OFFSET));d=ImageDraw.Draw(im);m=f['measurements'];sid=f['scene_id']
    def tx(x,y,s,size=30,color=FG,bold=False,anchor=None):
        box=d.textbbox((x,y),s,font=fonts[size,bold],anchor=anchor);check(box[0]>=0 and box[2]<=WIDTH and box[1]>=0 and box[3]<=HEIGHT,'label outside frame')
        d.text((x,y),s,font=fonts[size,bold],fill=color,anchor=anchor)
    def fmt(n,k=2):return f'{n:,.{k}f}'.replace(',','_').replace('.',',').replace('_','.')
    tx(62,50,'ENGENHARIA INVISÍVEL   /   EI-06.1b',26,CYAN,True)
    if sid=='pressure':
        title='Quanto vale a pressão?';subtitle='Coluna de água · estados em repouso';left=('ALTURA h',fmt(m['depth_m'])+' m');right=('PRESSÃO RELATIVA',fmt(m['pressure_pa']/1000)+' kPa');formula='p = ρ g h';note='Superfície aberta · mesma densidade e gravidade.';limit='Comparação estática; não representa enchimento ou vazão.'
    elif sid=='lever':
        title='Distância e torque';subtitle='Eixo fixo · força perpendicular';left=('BRAÇO r',fmt(m['lever_arm_m'])+' m');right=('TORQUE',fmt(m['torque_nm'],1)+' N·m');formula='τ = r F  (F = 20 N; 90°)';note='A força acompanha o braço e permanece perpendicular.';limit='Rotação ilustrativa; não calcula dinâmica ou atrito.'
    else:
        title='Força × deslocamento';subtitle='Pistões ideais · geometrias comparadas';left=('FORÇA DE SAÍDA',fmt(m['force2_n'],0)+' N');right=('CURSO CALCULADO',fmt(m['travel2_m']*1000,1)+' mm');formula='F₂ / F₁ = A₂ / A₁';note='Entrada: 100 N · 100 mm. Trabalho ideal: 10 J.';limit='Compara áreas; curso não animado. Sem perdas no modelo.'
    tx(62,123,title,58,FG,True);tx(62,222,subtitle,33,MUTED);d.line([(62,292),(1018,292)],fill=(47,73,88),width=2)
    for dim in f['dimension_lines']:
        a,b=stage.project(dim['from_m']),stage.project(dim['to_m']);d.line([a,b],fill=AMBER,width=5)
        for x,y in (a,b):d.ellipse((x-5,y-5,x+5,y+5),fill=AMBER)
        # Numeric measure is shown in the lower panel, not a projected length.
    for arrow in f['force_arrows']:_draw_arrow(d,stage.project(arrow['from_m']),stage.project(arrow['to_m']),CYAN,7)
    d.rounded_rectangle((62,1390,1018,1750),radius=28,fill=(24,38,51),outline=(48,74,91),width=2)
    tx(100,1426,left[0],26,MUTED,True);tx(565,1426,right[0],26,MUTED,True);tx(100,1475,left[1],52,AMBER,True);tx(565,1475,right[1],52,CYAN,True)
    d.line([(100,1558),(980,1558)],fill=(49,73,89),width=2);tx(100,1580,formula,44,FG,True);tx(100,1665,note,26,MUTED)
    tx(62,1790,limit,26,MUTED);tx(62,1840,'MODELO IDEAL · SETAS ESQUEMÁTICAS · SEM ÁUDIO',25,CYAN,True)
    return im


def render(directory,sid):
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation');directory=Path(directory);check(directory.is_dir(),'output directory required')
    dst=directory/f'{sid}.mp4';tmp=directory/f'{sid}.partial.mp4';rep=directory/f'{sid}.json';check(not any(x.exists() for x in (dst,tmp,rep)),'output exists')
    p=make_plan();trace=build(p);tr=next(x for x in trace['artifact']['traces'] if x['scene_id']==sid);vtk,np,psutil,convert,Image,ImageDraw,ImageFont=_libs();fonts,font_hashes=_fonts(ImageFont)
    stage=Stage(vtk,p['catalog'],frame(p,sid,0));proc=None;t=time.perf_counter();peak=0;encoded_hashes=[]
    try:
        cap=stage.win.ReportCapabilities();renderer=next((x.split(':',1)[-1].strip() for x in cap.splitlines() if 'OpenGL renderer string:' in x),'unknown')
        proc=subprocess.Popen(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WIDTH}x{HEIGHT}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(tmp)],stdin=subprocess.PIPE)
        for n in range(FRAMES):
            f=frame(p,sid,n);check(f['frame_sha256']==tr['frame_sha256'][n],'frame trace mismatch');im=compose(Image,ImageDraw,fonts,stage,stage.render(f,convert,Image),f);proc.stdin.write(im.tobytes());encoded_hashes.append(f['frame_sha256']);peak=max(peak,psutil.Process().memory_info().rss)
        proc.stdin.close();check(proc.wait(timeout=60)==0,'encode failed');elapsed=time.perf_counter()-t;media=probe_media(tmp);check(fingerprint(encoded_hashes)==tr['trace_sha256'],'render coverage mismatch')
        # The unique new output is published without replacing a previous file.
        os.link(tmp,dst);tmp.unlink();check(probe_media(dst)==media,'published video changed')
        report={'origin':'local_vtk_motion','scene_id':sid,'plan_sha256':p['plan_sha256'],'motion_report_sha256':trace['artifact_sha256'],'trace_sha256':tr['trace_sha256'],
                'media':media,'render_encode_seconds':elapsed,'sampled_process_rss_bytes':peak,'vtk':vtk.vtkVersion.GetVTKVersion(),'python':platform.python_version(),'renderer':renderer,'font_sha256':font_hashes,
                'independent_visual_review':False,'production_authorized':False,'publication_authorized':False}
        write_new(rep,dict(report,evidence_sha256=fingerprint(report)));print(sid,round(elapsed,3),media['sha256'])
    finally:
        if proc is not None and proc.poll() is None:
            proc.kill();proc.wait(timeout=10)
        stage.close()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',type=Path,required=True);p.add_argument('--scene',choices=('pressure','lever','pistons'),required=True);a=p.parse_args();render(a.directory,a.scene)

if __name__=='__main__':main()
