"""Render verified EI-07.2 plans locally; compare captions/layout/camera per sample.
Provisional segment speech reuses EI-07.1 unchanged. No external services.
"""
import argparse
import hashlib
import json
import math
import os
import platform
import subprocess
import time
from pathlib import Path
from . import visual_director as vd, scene_preview_worker as sw, hydromech as hm
from .contracts import ROOT, check, load
from .panel import fingerprint, write_new
from .motion_worker import Stage
from .hydromech_worker import Stage as HMStage
from .vtk_bench_worker import _libs, _draw_arrow, BG, FG, MUTED, CYAN, AMBER
from .render_benchmark import file_sha

W,H=540,960
VH=vd.VH
TOP=166
CARD=(24,38,51)
OUTLINE=(52,78,94)


def font_set(ImageFont):
    base,hashes=sw.font_set(ImageFont)
    for b in (False,True):
        for s in (15,16,17,19,20,23,25,26,30,34,40):base[s,b]=ImageFont.truetype(base[26,b].path if (26,b) in base else base[28,b].path,s)
    return base,hashes


def fmt(x,n=2):return f'{x:,.{n}f}'.replace(',','_').replace('.',',').replace('_','.')


def metrics(state,sh):
    s=state['measurements'];i=state['state']['inputs'];sid=state['scene_id']
    if sid=='lever':return [('Braço perpendicular',fmt(s['lever_arm_m'])+' m'),('Torque calculado',fmt(s['torque_nm'],1)+' N·m')],'F = 20 N | força perpendicular'
    if sid=='pressure':return [('Desnível vertical',fmt(s['depth_m'])+' m'),('Pressão relativa',fmt(s['pressure_pa']/1000)+' kPa')],'Água parada: p = ρ g h'
    if sh['role']=='context' or sh['role']=='hook':
        return [('Área de saída / entrada',fmt(s['area_ratio'],1)+' ×'),('Força de saída',fmt(s['force2_n'],0)+' N')],'Entrada: 100 N | áreas comparadas'
    if sh['role']=='discovery' or sh['emphasis_index']==1:
        return [('Curso de saída ideal',fmt(s['travel2_m']*1000,1)+' mm'),('Trabalho de saída',fmt(s['work2_j'],1)+' J')],'Entrada: 100 mm | trabalho: 10 J'
    return [('Força de saída',fmt(s['force2_n'],0)+' N'),('Área de saída',fmt(i['area2_m2']*10000,1)+' cm²')],'Entrada: 100 N | área: 1 cm²'


def record(p,m,c,i):
    sh,state,cam,h=vd.sample(p,m,c,i)
    r={'sample':i,'target_frame':i*3,'shot_id':sh['shot_id'],'caption_sha256':fingerprint(sh['caption']),
       'source_frame_sha256':state['frame_sha256'] if state else None,'aux_frame_sha256':h['frame_sha256'] if h else None,'camera':cam}
    return r,sh,state,cam,h


