"""EI-08 native 1080x1920 candidate renderer and actual media reinspection.
EI-07.2 geometry/camera samples are retimed to measured speech markers. Output
30 fps with an explicitly disclosed 10 Hz visual update/hold; never upscale a
preview or claim acoustic word alignment or voice quality approval.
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
from . import audiovisual as av, director_worker as dw, visual_director as vd, hydromech as hm
from .contracts import ROOT, check, load, repository_text_bytes
from .panel import fingerprint, write_new
from .motion_worker import Stage
from .hydromech_worker import Stage as HMStage
from .vtk_bench_worker import _libs
from .render_benchmark import file_sha
from .qa import validate_report

W,H=1080,1920
SCALE=2
VH=dw.VH*SCALE
SCENES=('pressure','lever','pistons')
REPLACEMENTS={'ENGENHARIA INVISÍVEL  /  DIREÇÃO V2':'ENGENHARIA INVISÍVEL  /  FULL HD','VOZ PROVISÓRIA · TEMPO POR SEGMENTO':'VOZ PROVISÓRIA · LEGENDAS MEDIDAS'}


def contexts():
    c,r=dw.contexts();check(r['artifact_sha256']==load(ROOT/'research/scenes/director02.json')['director_sha256'],'historic director changed');return c,r


def selection(c,r,scene):
    check(scene in SCENES,'unknown candidate scene');matches=[m for m in c['base']['artifact']['plans'] if m['model_scene_id']==scene and m['strategy_id']=='curiosity'];check(len(matches)==1,'frozen pilot selection changed');return dw.find_plan(c,r,matches[0]['script_id'])


def scaled_coords(x):
    if isinstance(x,(tuple,list)):return tuple(scaled_coords(v) for v in x)
    return x*SCALE


class RasterImage:
    def __init__(self,im):self.im=im
    def paste(self,im,xy):self.im.paste(im,scaled_coords(xy))


class ImageFactory:
    def __init__(self,Image):self.Image=Image
    def new(self,mode,size,color):return RasterImage(self.Image.new(mode,scaled_coords(size),color))


class RasterDraw:
    def __init__(self,draw):self.d=draw
    def textbbox(self,xy,text,**kwargs):return tuple(x/SCALE for x in self.d.textbbox(scaled_coords(xy),REPLACEMENTS.get(text,text),**kwargs))
    def textlength(self,text,**kwargs):return self.d.textlength(REPLACEMENTS.get(text,text),**kwargs)/SCALE
    def text(self,xy,text,**kwargs):return self.d.text(scaled_coords(xy),REPLACEMENTS.get(text,text),**kwargs)
    def line(self,xy,*,fill,width=1):return self.d.line(scaled_coords(xy),fill=fill,width=width*SCALE)
    def polygon(self,xy,*,fill):return self.d.polygon(scaled_coords(xy),fill=fill)
    def rectangle(self,xy,*,fill):return self.d.rectangle(scaled_coords(xy),fill=fill)
    def rounded_rectangle(self,xy,*,radius,fill,outline,width):return self.d.rounded_rectangle(scaled_coords(xy),radius=radius*SCALE,fill=fill,outline=outline,width=width*SCALE)
    def ellipse(self,xy,*,fill):return self.d.ellipse(scaled_coords(xy),fill=fill)


class DrawFactory:
    def __init__(self,ImageDraw):self.ImageDraw=ImageDraw
    def Draw(self,im):return RasterDraw(self.ImageDraw.Draw(im.im))


def fonts_native(ImageFont):
    fs,hashes=dw.font_set(ImageFont);return {(size,b):ImageFont.truetype(font.path,size*SCALE) for (size,b),font in fs.items()},hashes


def trace_mapping(p,m,c,t):
    trace=[];prev=None;max_camera=0.;max_source=0
    for row in av.grid_mapping(t):
        rec,sh,state,cam,h=dw.record(p,m,c,row['nominal_sample']);check(rec['shot_id']==row['shot_id'],'retime crossed source cue')
        if prev and state is not None and prev[1] is not None and sh['parent_shot_id']==prev[0]['parent_shot_id']:
            da=abs(cam['azimuth_offset_deg']-prev[2]['azimuth_offset_deg']);ds=abs(state['frame']-prev[1]['frame']);check(da<=1.5 and ds<=3 and cam['parallel_scale_m']==prev[2]['parallel_scale_m'],'retimed camera/geometry discontinuity');max_camera=max(max_camera,da);max_source=max(max_source,ds)
        prev=(sh,state,cam)
        trace.append(dict(row,frame_end=row['frame_start']+av.STRIDE,source_frame_sha256=rec['source_frame_sha256'],aux_frame_sha256=rec['aux_frame_sha256'],caption_sha256=rec['caption_sha256'],camera=rec['camera']))
    return trace,{'max_camera_step_deg':max_camera,'max_source_state_step':max_source,'visual_grid_fps':av.GRID_FPS,'output_fps':av.FPS,'frames_per_visual_sample':av.STRIDE}


def native_model(stage,state,cam,sh,convert,Image):
    stage.update(state);camera=stage.r.GetActiveCamera();camera.SetPosition(*cam['position_m']);camera.SetFocalPoint(*cam['target_m']);camera.SetViewUp(0,0,1);camera.SetParallelScale(cam['parallel_scale_m']);stage.r.ResetCameraClippingRange()
    for part in state['instances']:
        for j,_ in enumerate(part['primitives']):
            _,actor,_=stage.items[part['instance_id'],j];actor.GetProperty().SetAmbient(.48 if part['instance_id'] in sh['focus_instances'] else .25)
    stage.win.Render();stage.grab.Modified();stage.grab.Update();pixels=convert(stage.grab.GetOutput().GetPointData().GetScalars()).reshape(VH,W,3)[::-1].copy()
    def project(xyz):
        stage.r.SetWorldPoint(*xyz,1);stage.r.WorldToDisplay();x,y,_=stage.r.GetDisplayPoint();check(16<=x<=W-16 and 16<=y<=VH-16,'native overlay cropped');return x/SCALE,dw.TOP+(VH-y)/SCALE
    return Image.fromarray(pixels),project


def native_context(stage,state,convert,Image):
    stage.update(state);stage.win.Render();stage.grab.Modified();stage.grab.Update();pixels=convert(stage.grab.GetOutput().GetPointData().GetScalars()).reshape(VH,W,3)[::-1].copy();return Image.fromarray(pixels),None


def inspect(path,t,*,decode=True):
    path=Path(path);check(path.is_file() and not path.is_symlink(),'regular candidate media required')
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_read_frames,duration,sample_rate,channels,start_time:format=duration','-of','json',str(path)],timeout=180))
    check(len(data['streams'])==2,'candidate stream count');v,a=data['streams'];duration=t['duration_seconds'];check((v['codec_type'],v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'],v['avg_frame_rate'],int(v['nb_read_frames']))==('video','h264',W,H,'yuv420p','30/1','30/1',t['frames']),'candidate video contract')
    check(a['codec_type']=='audio' and a['codec_name']=='aac' and a['channels']==1 and int(a['sample_rate'])==av.RATE,'candidate audio contract')
    check(abs(float(v['start_time']))<=.001 and abs(float(a['start_time']))<=.001 and all(abs(float(x)-duration)<=.05 for x in (v['duration'],a['duration'],data['format']['duration'])),'candidate A/V time mismatch')
    if decode:subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(path),'-f','null','-'],check=True,timeout=180,capture_output=True)
    audio=av.loudness(path);check(-18<=audio['input_i']<=-14 and audio['input_tp']<=av.SOUND['maximum_true_peak_dbtp'],'encoded mix outside bounds')
    return {'width':W,'height':H,'fps':av.FPS,'frames':t['frames'],'duration_seconds':duration,'video_codec':'h264','pix_fmt':'yuv420p','audio_codec':'aac','audio_channels':1,'audio_sample_rate':av.RATE,'encoded_loudness':audio,'sha256':file_sha(path),'bytes':path.stat().st_size}


def decoded_audio_alignment(path,mix_path,t):
    """Check local AAC mux against actual mix around every cue boundary.
    This verifies waveform timing, not intelligibility or phonetic correctness.
    """
    import numpy as np
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-vn','-map','0:a:0','-ac','1','-ar',str(av.RATE),'-f','s16le','-'],timeout=120)
    ref=np.frombuffer(av.read_pcm(mix_path),dtype='<i2').astype(np.float64);dec=np.frombuffer(raw,dtype='<i2').astype(np.float64)
    check(len(ref)==t['samples'] and len(ref)<=len(dec)<=len(ref)+1024,'decoded AAC sample coverage mismatch')
    radius=round(av.RATE*.05);window=round(av.RATE*.35);rows=[]
    for cue in t['cues']:
        # Choose a fixed short window after cue start (far from stream edge).
        start=cue['start_sample']+round(av.RATE*.12);end=start+window
        check(start>=radius and end+radius<=len(ref),'cue alignment window outside audio')
        x=ref[start:end];x=x-x.mean();norm=float(np.dot(x,x));check(norm>1e5,'alignment window has insufficient signal')
        y=dec[start-radius:end+radius];corr=np.correlate(y,x,mode='valid');s=np.r_[0.,np.cumsum(y)];ss=np.r_[0.,np.cumsum(y*y)];energy=ss[window:]-ss[:-window]-(s[window:]-s[:-window])**2/window
        score=corr/np.sqrt(np.maximum(energy*norm,1.));best=int(np.argmax(score));lag=best-radius;quality=float(score[best]);check(quality>=.85 and abs(lag)<=round(av.RATE*.010),'encoded audio drift or waveform mismatch')
        rows.append({'shot_id':cue['shot_id'],'window_start_sample':start,'lag_samples':lag,'correlation':round(quality,6)})
    return {'decoded_samples':len(dec),'expected_samples':len(ref),'aac_tail_samples':len(dec)-len(ref),'checks':len(rows),'max_absolute_lag_samples':max(abs(x['lag_samples']) for x in rows),'min_correlation':min(x['correlation'] for x in rows),'windows':rows,'interpretation':'waveform alignment after mux, not acoustic word timing'}


def render(directory,scene):
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation');d=Path(directory);dst=d/'candidate.mp4';tmp=d/'candidate.partial.mp4';report=d/'candidate.json';check(d.is_dir() and not any(x.exists() for x in (dst,tmp,report)),'output exists or directory missing')
    c,r=contexts();p,m=selection(c,r,scene);a=av.verify_voice(m,p,d);mix=av.verify_mix(d,a);t=a['timeline'];trace,continuity=trace_mapping(p,m,c,t);vtk,np,psutil,convert,Image,ImageDraw,ImageFont=_libs();fs,hashes=fonts_native(ImageFont);factory=ImageFactory(Image);drawer=DrawFactory(ImageDraw);stage=None;aux=None;proc=None;peak=0;updates=0;last_key=None;last_raw=None;aux_raw=None
    start=time.perf_counter()
    try:
        stage=Stage(vtk,c['ctx'][1]['catalog'],c['frames'][p['model_scene_id']][0]);stage.win.SetSize(W,VH);stage.win.SetMultiSamples(2)
        cap=stage.win.ReportCapabilities();renderer=next((x.split(':',1)[-1].strip() for x in cap.splitlines() if 'OpenGL renderer string:' in x),'unknown')
        # All geometry and typography are rasterized at native resolution, then
        # 10Hz verified samples are held over exactly three 30fps output frames.
        cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(av.GRID_FPS),'-i','-','-i',str(d/'mix.wav'),'-map','0:v:0','-map','1:a:0','-vf','fps=30','-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-filter_threads','1','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart',str(tmp)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        display=dict(p,preview_frame_count=len(trace))
        for i,row in enumerate(trace):
            rec,sh,state,cam,h=dw.record(p,m,c,row['nominal_sample']);raw=None
            if state is not None:
                key=(state['frame_sha256'],fingerprint(cam),tuple(sh['focus_instances']))
                if key!=last_key:last_raw=native_model(stage,state,cam,sh,convert,Image);last_key=key;updates+=1
                raw=last_raw
            elif h is not None:
                if aux_raw is None:
                    aux=HMStage(vtk,c['hm_plan'],'hydraulic_branch');aux.win.SetSize(W,VH);aux.win.SetMultiSamples(2);aux_raw=native_context(aux,h,convert,Image);updates+=1
                raw=aux_raw
            im=dw.compose(factory,drawer,fs,m,display,sh,state,raw,i).im;check(im.size==(W,H),'native canvas mismatch');proc.stdin.write(im.tobytes());peak=max(peak,psutil.Process().memory_info().rss)
            if (i+1)%100==0:print(scene,i+1,'/',len(trace),'native samples',flush=True)
        proc.stdin.close();check(proc.wait(timeout=120)==0,'candidate encode failed');elapsed=time.perf_counter()-start
        media=inspect(tmp,t);os.link(tmp,dst);tmp.unlink();check(file_sha(dst)==media['sha256'],'candidate changed during publish to local file')
        e={'version':av.VERSION,'scene':scene,'script_id':m['script_id'],'director_sha256':r['artifact_sha256'],'director_plan_sha256':p['plan_sha256'],'audio_sha256':a['audio_sha256'],'mix_sha256':mix['mix_sha256'],'trace_sha256':fingerprint(trace),'trace':trace,'continuity':continuity,'media':media,'render_state_updates':updates,'native_layout_checks':len(trace),'elapsed_seconds':elapsed,'sampled_process_rss_bytes':peak,'renderer':renderer,'vtk':vtk.vtkVersion.GetVTKVersion(),'python':platform.python_version(),'font_sha256':hashes,'natural_voice_approved':False,'independent_review':False,'scientific_approval':False,'production_authorized':False,'publication_authorized':False}
        write_new(report,dict(e,evidence_sha256=fingerprint(e)));print(scene,media,round(elapsed,3),updates,flush=True)
    finally:
        if proc is not None and proc.poll() is None:proc.kill();proc.wait(timeout=10)
        if aux is not None:aux.close()
        if stage is not None:stage.close()


def verify(directory,scene,c=None,r=None):
    d=Path(directory);c,r=contexts() if c is None else (c,r);p,m=selection(c,r,scene);a=av.verify_voice(m,p,d);mix=av.verify_mix(d,a);t=a['timeline'];e=load(d/'candidate.json');trace,cont=trace_mapping(p,m,c,t)
    check(e['evidence_sha256']==fingerprint({k:v for k,v in e.items() if k!='evidence_sha256'}) and e['version']==av.VERSION and e['scene']==scene and e['script_id']==m['script_id'] and e['director_sha256']==r['artifact_sha256'] and e['director_plan_sha256']==p['plan_sha256'] and e['audio_sha256']==a['audio_sha256'] and e['mix_sha256']==mix['mix_sha256'],'candidate lineage changed')
    check(e['trace']==trace and e['trace_sha256']==fingerprint(trace) and e['continuity']==cont and e['native_layout_checks']==len(trace) and 0<e['render_state_updates']<=len(trace),'candidate trace changed')
    check(all(e[k] is False for k in ('natural_voice_approved','independent_review','scientific_approval','production_authorized','publication_authorized')),'approval asserted')
    check(type(e['elapsed_seconds']) in (float,int) and math.isfinite(e['elapsed_seconds']) and 0<e['elapsed_seconds']<=3600 and type(e['sampled_process_rss_bytes']) is int and e['sampled_process_rss_bytes']>0,'invalid performance evidence')
    check(inspect(d/'candidate.mp4',t)==e['media'],'candidate media changed');return a,mix,e


def bundle(dirs):
    c,r=contexts();check(set(dirs)==set(SCENES),'all three candidates required');rows=[]
    for scene in SCENES:
        a,m,e=verify(dirs[scene],scene,c,r);t=a['timeline'];rows.append({'scene':scene,'script_id':t['script_id'],'duration_seconds':t['duration_seconds'],'frames':t['frames'],'cues':len(t['cues']),'max_caption_mark_snap_ms':t['max_caption_mark_snap_ms'],'audio_sha256':a['audio_sha256'],'mix_sha256':m['mix_sha256'],'evidence_sha256':e['evidence_sha256'],'media':e['media'],'continuity':e['continuity'],'elapsed_seconds':e['elapsed_seconds'],'sampled_process_rss_bytes':e['sampled_process_rss_bytes'],'render_state_updates':e['render_state_updates'],'native_layout_checks':e['native_layout_checks'],'renderer':e['renderer'],'vtk':e['vtk'],'python':e['python'],'decoded_audio_alignment':decoded_audio_alignment(Path(dirs[scene])/'candidate.mp4',Path(dirs[scene])/'mix.wav',t)})
    data={'version':av.VERSION,'director_sha256':r['artifact_sha256'],'voices':av.VOICES,'lexicon':av.LEXICON,'lexicon_status':av.LEXICON_STATUS,'sound_policy':av.SOUND,'candidates':rows,'summary':{'episodes':len(rows),'total_frames':sum(x['frames'] for x in rows),'total_seconds':sum(x['duration_seconds'] for x in rows),'cue_count':sum(x['cues'] for x in rows),'max_caption_mark_snap_ms':max(x['max_caption_mark_snap_ms'] for x in rows),'external_cost_micro_usd':0},'code_sha256':{f:hashlib.sha256(repository_text_bytes(ROOT/f)).hexdigest() for f in ('src/ei/audiovisual.py','src/ei/audiovisual_worker.py')},'natural_voice_approved':False,'scientific_approval':False,'production_authorized':False,'publication_authorized':False}
    h=fingerprint(data);q={'schema_version':1,'gate_id':av.GATE,'artifact_sha256':h,'review_kind':'automated_self_check','criteria':[{'id':k,'result':'pass','evidence':'local measured timing, reconstructed lineage, native candidate and encoded media reinspection; no release'} for k in av.CRITERIA],'status':'pass','release_authorized':False};return {'artifact':data,'artifact_sha256':h,'qa':validate_report(q,expected_sha256=h)}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=('audio','render','verify','bundle','voice-samples'));p.add_argument('--directory',type=Path);p.add_argument('--scene',choices=SCENES);p.add_argument('--report',type=Path);p.add_argument('--root',type=Path);p.add_argument('--voice',choices=sorted(av.VOICES),default=av.DEFAULT);a=p.parse_args()
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation')
    if a.command=='bundle':write_new(a.report,bundle({scene:a.root/f'ei08-{scene}' for scene in SCENES}));print(a.report);return
    if a.command=='voice-samples':
        eng=av.EspeakMarked();rows=[];check(a.directory.is_dir(),'sample directory required')
        try:
            text=['Uma força de vinte newtons produz dezesseis newton-metros no exemplo ideal.','O trabalho é medido em joules, e a pressão em quilopascais.']
            for id in ('ESPEAK-BR-A','ESPEAK-BR-B'):
                pcm,marks,speech,sha,batches=eng.synth(text,id);path=a.directory/(id+'.wav');av.write_pcm(path,pcm);rows.append({'voice_id':id,'text':text,'samples':len(pcm)//2,'batches':batches,'wave_sha256':file_sha(path),'speech_rows':speech,'natural_voice_approved':False})
        finally:eng.close()
        write_new(a.directory/'voices.json',{'voices':rows,'selected_for_candidates':av.DEFAULT,'selection_basis':'implementer provisional preset, no listening panel','default_voice':av.VOICES[av.DEFAULT]});return
    check(a.directory is not None and a.scene is not None,'directory and scene required')
    if a.command=='render':render(a.directory,a.scene)
    elif a.command=='verify':print(verify(a.directory,a.scene)[2]['evidence_sha256'])
    else:
        c,r=contexts();p,m=selection(c,r,a.scene);eng=av.engine_for(a.voice)
        try:report=av.prepare_voice(m,p,a.directory,eng,a.voice)
        finally:eng.close()
        av.mix(a.directory,report);print(report['timeline']['duration_seconds'])

if __name__=='__main__':main()
