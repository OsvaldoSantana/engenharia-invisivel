"""Procedural VTK/Pillow worker. Optional dependencies. No generated images or audio."""
import argparse
import math
import os
import platform
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

from .contracts import ROOT, check, load, repository_text_bytes
from .panel import fingerprint, write_new
from .render_benchmark import (WIDTH, HEIGHT, FPS, FRAMES, WARMUP, SCENE_HEIGHT,
                               make_plan, state, probe_media, file_sha, summarize)

# All geometry original procedural primitives. Inputs never execute arbitrary code.
BG=(13,23,34); FG=(239,246,250); MUTED=(160,184,199); CYAN=(88,214,222); AMBER=(248,190,90)
STEEL=(.39,.49,.57); DARK=(.18,.26,.32); WATER=(.06,.53,.67); SURFACE=(.22,.78,.83); GOLD=(.91,.65,.22)
OFFSET=330


def _libs():
    import vtk, numpy as np, psutil
    from vtk.util.numpy_support import vtk_to_numpy
    from PIL import Image, ImageDraw, ImageFont
    return vtk,np,psutil,vtk_to_numpy,Image,ImageDraw,ImageFont


def _fonts(ImageFont):
    candidates=[(Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')),
                (Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/arial.ttf',Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/arialbd.ttf')]
    a,b=next(((a,b) for a,b in candidates if a.is_file() and b.is_file()),(None,None))
    check(a is not None,'no supported local font; install an authorized font')
    sizes=(25,26,28,30,33,34,38,44,52,58,62,70)
    return {(s,w):ImageFont.truetype(str(b if w else a),s) for s in sizes for w in (False,True)},[file_sha(a),file_sha(b)]


class Stage:
    def __init__(self, vtk, sid):
        self.vtk=vtk; self.r=vtk.vtkRenderer(); self.r.SetBackground(*(c/255 for c in BG));self.r.SetBackground2(.09,.16,.22);self.r.GradientBackgroundOn()
        self.win=vtk.vtkRenderWindow();self.win.SetOffScreenRendering(1);self.win.SetSize(WIDTH,SCENE_HEIGHT);self.win.SetMultiSamples(4);self.win.AddRenderer(self.r)
        self.r.AutomaticLightCreationOff()
        for pos,intensity,color in [((4,-6,8),.9,(.90,.97,1)),((-5,1,6),.55,(.45,.76,1)),((0,5,8),.55,(1,.87,.68))]:
            l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.SetPosition(*pos);l.SetFocalPoint(0,0,1.5);l.SetIntensity(intensity);l.SetColor(*color);self.r.AddLight(l)
        self.sid=sid
        self.box((0,0,-.16),(5.1,3.2,.28),DARK)
        if sid=='pressure':self._pressure()
        elif sid=='lever':self._lever()
        elif sid=='pistons':self._pistons()
        else:raise ValueError('unknown scene')
        self.r.ResetCameraClippingRange()
        self.win.Render()
        self.grab=vtk.vtkWindowToImageFilter();self.grab.SetInput(self.win);self.grab.SetInputBufferTypeToRGB();self.grab.ReadFrontBufferOff();self.grab.ShouldRerenderOff()

    def actor(self,s,color,opacity=1):
        m=self.vtk.vtkPolyDataMapper();m.SetInputConnection(s.GetOutputPort());a=self.vtk.vtkActor();a.SetMapper(m);p=a.GetProperty();p.SetColor(*color);p.SetOpacity(opacity);p.SetAmbient(.24);p.SetDiffuse(.76);p.SetSpecular(.32);p.SetSpecularPower(28);self.r.AddActor(a);return a

    def box(self,c,size,color):
        s=self.vtk.vtkCubeSource();s.SetCenter(*c);s.SetXLength(size[0]);s.SetYLength(size[1]);s.SetZLength(size[2]);return s,self.actor(s,color)

    def cylinder(self,c,r,h,color,axis='z'):
        s=self.vtk.vtkCylinderSource();s.SetRadius(r);s.SetHeight(h);s.SetResolution(64);a=self.actor(s,color);a.SetPosition(*c)
        if axis=='z':a.RotateX(90)
        elif axis=='x':a.RotateZ(90)
        return s,a

    def sphere(self,c,r,color):
        s=self.vtk.vtkSphereSource();s.SetRadius(r);s.SetThetaResolution(32);s.SetPhiResolution(20);a=self.actor(s,color);a.SetPosition(*c);return a

    def camera(self,pos,focal,scale):
        c=self.r.GetActiveCamera();c.SetPosition(*pos);c.SetFocalPoint(*focal);c.SetViewUp(0,0,1);c.ParallelProjectionOn();c.SetParallelScale(scale)

    def _pressure(self):
        # Open-front schematic tank. Water height and depth share one coordinate scale.
        self.box((0,0,-.01),(2.85,1.95,.16),STEEL)
        self.box((0,.89,1.82),(2.85,.14,3.65),STEEL)
        self.box((-1.35,0,1.82),(.14,1.8,3.65),STEEL)
        self.box((1.35,.55,1.82),(.14,.70,3.65),DARK)
        for x in (-1.35,1.35):
            self.box((x,-.88,1.82),(.12,.13,3.65),STEEL)
        self.water,_=self.box((0,0,.5),(2.54,1.65,1),WATER)
        self.surface,_=self.box((0,0,1),(2.54,1.65,.024),SURFACE)
        self.cylinder((1.15,-.93,.50),.135,.14,GOLD,axis='y')
        for i in range(1,8):self.box((-1.45,-.87,i*.5),(.15,.055,.027),STEEL)
        self.camera((5,-9,5.0),(0,0,1.75),2.75)

    def _lever(self):
        # Fixed door section; the force application point changes in separate tests.
        self.box((-1.75,0,1.48),(.24,.42,2.96),STEEL)
        self.box((0,0,1.48),(3.25,.18,2.78),(.47,.32,.20))
        self.box((0,-.105,1.48),(3.04,.05,2.54),(.61,.42,.24))
        for z in (.43,2.55):self.cylinder((-1.63,-.17,z),.12,.34,STEEL)
        self.cylinder((-1.63,-.17,1.48),.043,2.8,GOLD)
        self.marker=self.sphere((0,-.19,1.49),.11,GOLD)
        self.camera((4.4,-7.2,5.9),(0,0,1.45),2.8)

    def _pistons(self):
        # Ideal equal-elevation cross section. No actual jack, load or vehicle.
        self.cylinder((-.225,0,.35),.075,2.65,WATER,axis='x')
        self.small=[]
        for c,r,h,col in [((-1.55,0,.38),.72,.76,STEEL),((-1.55,0,1.28),.62,1.88,WATER),((-1.55,0,2.23),.65,.12,GOLD),((-1.55,0,2.48),.12,.46,STEEL)]:
            self.small.append((self.cylinder(c,r,h,col)[0],r))
        self.big=[]
        for c,r,h,col in [((1.10,0,.38),.72,.76,STEEL),((1.10,0,1.28),.62,1.88,WATER),((1.10,0,2.23),.65,.12,GOLD),((1.10,0,2.48),.12,.46,STEEL)]:
            self.big.append((self.cylinder(c,r,h,col)[0],r))
        self.camera((4.5,-9,5.0),(0,0,1.40),3.05)

    def update(self,s):
        i,o=s['inputs'],s['outputs']
        if self.sid=='pressure':
            level=.5+i['h_m'];self.water.SetCenter(0,0,level/2);self.water.SetZLength(level);self.surface.SetCenter(0,0,level)
        elif self.sid=='lever':self.marker.SetPosition(-1.63+3.25*i['r_m'],-.19,1.49)
        else:
            ratio=math.sqrt(i['area2_m2']/i['area1_m2'])
            # Start input area is 0.01, end 0.0001: only the smaller piston changes
            # in the source pack. Right piston is fixed; left radius shrinks.
            # Geometry must be proportional to actual areas, not arbitrary gain.
            # Right piston stays fixed. Input geometry scales by sqrt(A1/A2).
            for src,r in self.small:src.SetRadius(r/ratio)

    def project(self,xyz):
        self.r.SetWorldPoint(*xyz,1);self.r.WorldToDisplay();x,y,_=self.r.GetDisplayPoint();return (x,OFFSET+SCENE_HEIGHT-y)

    def render(self,st, vtk_to_numpy, Image):
        self.update(st);t=time.perf_counter();self.win.Render();self.grab.Modified();self.grab.Update();rgb=vtk_to_numpy(self.grab.GetOutput().GetPointData().GetScalars()).reshape(SCENE_HEIGHT,WIDTH,3)[::-1].copy()
        return Image.fromarray(rgb),time.perf_counter()-t

    def close(self):self.win.Finalize()


def _draw_arrow(draw,a,b,color,width=6):
    draw.line([a,b],fill=color,width=width);dx,dy=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dy)
    if n>1:
        ux,uy=dx/n,dy/n;draw.polygon([b,(b[0]-22*ux+10*uy,b[1]-22*uy-10*ux),(b[0]-22*ux-10*uy,b[1]-22*uy+10*ux)],fill=color)