def compose(Image,ImageDraw,fonts,m,p,sh,state,raw,i):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);boxes=[]
    def txt(x,y,s,size=20,color=FG,bold=False,*,region=(18,0,W-18,H),anchor=None):
        font=fonts[size,bold];b=d.textbbox((x,y),s,font=font,anchor=anchor);check(b[0]>=region[0] and b[1]>=region[1] and b[2]<=region[2] and b[3]<=region[3],f'label outside region: {s!r}');d.text((x,y),s,font=font,fill=color,anchor=anchor);boxes.append(tuple(b))
    def wrap(x,y,s,size,color=FG,bold=False,*,right=W-24,bottom=H,max_lines=4,step=None):
        ls=sw.lines(d,s,fonts[size,bold],right-x-4,max_lines);step=step or size+8
        for j,t in enumerate(ls):txt(x,y+j*step,t,size,color,bold,region=(x-3,y,right,bottom))
        return y+len(ls)*step
    def box(x0,y0,x1,y1,accent=False):d.rounded_rectangle((x0,y0,x1,y1),radius=13,fill=CARD,outline=AMBER if accent else OUTLINE,width=2 if accent else 1)
    txt(24,15,'ENGENHARIA INVISÍVEL  /  DIREÇÃO V2',14,CYAN,True)
    wrap(24,40,m['title'],30,FG,True,right=516,bottom=111,max_lines=2)
    txt(24,119,vd.STYLE[sh['role']],15,CYAN,True)
    pos=p['shots'].index(sh)+1;txt(516,119,f'{pos:02}/{len(p["shots"]):02}',15,MUTED,True,anchor='ra')
    d.line((24,146,516,146),fill=OUTLINE,width=1)
    kind=sh['kind']
    if kind in ('motion','recap','hydraulic_context'):
        check(raw is not None,'model image missing');im.paste(raw[0],(0,TOP));d=ImageDraw.Draw(im)
        if state is not None:
            for g in state['dimension_lines']:
                a,b=raw[1](g['from_m']),raw[1](g['to_m']);d.line((a,b),fill=AMBER,width=3)
            for g in state['force_arrows']:_draw_arrow(d,raw[1](g['from_m']),raw[1](g['to_m']),CYAN,4)
            vals,formula=metrics(state,sh)
            wrap(24,613,m['scope_label'],15,MUTED,right=516,bottom=642,max_lines=1)
            for j,(label,val) in enumerate(vals):
                x=24+j*250;box(x,647,x+242,737,sh['emphasis_index']==j);txt(x+12,658,label,14,MUTED,True,region=(x+7,647,x+235,737));txt(x+12,681,val,25,AMBER if sh['emphasis_index']==j else FG,True,region=(x+7,647,x+235,737))
            txt(24,748,formula,14,MUTED)
        else:
            box(24,620,516,768);txt(40,633,'GEOMETRIA ILUSTRATIVA SEPARADA',16,CYAN,True)
            wrap(40,663,'Tubos, conexões e válvula. As linhas indicam caminhos disponíveis, não vazão.',19,FG,right=500,bottom=728,max_lines=3)
            wrap(40,737,'Não representa o macaco nem calcula pressão ou vazão.',14,MUTED,right=500,bottom=767,max_lines=2,step=16)
    elif kind in ('radial_diagram','force_relation'):
        r=p['radial_comparator'];a=r['perpendicular'];b=r['radial'] if kind=='radial_diagram' else r['same_torque_short_arm']
        wrap(24,169,'Mesma distância, outra direção' if kind=='radial_diagram' else 'Mesmo torque, braços diferentes',23,FG,True,right=516,bottom=234,max_lines=2)
        for j,x in enumerate((a,b)):
            y=240+j*220;box(24,y,516,y+204,j==sh['emphasis_index']);inp=x['inputs'];out=x['outputs']['torque_nm'];start=(88,y+104);end=(88+int(325*inp['r_m']/.8),y+104)
            d.line((start,end),fill=(153,174,189),width=8);d.ellipse((start[0]-9,start[1]-9,start[0]+9,start[1]+9),fill=AMBER);d.ellipse((end[0]-6,end[1]-6,end[0]+6,end[1]+6),fill=FG)
            tail=(end[0]-63,end[1]) if inp['angle_deg']==0 else (end[0],end[1]+57)
            _draw_arrow(d,tail,end,CYAN,5)
            txt(42,y+12,f"{fmt(inp['r_m'],2)} m   |   {fmt(inp['force_n'],0)} N   |   {inp['angle_deg']}°",18,MUTED,True,region=(36,y,506,y+204))
            txt(42,y+162,f"Torque = {fmt(out,1)} N·m",24,AMBER if j==sh['emphasis_index'] else FG,True,region=(36,y,506,y+204))
        txt(24,697,'τ = r F sen(θ)  |  setas esquemáticas',17,CYAN,True)
        wrap(24,729,r['scope'],16,MUTED,right=516,bottom=774,max_lines=2,step=19)
    elif kind=='limit':
        box(24,186,516,745);txt(48,207,'O QUE O MODELO NÃO PROVA',19,CYAN,True,region=(40,186,504,745))
        limit=m['limits'][1] if sh['role']=='discovery' else ' '.join(m['limits'])
        wrap(48,268,limit,22,FG,right=492,bottom=716,max_lines=12,step=30)
    else:raise ValueError('unsupported composition')
    box(24,785,516,914)
    wrap(40,797,sh['caption']['text'],21,FG,right=500,bottom=906,max_lines=4,step=29)
    txt(24,923,'VOZ PROVISÓRIA · TEMPO POR SEGMENTO',13,CYAN,True)
    txt(24,941,'RASCUNHO CIENTÍFICO · NÃO PUBLICAR',13,MUTED,True)
    d.rectangle((24,956,516,958),fill=OUTLINE);d.rectangle((24,956,24+int(492*(i+1)/p['preview_frame_count']),958),fill=CYAN)
    # Text labels must not overlap; deliberate card/geometry backgrounds excluded.
    for j,a in enumerate(boxes):
        for b in boxes[j+1:]:check(not (max(a[0],b[0])<min(a[2],b[2]) and max(a[1],b[1])<min(a[3],b[3])),'text overlap')
    return im


