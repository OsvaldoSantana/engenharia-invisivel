"""Microbenchmark: procedural hydrostatic-pressure cutaway. No generative imagery.
Run with Python 3 + vtk, Pillow, numpy; ffmpeg and ffprobe on PATH.
This is an explanatory model, not a CFD simulation or a construction design.
"""
import argparse, json, math, os, platform, shutil, statistics, subprocess, time
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy
from PIL import Image, ImageDraw, ImageFont

BG=(13,22,34); FG=(239,246,250); MUTED=(153,177,193); CYAN=(89,214,224); AMBER=(247,188,95)
RHO=1000.0; G=9.81; SENSOR=.50

def pressure(h): return RHO*G*h/1000

def eased(t):
    t=max(0,min(t,1)); return t*t*(3-2*t)

def height(t): return 1.25+2.0*eased((t-.5)/4.0)

def font(size,bold=False):
    name='DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    candidates=[Path('/usr/share/fonts/truetype/dejavu')/name,Path('C:/Windows/Fonts')/('arialbd.ttf' if bold else 'arial.ttf')]
    for p in candidates:
        if p.exists(): return ImageFont.truetype(str(p),size)
    return ImageFont.truetype(name,size)

def actor(renderer,source,color,opacity=1):
    mapper=vtk.vtkPolyDataMapper(); mapper.SetInputConnection(source.GetOutputPort())
    a=vtk.vtkActor(); a.SetMapper(mapper); prop=a.GetProperty(); prop.SetColor(*color);prop.SetOpacity(opacity)
    prop.SetAmbient(.22);prop.SetDiffuse(.76);prop.SetSpecular(.27);prop.SetSpecularPower(25)
    renderer.AddActor(a);return a

def box(renderer,center,lengths,color,opacity=1):
    s=vtk.vtkCubeSource();s.SetCenter(*center);s.SetXLength(lengths[0]);s.SetYLength(lengths[1]);s.SetZLength(lengths[2]);a=actor(renderer,s,color,opacity);return s,a

def sphere(renderer,center,r,color):
    s=vtk.vtkSphereSource();s.SetCenter(*center);s.SetRadius(r);s.SetThetaResolution(32);s.SetPhiResolution(20);return actor(renderer,s,color)

def cylinder(renderer,center,r,h,color,axis='z'):
    s=vtk.vtkCylinderSource();s.SetRadius(r);s.SetHeight(h);s.SetResolution(48);a=actor(renderer,s,color);a.SetPosition(*center)
    if axis=='z':a.RotateX(90)
    elif axis=='x':a.RotateZ(90)
    return a

def build(w,h):
    r=vtk.vtkRenderer();r.SetBackground(*(c/255 for c in BG));r.SetBackground2(.085,.145,.205);r.GradientBackgroundOn()
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(w,h);win.SetMultiSamples(4);win.AddRenderer(r)
    r.AutomaticLightCreationOff()
    for pos, intensity,color in [((3,-5,8),.9,(.89,.97,1)),((-4,2,5),.6,(.35,.69,1)),((0,4,7),.55,(1,.88,.68))]:
        l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.SetPosition(*pos);l.SetFocalPoint(0,0,1.8);l.SetIntensity(intensity);l.SetColor(*color);r.AddLight(l)
    dark=(.23,.34,.43); edge=(.46,.58,.65); interior=(.31,.42,.49); water=(.08,.54,.68); pale=(.22,.77,.83)
    # Stage and cutaway tank. Open front for visibility; tank walls are schematic.
    box(r,(0,0,-.22),(3.7,3.0,.28),(.16,.23,.30));box(r,(0,0,-.05),(2.7,2.0,.20),edge)
    box(r,(0,.92,1.75),(2.7,.13,3.6),interior)
    box(r,(-1.28,0,1.75),(.13,1.84,3.6),dark)
    box(r,(1.28,.49,1.75),(.13,.86,3.6),dark)
    for x in (-1.28,1.28): box(r,(x,0,3.55),(.16,1.98,.11),edge)
    box(r,(0,.92,3.55),(2.7,.16,.11),edge)
    for x in (-1.28,1.28):box(r,(x,-.92,1.75),(.12,.12,3.6),edge)
    # Water volume and thin surface; no CFD or transparency needed for this section view.
    ws,wa=box(r,(0,0,.625),(2.4,1.72,1.25),water)
    ts,ta=box(r,(0,0,1.25),(2.4,1.72,.025),pale)
    wa.GetProperty().SetSpecular(.38);ta.GetProperty().SetSpecular(.8)
    # Sensor at fixed elevation, on visible right of tank front.
    cylinder(r,(1.10,-.91,SENSOR),.15,.12,(.11,.18,.21),axis='y')
    cylinder(r,(1.10,-.99,SENSOR),.115,.06,(.91,.72,.37),axis='y')
    sphere(r,(1.10,-1.035,SENSOR),.045,(.18,.23,.24))
    # A series of shallow wall markers establishes a fixed visual ruler.
    for i in range(1,8):
        z=i*.5;box(r,(-1.37,-.88,z),(.17,.06,.035),edge)
    cam=r.GetActiveCamera();cam.SetPosition(5.1,-8.8,5.0);cam.SetFocalPoint(0,0,1.8);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();cam.SetParallelScale(2.62);r.ResetCameraClippingRange()
    win.Render()
    grab=vtk.vtkWindowToImageFilter();grab.SetInput(win);grab.SetInputBufferTypeToRGB();grab.ReadFrontBufferOff();grab.ShouldRerenderOff()
    return win,r,ws,ts,grab