def compose(Image,ImageDraw,fonts,stage,raw,st):
    im=Image.new('RGB',(WIDTH,HEIGHT),BG);im.paste(raw,(0,OFFSET));d=ImageDraw.Draw(im)
    def tx(x,y,s,size,color=FG,bold=False,anchor=None):d.text((x,y),s,font=fonts[size,bold],fill=color,anchor=anchor)
    def num(n,places):return f'{n:,.{places}f}'.replace(',','_').replace('.',',').replace('_','.')
    def measure(a,b,label):
        d.line([a,b],fill=AMBER,width=5)
        for x,y in (a,b):d.ellipse((x-5,y-5,x+5,y+5),fill=AMBER)
        x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
        if stage.sid=='pressure':x+=82
        else:y+=40
        d.rounded_rectangle((x-71,y-27,x+71,y+27),radius=10,fill=(23,37,50));tx(x,y,label,28,AMBER,True,'mm')
    i,o=st['inputs'],st['outputs'];sid=stage.sid
    tx(62,60,'ENGENHARIA INVISÍVEL   /   LAB 05.1',28,CYAN,True)
    if sid=='pressure':
        title='O peso da água';subtitle='Pressão estática · coluna de líquido';
        a=stage.project((1.58,-.96,.5+i['h_m']));b=stage.project((1.58,-.96,.5));measure(a,b,'h');d.line([b,stage.project((1.15,-.95,.5))],fill=AMBER,width=4)
        left=('ALTURA h',num(i['h_m'],2)+' m');right=('PRESSÃO',num(o['p_pa']/1000,2)+' kPa');formula='p = ρ g h';note='Água em repouso · reservatório aberto.';limit='Não mede vazão ou jato real.'
    elif sid=='lever':
        title='O braço de força';subtitle='Mesma força perpendicular · outro ponto';
        a=stage.project((-1.63,-.19,1.49));b=stage.project((-1.63+3.25*i['r_m'],-.19,1.49));measure((a[0],a[1]+46),(b[0],b[1]+46),'r');_draw_arrow(d,b,stage.project((-1.63+3.25*i['r_m'],-1.10,1.49)),CYAN)
        left=('DISTÂNCIA r',num(i['r_m'],2)+' m');right=('TORQUE',num(o['torque_nm'],1)+' N·m');formula='τ = r F  (F = 20 N; 90°)';note='Comparação de força perpendicular ao braço.';limit='Não calcula atrito ou esforço real da porta.'
    else:
        title='Força não é energia';subtitle='Dois pistões ideais · ganho de força';
        a=stage.project((-1.55,0,2.8));b=stage.project((-1.55,0,2.4));_draw_arrow(d,a,b,AMBER);_draw_arrow(d,stage.project((1.10,0,2.4)),stage.project((1.10,0,2.8)),CYAN)
        tx(a[0],a[1]-18,'100 N',28,AMBER,True,'ms');q=stage.project((1.10,0,2.8));tx(q[0],q[1]-18,'F₂',28,CYAN,True,'ms')
        left=('FORÇA DE SAÍDA',num(o['force2_n'],0)+' N');right=('CURSO DE SAÍDA',num(o['travel2_m']*1000,1)+' mm');formula='F₂ / F₁ = A₂ / A₁';note='Entrada: 100 N · 100 mm. Trabalho ideal: 10 J.';limit='Modelo sem perdas; não é macaco comercial.'
    tx(62,122,title,62,FG,True);tx(62,222,subtitle,33,MUTED);d.line([(62,292),(1018,292)],fill=(47,73,88),width=2)
    d.rounded_rectangle((62,1390,1018,1750),radius=28,fill=(24,38,51),outline=(48,74,91),width=2)
    tx(100,1426,left[0],26,MUTED,True);tx(565,1426,right[0],26,MUTED,True);tx(100,1475,left[1],52,AMBER,True);tx(565,1475,right[1],52,CYAN,True)
    d.line([(100,1558),(980,1558)],fill=(49,73,89),width=2);tx(100,1580,formula,44,FG,True);tx(100,1665,note,26,MUTED)
    tx(62,1790,limit,26,MUTED);tx(62,1840,'MODELO DIDÁTICO · COMPARAÇÃO DE ESTADOS · SEM ÁUDIO',25,CYAN,True)
    return im