def raw_frame(stage,state,cam,sh,convert,Image):
    stage.update(state);camera=stage.r.GetActiveCamera();camera.SetPosition(*cam['position_m']);camera.SetFocalPoint(*cam['target_m']);camera.SetViewUp(0,0,1);camera.SetParallelScale(cam['parallel_scale_m']);stage.r.ResetCameraClippingRange()
    for part in state['instances']:
        for j,_ in enumerate(part['primitives']):
            _,a,_=stage.items[part['instance_id'],j];a.GetProperty().SetAmbient(.48 if part['instance_id'] in sh['focus_instances'] else .25)
    stage.win.Render();stage.grab.Modified();stage.grab.Update();a=convert(stage.grab.GetOutput().GetPointData().GetScalars()).reshape(VH,W,3)[::-1].copy()
    def project(xyz):
        stage.r.SetWorldPoint(*xyz,1);stage.r.WorldToDisplay();x,y,_=stage.r.GetDisplayPoint();check(8<=x<=W-8 and 8<=y<=VH-8,'overlay outside rendered scene');return x,TOP+VH-y
    return Image.fromarray(a),project


def hm_frame(stage,state,convert,Image):
    stage.update(state);stage.win.Render();stage.grab.Modified();stage.grab.Update();a=convert(stage.grab.GetOutput().GetPointData().GetScalars()).reshape(VH,W,3)[::-1].copy();return Image.fromarray(a),None


def contexts():
    c=vd.source_context();r=vd.build(c);return c,r


def find_plan(c,r,sid):
    p=next((p for p in r['artifact']['plans'] if p['script_id']==sid),None);check(p is not None,'unknown director draft')
    m=next(m for m in c['base']['artifact']['plans'] if m['script_id']==sid);return p,m