def project(r,x,y,z,scene_h,offset):
    r.SetWorldPoint(x,y,z,1);r.WorldToDisplay();a,b,_=r.GetDisplayPoint();return (a,offset+scene_h-b)

def compose(win,r,ws,ts,grab,w,h,frame,fps,scene_h,offset,fonts):
    t=frame/fps; level=height(t);depth=level-SENSOR; p=pressure(depth)
    ws.SetCenter(0,0,level/2);ws.SetZLength(level);ts.SetCenter(0,0,level)
    t0=time.perf_counter();win.Render();grab.Modified();grab.Update();raw=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(scene_h,w,3)[::-1].copy();t1=time.perf_counter()
    im=Image.new('RGB',(w,h),BG);im.paste(Image.fromarray(raw),(0,offset));d=ImageDraw.Draw(im)
    S=w/1080; px=lambda v:int(v*S); f=lambda a:fonts[a]
    def tx(x,y,txt,sz,fill=FG,bold=False,anchor=None):d.text((px(x),px(y)),txt,font=f((sz,bold)),fill=fill,anchor=anchor)
    tx(64,70,'ENGENHARIA INVISÍVEL',30,CYAN,True);tx(64,126,'O peso da água',74,FG,True);tx(64,228,'Pressão hidrostática em um tanque aberto',35,MUTED)
    d.line([(px(64),px(299)),(px(1016),px(299))],fill=(46,69,86),width=px(2))
    # Annotate measured depth along a vertical segment projected from the 3D scene.
    a=project(r,1.62,-.96,level,scene_h,offset);b=project(r,1.62,-.96,SENSOR,scene_h,offset); sensor=project(r,1.10,-1.02,SENSOR,scene_h,offset)
    d.line([a,b],fill=AMBER,width=max(2,px(5))); cap=px(18)
    for q in (a,b):d.line([(q[0]-cap,q[1]),(q[0]+cap,q[1])],fill=AMBER,width=max(2,px(4)))
    d.line([b,sensor],fill=AMBER,width=max(1,px(3)))
    for q in [sensor]:d.ellipse((q[0]-px(10),q[1]-px(10),q[0]+px(10),q[1]+px(10)),fill=AMBER)
    label=(min(w-px(105),a[0]+px(70)),(a[1]+b[1])/2)
    d.rounded_rectangle((label[0]-px(55),label[1]-px(29),label[0]+px(55),label[1]+px(29)),radius=px(12),fill=(23,36,48))
    d.text(label,'h',font=f((34,True)),fill=AMBER,anchor='mm')
    # Bottom information strip; quantities are computed, never generated by a model.
    y=1392
    d.rounded_rectangle((px(64),px(y),px(1016),px(1760)),radius=px(24),fill=(23,37,50),outline=(47,73,88),width=px(2))
    tx(105,y+35,'PROFUNDIDADE h',26,MUTED,True);tx(573,y+35,'PRESSÃO MANOMÉTRICA',25,MUTED,True)
    tx(105,y+95,f'{depth:.2f}'.replace('.',',')+' m',65,AMBER,True);tx(573,y+95,f'{p:.1f}'.replace('.',',')+' kPa',65,CYAN,True)
    d.line([(px(105),px(y+200)),(px(975),px(y+200))],fill=(52,75,91),width=px(2))
    tx(105,y+232,'p = ρ g h',48,FG,True);tx(105,y+300,'Água em repouso · pressão relativa à atmosfera',27,MUTED)
    tx(64,1824,'MODELO DIDÁTICO 3D · SEM ESCALA DE PROJETO',23,MUTED,True)
    return im, (t1-t0), (time.perf_counter()-t1)