def _environment(stage, font_hashes, vtk,np,Image):
    import PIL
    cap=stage.win.ReportCapabilities();renderer=next((x.split(':',1)[-1].strip() for x in cap.splitlines() if 'OpenGL renderer string:' in x),'unknown')
    def cg(name):
        p=Path('/sys/fs/cgroup')/name;return p.read_text().strip() if p.is_file() else None
    import psutil
    return {'python':platform.python_version(),'platform':platform.platform(),'vtk':vtk.vtkVersion.GetVTKVersion(),'pillow':PIL.__version__,'numpy':np.__version__,
        'ffmpeg':subprocess.check_output(['ffmpeg','-version'],text=True,timeout=10).splitlines()[0], 'renderer':renderer,'render_window':stage.win.GetClassName(),
        'font_sha256':font_hashes,'worker_sha256':__import__('hashlib').sha256(repository_text_bytes(Path(__file__))).hexdigest(),
        'available_cpus':len(psutil.Process().cpu_affinity()) if hasattr(psutil.Process(),'cpu_affinity') else os.cpu_count(),'cgroup_cpu_max':cg('cpu.max'),'cgroup_memory_max':cg('memory.max')}


def worker(directory,sid,rep):
    from .policy import authorize_effect
    from .render_benchmark import verify_plan
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation')
    directory=Path(directory);plan=verify_plan(load(directory/'plan.json'));scene=next(s for s in plan['scenes'] if s['scene_id']==sid)
    check(type(rep) is int and 1<=rep<=3,'invalid repetition');directory=Path(directory)
    dst=directory/f'{sid}-r{rep}.mp4';tmp=directory/f'{sid}-r{rep}.partial.mp4';report=directory/f'{sid}-r{rep}.json'
    check(not any(p.exists() for p in (dst,tmp,report)),'output already exists; use new directory')
    t0=time.perf_counter();vtk,np,psutil,convert,Image,ImageDraw,ImageFont=_libs();fonts,font_hashes=_fonts(ImageFont)
    stage=Stage(vtk,sid);environment=_environment(stage,font_hashes,vtk,np,Image)
    setup=time.perf_counter()-t0;t=time.perf_counter()
    try:
        for f in range(WARMUP):
            st=state(scene,f);raw,_=stage.render(st,convert,Image);compose(Image,ImageDraw,fonts,stage,raw,st)
        warmup=time.perf_counter()-t
        cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WIDTH}x{HEIGHT}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(tmp)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE);renders=[];overlays=[];frames=[];rss=[];states=[];p=psutil.Process();t=time.perf_counter()
        try:
            for f in range(FRAMES):
                begin=time.perf_counter();st=state(scene,f);states.append(st);raw,rt=stage.render(st,convert,Image);c=time.perf_counter();im=compose(Image,ImageDraw,fonts,stage,raw,st);overlays.append(time.perf_counter()-c);renders.append(rt);proc.stdin.write(im.tobytes());frames.append(time.perf_counter()-begin)
                total=p.memory_info().rss
                for child in p.children(recursive=True):
                    try:total+=child.memory_info().rss
                    except psutil.NoSuchProcess:pass
                rss.append(total);check(total<=6_000_000_000,'sampled memory ceiling exceeded')
            proc.stdin.close();check(proc.wait(timeout=90)==0,'encoder failed')
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
        elapsed=time.perf_counter()-t;end=time.perf_counter()-t0
        media=probe_media(tmp);check(not dst.exists(),'media already exists');tmp.rename(dst)
        result={'scene_id':sid,'repetition':rep,'plan_sha256':plan['plan_sha256'],'backend':'vtk_offscreen','environment':environment,
                'timing':{'setup_seconds':setup,'warmup_seconds':warmup,'render_encode_seconds':elapsed,'end_to_end_seconds':end,
                          'frame_pipeline_p95_ms':float(np.percentile(frames,95))*1000,'render_readback_median_ms':statistics.median(renders)*1000,'compose_median_ms':statistics.median(overlays)*1000},
                'peak_sampled_rss_bytes':max(rss),'media':media,'state_trace_sha256':fingerprint(states)}
        write_new(report,result);print(f'{sid} r{rep}: {elapsed:.2f}s / {max(rss)/1e6:.0f} MB',flush=True)
    finally:stage.close()


def run_benchmark(directory):
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation')
    check(shutil.which('ffmpeg') and shutil.which('ffprobe'),'missing FFmpeg or ffprobe')
    directory=Path(directory).resolve();check(not directory.exists(),'benchmark directory must be new')
    check(directory.parent.is_dir() and shutil.disk_usage(directory.parent).free>=1_000_000_000,'need at least 1 GB free for this microbenchmark')
    directory.mkdir();plan=make_plan();write_new(directory/'plan.json',plan)
    for j in plan['jobs']:
        subprocess.run([sys.executable,'-m','ei.vtk_bench_worker','--directory',str(directory),'--scene',j['scene_id'],'--repetition',str(j['repetition'])],check=True,timeout=180)
    runs=[load(directory/f"{j['scene_id']}-r{j['repetition']}.json") for j in plan['jobs']]
    r=summarize(plan,runs,directory);write_new(directory/'benchmark.json',r);print(r['artifact_sha256'],flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',required=True,type=Path);p.add_argument('--scene',choices=('pressure','lever','pistons'),required=True);p.add_argument('--repetition',type=int,required=True);a=p.parse_args();worker(a.directory,a.scene,a.repetition)

if __name__=='__main__':main()