def check_layouts(c,r):
    # Check every actual caption and each source endpoint used in it. Geometry
    # fit is checked at every sample by vd; final renders recheck text every frame.
    _,_,_,_,Image,ImageDraw,ImageFont=_libs();fonts,_=font_set(ImageFont);n=0
    dummy=Image.new('RGB',(W,VH),BG)
    for p in r['artifact']['plans']:
        m=next(m for m in c['base']['artifact']['plans'] if m['script_id']==p['script_id'])
        for sh in p['shots']:
            for i in (sh['start_frame']//3,sh['end_frame']//3-1):
                _,s,state,cam,h=record(p,m,c,i);raw=(dummy,lambda xyz:(270,TOP+220)) if state or h else None
                compose(Image,ImageDraw,fonts,m,p,s,state,raw,i);n+=1
    return n


def render(directory,sid):
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation');directory=Path(directory);check(directory.is_dir(),'output directory required')
    out=directory/'preview.mp4';part=directory/'preview.partial.mp4';rep=directory/'preview.json';wav=directory/'scratch.wav';check(not any(x.exists() for x in (out,part,rep,wav)),'output exists')
    c,r=contexts();p,m=find_plan(c,r,sid);vtk,np,psutil,convert,Image,ImageDraw,ImageFont=_libs();fonts,hashes=font_set(ImageFont);stage=None;aux=None;proc=None
    start=time.perf_counter();trace=[];peak=0;renders=0;last_key=None;last_raw=None;hm_raw=None
    try:
        stage=Stage(vtk,c['ctx'][1]['catalog'],c['frames'][p['model_scene_id']][0]);stage.win.SetSize(W,VH)
        cap=stage.win.ReportCapabilities();renderer=next((x.split(':',1)[-1].strip() for x in cap.splitlines() if 'OpenGL renderer string:' in x),'unknown')
        voice=sw.make_scratch_voice(m,wav)
        cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','10','-i','-','-i',str(wav),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','64k','-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',str(part)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(p['preview_frame_count']):
            rec,sh,state,cam,h=record(p,m,c,i);trace.append(rec);raw=None
            if state is not None:
                key=(state['frame_sha256'],fingerprint(cam),tuple(sh['focus_instances']))
                if key!=last_key:last_raw=raw_frame(stage,state,cam,sh,convert,Image);last_key=key;renders+=1
                raw=last_raw
            elif h is not None:
                if hm_raw is None:
                    aux=HMStage(vtk,c['hm_plan'],'hydraulic_branch');aux.win.SetSize(W,VH);hm_raw=hm_frame(aux,h,convert,Image);renders+=1
                raw=hm_raw
            im=compose(Image,ImageDraw,fonts,m,p,sh,state,raw,i);proc.stdin.write(im.tobytes());peak=max(peak,psutil.Process().memory_info().rss)
        proc.stdin.close();check(proc.wait(timeout=90)==0,'encode failed');elapsed=time.perf_counter()-start
        media=sw.inspect_video(part,p['preview_frame_count'],True);subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(part),'-f','null','-'],check=True,timeout=90,capture_output=True)
        os.link(part,out);part.unlink();check(sw.inspect_video(out,p['preview_frame_count'],True)==media,'output changed')
        e={'version':'EI-DIRECTOR-MEDIA-1','director_sha256':r['artifact_sha256'],'plan_sha256':p['plan_sha256'],'script_id':sid,'sample_trace_sha256':fingerprint(trace),'sample_trace':trace,
           'media':media,'scratch_voice':voice,'render_state_updates':renders,'elapsed_seconds':elapsed,'sampled_process_rss_bytes':peak,'renderer':renderer,'vtk':vtk.vtkVersion.GetVTKVersion(),'python':platform.python_version(),'font_sha256':hashes,
           'independent_review':False,'scientific_approval':False,'production_authorized':False,'publication_authorized':False}
        write_new(rep,dict(e,evidence_sha256=fingerprint(e)));print(sid,media,round(elapsed,3),renders,flush=True)
    finally:
        if proc is not None and proc.poll() is None:proc.kill();proc.wait(timeout=10)
        if aux is not None:aux.close()
        if stage is not None:stage.close()