def main():
    p=argparse.ArgumentParser();p.add_argument('--width',type=int,default=1080);p.add_argument('--fps',type=int,default=30);p.add_argument('--seconds',type=float,default=6);p.add_argument('--out',type=Path,default=Path('pressao.mp4'));p.add_argument('--preview',type=Path);p.add_argument('--metrics',type=Path);args=p.parse_args()
    w=args.width; h=round(w*16/9);scene_h=round(w*1060/1080);offset=round(w*320/1080);n=round(args.seconds*args.fps)
    assert w%2==0 and h%2==0 and n>0
    assert pressure(1)==9.81 and abs(pressure(3)-29.43)<1e-9
    fonts={(s,b):font(max(1,round(s*w/1080)),b) for s in (23,25,26,27,30,34,35,48,65,74) for b in (False,True)}
    start=time.perf_counter();win,r,ws,ts,grab=build(w,scene_h);setup=time.perf_counter()-start
    cap=win.ReportCapabilities();backend=next((x.split(': ',1)[-1] for x in cap.splitlines() if x.startswith('OpenGL renderer string:')),'unknown')
    if args.preview:
        im,_,_=compose(win,r,ws,ts,grab,w,h,round(args.fps*3.0),args.fps,scene_h,offset,fonts);im.save(args.preview);win.Finalize();return
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(args.fps),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(args.out)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE);renders=[];overlays=[];frame_times=[];t0=time.perf_counter()
    try:
        for i in range(n):
            st=time.perf_counter();im,a,b=compose(win,r,ws,ts,grab,w,h,i,args.fps,scene_h,offset,fonts);proc.stdin.write(im.tobytes());renders.append(a);overlays.append(b);frame_times.append(time.perf_counter()-st)
    finally:
        proc.stdin.close();code=proc.wait();win.Finalize()
    if code:raise RuntimeError('ffmpeg failed: '+str(code))
    elapsed=time.perf_counter()-t0
    result={'resolution':[w,h],'scene_resolution':[w,scene_h],'fps':args.fps,'frames':n,'duration_seconds':n/args.fps,'setup_seconds':round(setup,3),'render_encode_seconds':round(elapsed,3),'end_to_end_seconds':round(time.perf_counter()-start,3),'real_time_factor':round(elapsed/(n/args.fps),3),'render_readback_median_ms':round(statistics.median(renders)*1000,2),'compose_median_ms':round(statistics.median(overlays)*1000,2),'frame_pipeline_p95_ms':round(float(np.percentile(frame_times,95))*1000,2),'bytes':args.out.stat().st_size,'renderer':backend,'vtk':vtk.vtkVersion.GetVTKVersion(),'platform':platform.platform(),'generative_image_calls':0,'audio':False,'note':'One simplified cutaway scene, procedural geometry; no character, narration, fluid simulation, scene change or production workload. Render time includes capture/composition/encoding but excludes dependency installation.'}
    print(json.dumps(result,indent=2,ensure_ascii=False));
    if args.metrics:args.metrics.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
if __name__=='__main__':main()