def verify_media(directory,c=None,r=None):
    directory=Path(directory);e=load(directory/'preview.json');c,r=contexts() if c is None else (c,r);p,m=find_plan(c,r,e['script_id']);check(e['director_sha256']==r['artifact_sha256'] and e['plan_sha256']==p['plan_sha256'],'media lineage changed')
    check(e['evidence_sha256']==fingerprint({k:v for k,v in e.items() if k!='evidence_sha256'}) and all(e[k] is False for k in ('independent_review','scientific_approval','production_authorized','publication_authorized')),'evidence changed or approval asserted')
    trace=[record(p,m,c,i)[0] for i in range(p['preview_frame_count'])];check(trace==e['sample_trace'] and fingerprint(trace)==e['sample_trace_sha256'],'trace changed')
    check(sw.inspect_video(directory/'preview.mp4',p['preview_frame_count'],True)==e['media'],'media changed');v=e['scratch_voice'];check(v['kind']=='offline_scratch_voice_not_production' and v['sample_rate']==sw.RATE and v['samples']==p['preview_frame_count']*sw.SAMPLES_PER_FRAME and v['wave_sha256']==file_sha(directory/'scratch.wav') and len(sw.read_pcm(directory/'scratch.wav'))//2==v['samples'],'scratch voice changed')
    check(len(v['segments'])==len(m['shots']),'voice segment coverage');cursor=0
    for sh,a in zip(m['shots'],v['segments']):
        slot=(sh['end_frame']-sh['start_frame'])//3*sw.SAMPLES_PER_FRAME
        check(a['segment_id']==sh['segment_id'] and a['text_sha256']==hashlib.sha256(sh['narration_text'].encode()).hexdigest() and a['start_sample']==cursor and a['end_sample']==cursor+slot and .8*slot<=a['fitted_samples']<=slot and a['silence_pad_samples']==slot-a['fitted_samples'] and type(a['source_samples']) is int and a['source_samples']>0 and .65<=a['atempo']<=1.55 and math.isclose(a['atempo'],a['source_samples']/(slot-round(.28*sw.RATE)),rel_tol=1e-10),'voice segment changed');cursor+=slot
    check(type(e['elapsed_seconds']) in (int,float) and math.isfinite(e['elapsed_seconds']) and 0<e['elapsed_seconds']<=3600 and type(e['sampled_process_rss_bytes']) is int and e['sampled_process_rss_bytes']>0,'invalid measurements');return e


def auxiliary_board(directory):
    c,r=contexts();vtk,np,psutil,convert,Image,ImageDraw,ImageFont=_libs();fonts,_=font_set(ImageFont);im=Image.new('RGB',(W,3*520),BG);d=ImageDraw.Draw(im);rows=[]
    for i,a in enumerate(r['artifact']['auxiliary_routes']):
        sid=a['source_scene_id'];stage=HMStage(vtk,c['hm_plan'],sid)
        try:
            stage.win.SetSize(W,VH);f=hm.frame(c['hm_plan'],sid,45);raw,_=hm_frame(stage,f,convert,Image);im.paste(raw,(0,i*520+45));d=ImageDraw.Draw(im);d.text((24,i*520+8),{'hydraulic_branch':'Rede e gaveta — contexto','gear_pair':'Par de engrenagens — rota própria','gear_idler':'Intermediária — rota própria'}[sid],font=fonts[21,True],fill=FG);d.text((24,i*520+488),'Claims HM preliminares · não vinculados ao roteiro de torque',font=fonts[13,False],fill=MUTED);rows.append({'route_id':a['route_id'],'source_frame_sha256':f['frame_sha256'],'frame':45})
        finally:stage.close()
    path=Path(directory)/'auxiliary.png';check(not path.exists(),'output exists');im.save(path);write_new(Path(directory)/'auxiliary.json',{'director_sha256':r['artifact_sha256'],'routes':rows,'image_sha256':file_sha(path),'narrative_authorized':False})


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--directory',type=Path);a.add_argument('--script-id');a.add_argument('--verify',action='store_true');a.add_argument('--layout-check',action='store_true');a.add_argument('--auxiliary-board',action='store_true');x=a.parse_args()
    if x.layout_check:
        c,r=contexts();print('layout checks',check_layouts(c,r))
    elif x.auxiliary_board:auxiliary_board(x.directory)
    elif x.verify:print(verify_media(x.directory)['evidence_sha256'])
    else:render(x.directory,x.script_id)

if __name__=='__main__':main()
