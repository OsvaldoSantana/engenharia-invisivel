"""Render an internal sampled preview from a reconstructed EI-07.1 plan.

Offline provisional eSpeak segment speech is optional; the manifest remains
estimated. No TTS API, no audio quality or word-level synchronization claim.
"""
import argparse
import hashlib
import json
import math
import os
import platform
import shutil
import subprocess
import tempfile
import time
import wave
from pathlib import Path
from .contracts import ROOT, check, load
from .panel import fingerprint, write_new
from .scene_compiler import build, context, preview_sample, PREVIEW_FPS, PREVIEW_SIZE
from .motion import frame as motion_frame
from .motion_worker import Stage
from .render_benchmark import SCENE_HEIGHT, file_sha
from .vtk_bench_worker import _libs, _fonts, _draw_arrow, BG, FG, MUTED, CYAN, AMBER, OFFSET

W,H=PREVIEW_SIZE
RATE=22050
SAMPLES_PER_FRAME=RATE//PREVIEW_FPS
check(RATE%PREVIEW_FPS==0,'sample grid not exact')


def read_pcm(p):
    with wave.open(str(p),'rb') as w:
        check(w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==RATE and w.getcomptype()=='NONE','unexpected PCM format')
        n=w.getnframes();check(0<n<=RATE*120,'invalid scratch speech length');raw=w.readframes(n);check(len(raw)==n*2,'truncated PCM');return raw


def font_set(ImageFont):
    base, hashes = _fonts(ImageFont)
    return {(s,b):ImageFont.truetype(base[26,b].path,s) for s in (13,14,18,21,22,24,28) for b in (False,True)},hashes


def make_scratch_voice(m,path):
    """Generate whole segments offline and fit to nominal slots; never truncate."""
    engine=shutil.which('espeak-ng') or shutil.which('espeak');check(engine is not None,'offline scratch voice engine unavailable')
    version=subprocess.check_output([engine,'--version'],timeout=10).decode('utf-8','replace').strip()[:500]
    evidence=[];pieces=[];cursor=0
    with tempfile.TemporaryDirectory(prefix='ei-preview-voice-') as td:
        for i,sh in enumerate(m['shots']):
            a=Path(td)/f'{i}-raw.wav';b=Path(td)/f'{i}-fit.wav'
            subprocess.run([engine,'-v','pt-br','-s','155','-w',str(a),'--stdin'],input=sh['narration_text'].encode('utf-8'),check=True,timeout=30,capture_output=True)
            raw=read_pcm(a);original=len(raw)//2;slot=(sh['end_frame']-sh['start_frame'])//3*SAMPLES_PER_FRAME
            # Fit entire spoken segment before slot end, leave safety margin.
            target=slot-round(.28*RATE);factor=original/target;check(.65<=factor<=1.55,'scratch speech retime outside bounds')
            subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-i',str(a),'-af',f'atempo={factor:.9f}','-ar',str(RATE),'-ac','1','-c:a','pcm_s16le',str(b)],check=True,timeout=30,capture_output=True)
            fitted=read_pcm(b);n=len(fitted)//2;check(.80*slot<=n<=slot,'scratch voice would truncate or exceed silence bound')
            pieces.append(fitted+b'\x00\x00'*(slot-n));evidence.append({'segment_id':sh['segment_id'],'text_sha256':hashlib.sha256(sh['narration_text'].encode('utf-8')).hexdigest(),'start_sample':cursor,'end_sample':cursor+slot,'source_samples':original,'fitted_samples':n,'silence_pad_samples':slot-n,'atempo':factor});cursor+=slot
    check(cursor==m['preview_frame_count']*SAMPLES_PER_FRAME,'scratch voice timeline mismatch')
    with wave.open(str(path),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(b''.join(pieces))
    check(len(read_pcm(path))//2==cursor,'voice length changed')
    return {'kind':'offline_scratch_voice_not_production','engine':version,'voice':'pt-br','sample_rate':RATE,'samples':cursor,'wave_sha256':file_sha(path),'segments':evidence,'alignment':'segment slots exact; captions remain word-weight estimates, not word aligned'}


def inspect_video(path,frames,audio):
    p=Path(path);check(p.is_file() and not p.is_symlink(),'expected regular preview media')
    d=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,nb_read_frames,duration,sample_rate,channels:format=duration','-of','json',str(p)],timeout=120))
    streams=d['streams'];check(len(streams)==(2 if audio else 1),'preview stream count mismatch');v=streams[0]
    check((v['codec_type'],v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'],int(v['nb_read_frames']))==('video','h264',W,H,'yuv420p','10/1',frames),'preview video contract mismatch')
    expected=frames/PREVIEW_FPS;check(abs(float(d['format']['duration'])-expected)<=.12 and abs(float(v['duration'])-expected)<=.05,'preview duration mismatch')
    if audio:
        a=streams[1];check(a['codec_type']=='audio' and a['codec_name']=='aac' and a['channels']==1 and int(a['sample_rate'])==RATE and abs(float(a['duration'])-expected)<=.12,'preview audio contract mismatch')
    return {'width':W,'height':H,'fps':PREVIEW_FPS,'frames':frames,'duration_seconds':expected,'audio':audio,'codec':'h264','pix_fmt':'yuv420p','audio_codec':'aac' if audio else None,'sha256':file_sha(p),'bytes':p.stat().st_size}


def lines(draw,text,font,max_width,max_lines):
    out=[];cur=''
    for word in text.split():
        nxt=(cur+' '+word).strip()
        if draw.textlength(nxt,font=font)>max_width:
            check(bool(cur),'word exceeds caption width');out.append(cur);cur=word
        else:cur=nxt
    if cur:out.append(cur)
    check(0<len(out)<=max_lines and all(draw.textlength(x,font=font)<=max_width for x in out),'caption exceeds layout');return out


def panel_values(f):
    m=f['measurements'];sid=f['scene_id'];fmt=lambda x,k=2:f'{x:,.{k}f}'.replace(',','_').replace('.',',').replace('_','.')
    if sid=='pressure':return [('Altura',fmt(m['depth_m'])+' m'),('Pressão relativa',fmt(m['pressure_pa']/1000)+' kPa')], 'p = ρ g h'
    if sid=='lever':return [('Braço',fmt(m['lever_arm_m'])+' m'),('Torque',fmt(m['torque_nm'],1)+' N·m')], 'F = 20 N · força perpendicular'
    return [('Força de saída',fmt(m['force2_n'],0)+' N'),('Curso calculado',fmt(m['travel2_m']*1000,1)+' mm')], 'Trabalho ideal: 10 J em cada lado'


def compose(Image,ImageDraw,fonts,m,sh,cue,raw,shot_i,sample_index,scratch):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    # Explicit layout regions; text wrapping is checked, never silently clipped.
    def text(x,y,s,size=25,c=FG,bold=False):
        font=fonts[size,bold];box=d.textbbox((x,y),s,font=font);check(0<=box[0] and box[2]<=W and 0<=box[1] and box[3]<=H,'preview label outside canvas');d.text((x,y),s,font=font,fill=c)
    def wrapped(x,y,s,size,c=FG,bold=False,max_lines=4):
        font=fonts[size,bold];ls=lines(d,s,font,W-2*x,max_lines)
        for j,line in enumerate(ls):text(x,y+j*(size+9),line,size,c,bold)
        return y+len(ls)*(size+9)
    # fonts scaled down from existing fonts to 540px, not the source MP4 overlays.
    text(24,16,'ENGENHARIA INVISÍVEL  /  PRÉVIA INTERNA',14,CYAN,True)
    wrapped(24,42,m['title'],28,FG,True,2);text(24,112,f'CENA {shot_i}/5  ·  '+{'model_intro':'PERGUNTA','compare_states':'COMPARAÇÃO IDEAL','case_hold':'EXEMPLO CALCULADO','text_limit':'EXPLICAÇÃO / LIMITES'}[sh['operation']],14,MUTED,True)
    d.line((24,140,W-24,140),fill=(48,72,88),width=1)
    if raw is not None:
        im.paste(raw[0],(0,158));f=raw[1]
        for dim in f['dimension_lines']:
            a,b=raw[2](dim['from_m']),raw[2](dim['to_m']);d.line((a,b),fill=AMBER,width=3)
        for ar in f['force_arrows']:_draw_arrow(d,raw[2](ar['from_m']),raw[2](ar['to_m']),CYAN,4)
        wrapped(24,146,m['scope_label'],14,MUTED,False,1)
        d.rounded_rectangle((24,657,W-24,755),radius=12,fill=(24,38,51),outline=(48,74,91));values,formula=panel_values(f)
        for x,(label,value) in zip((38,276),values):text(x,665,label,14,MUTED,True);text(x,688,value,24,AMBER if x==38 else CYAN,True)
        text(38,726,formula,14,MUTED)
    else:
        d.rounded_rectangle((24,168,W-24,753),radius=18,fill=(24,38,51),outline=(48,74,91))
        text(48,198,'O QUE O MODELO NÃO PROVA',18,CYAN,True)
        wrapped(48,249,sh['operation_notes'][0],22,FG,True,6)
        # Preserve the underlying scope limits in the scene plan. Show full narration
        # in caption cues, not an invented physical animation.
        y=wrapped(48,445,m['limits'][1] if sh['role']=='discovery' else m['limits'][0],18,MUTED,False,8)
        check(y<740,'limit card overflow')
    d.rounded_rectangle((24,773,W-24,911),radius=13,fill=(9,17,25),outline=(48,74,91))
    y=wrapped(40,784,cue['text'],21,FG,False,4);check(y<=906,'caption crosses reserved region')
    text(24,919,'VOZ SINTÉTICA PROVISÓRIA' if scratch else 'SEM ÁUDIO · TEMPO ESTIMADO',13,CYAN,True)
    text(24,939,'RASCUNHO CIENTÍFICO · NÃO PUBLICAR',13,MUTED,True)
    d.rectangle((24,955,W-24,958),fill=(48,72,88));d.rectangle((24,955,24+int((W-48)*(sample_index+1)/m['preview_frame_count']),958),fill=CYAN)
    return im


def render(output,script_id=None,*,scratch=False):
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation')
    output=Path(output);check(output.is_dir(),'output directory required')
    dest=output/'preview.mp4';rep=output/'preview.json';wav=output/'scratch.wav';partial=output/'preview.partial.mp4';check(not any(x.exists() for x in (dest,rep,wav,partial)),'preview output exists')
    ctx=context();compiler=build(ctx);_,p,t=ctx;plans=compiler['artifact']['plans'];m=next((x for x in plans if x['script_id']==script_id),None) if script_id else plans[0];check(m is not None,'unknown draft')
    vtk,np,psutil,convert,Image,ImageDraw,ImageFont=_libs();fonts,font_hashes=font_set(ImageFont)
    stage=Stage(vtk,p['catalog'],motion_frame(p,m['model_scene_id'],0));stage.win.SetSize(W,495);stage.win.Render();stage.grab.Modified();stage.grab.Update()
    trace=next(x for x in t['artifact']['traces'] if x['scene_id']==m['model_scene_id']);cap=stage.win.ReportCapabilities();renderer=next((x.split(':',1)[-1].strip() for x in cap.splitlines() if 'OpenGL renderer string:' in x),'unknown')
    proc=None;start=time.perf_counter();peak=0;records=[];cache={};last=None;last_image=None;rendered=0
    try:
        voice=make_scratch_voice(m,wav) if scratch else None
        cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(PREVIEW_FPS),'-i','-']
        if voice:cmd+=['-i',str(wav),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','64k']
        else:cmd+=['-an']
        cmd+=['-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',str(partial)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for idx in range(m['preview_frame_count']):
            sh,cue,n=preview_sample(m,idx);key=(sh['shot_id'],n);record={'sample':idx,'target_frame':idx*3,'shot_id':sh['shot_id'],'cue_start_frame':cue['start_frame'],'source_frame':n,'source_frame_sha256':None if n is None else trace['frame_sha256'][n]}
            records.append(record)
            # Only cache one rendered state; no unbounded frame cache. Render on
            # changed model state or shot (including focus). Fixed source camera.
            raw=None
            if n is not None:
                if key!=last:
                    f=motion_frame(p,m['model_scene_id'],n);check(f['frame_sha256']==trace['frame_sha256'][n] and f['camera']==sh['camera'],'motion/camera trace mismatch')
                    stage.update(f)
                    for part in f['instances']:
                        for j,g in enumerate(part['primitives']):
                            _,actor,_=stage.items[part['instance_id'],j];prop=actor.GetProperty();prop.SetAmbient(.48 if part['instance_id'] in sh['focus_instances'] else .25)
                    stage.win.Render();stage.grab.Modified();stage.grab.Update();arr=convert(stage.grab.GetOutput().GetPointData().GetScalars()).reshape(495,W,3)[::-1].copy()
                    def project(xyz):
                        stage.r.SetWorldPoint(*xyz,1);stage.r.WorldToDisplay();x,y,_=stage.r.GetDisplayPoint();return x,158+495-y
                    last_image=(Image.fromarray(arr),f,project);last=key;rendered+=1
                raw=last_image
            im=compose(Image,ImageDraw,fonts,m,sh,cue,raw,m['shots'].index(sh)+1,idx,scratch);proc.stdin.write(im.tobytes());peak=max(peak,psutil.Process().memory_info().rss)
        proc.stdin.close();check(proc.wait(timeout=90)==0,'preview encode failed');elapsed=time.perf_counter()-start
        media=inspect_video(partial,m['preview_frame_count'],scratch);os.link(partial,dest);partial.unlink();check(inspect_video(dest,m['preview_frame_count'],scratch)==media,'preview changed')
        result={'version':'EI-COMPILED-PREVIEW-MEDIA-1','origin':'local_compiled_preview','compiler_sha256':compiler['artifact_sha256'],'manifest_sha256':m['manifest_sha256'],'script_id':m['script_id'],
                'sample_trace_sha256':fingerprint(records),'sample_trace':records,'unique_render_state_transitions':rendered,'media':media,'scratch_voice':voice,'elapsed_seconds':elapsed,'sampled_process_rss_bytes':peak,'font_sha256':font_hashes,'renderer':renderer,'vtk':vtk.vtkVersion.GetVTKVersion(),'python':platform.python_version(),
                'independent_review':False,'scientific_approval':False,'production_authorized':False,'publication_authorized':False}
        write_new(rep,dict(result,evidence_sha256=fingerprint(result)));print(media,round(elapsed,3),rendered)
    finally:
        if proc is not None and proc.poll() is None:proc.kill();proc.wait(timeout=10)
        stage.close()


def verify_media(directory):
    directory=Path(directory);r=load(directory/'preview.json');ctx=context();compiler=build(ctx);m=next((x for x in compiler['artifact']['plans'] if x['script_id']==r['script_id']),None);check(m is not None and r['compiler_sha256']==compiler['artifact_sha256'] and r['manifest_sha256']==m['manifest_sha256'],'media manifest mismatch')
    check(r['evidence_sha256']==fingerprint({k:v for k,v in r.items() if k!='evidence_sha256'}) and all(r[k] is False for k in ('independent_review','scientific_approval','production_authorized','publication_authorized')),'preview evidence tampered or approval asserted')
    t=next(x for x in ctx[2]['artifact']['traces'] if x['scene_id']==m['model_scene_id']);expected=[];rendered=0;last=None
    for i in range(m['preview_frame_count']):
        sh,cue,n=preview_sample(m,i);expected.append({'sample':i,'target_frame':i*3,'shot_id':sh['shot_id'],'cue_start_frame':cue['start_frame'],'source_frame':n,'source_frame_sha256':None if n is None else t['frame_sha256'][n]});key=(sh['shot_id'],n)
        if n is not None and key!=last:rendered+=1;last=key
    check(expected==r['sample_trace'] and fingerprint(expected)==r['sample_trace_sha256'] and rendered==r['unique_render_state_transitions'],'preview sample trace changed')
    voice=r['scratch_voice'];check(r['media']==inspect_video(directory/'preview.mp4',m['preview_frame_count'],voice is not None),'preview video changed')
    if voice is not None:
        check(voice['kind']=='offline_scratch_voice_not_production' and voice['sample_rate']==RATE and voice['samples']==m['preview_frame_count']*SAMPLES_PER_FRAME and voice['wave_sha256']==file_sha(directory/'scratch.wav') and len(read_pcm(directory/'scratch.wav'))//2==voice['samples'],'voice evidence changed')
        check(len(voice['segments'])==len(m['shots']),'voice segment coverage');cursor=0
        for sh,v in zip(m['shots'],voice['segments']):
            slot=(sh['end_frame']-sh['start_frame'])//3*SAMPLES_PER_FRAME
            check(v['segment_id']==sh['segment_id'] and v['text_sha256']==hashlib.sha256(sh['narration_text'].encode('utf-8')).hexdigest() and v['start_sample']==cursor and v['end_sample']==cursor+slot and .80*slot<=v['fitted_samples']<=slot and v['silence_pad_samples']==slot-v['fitted_samples'] and type(v['source_samples']) is int and v['source_samples']>0 and .65<=v['atempo']<=1.55 and math.isclose(v['atempo'],v['source_samples']/(slot-round(.28*RATE)),rel_tol=1e-10),'voice alignment mismatch');cursor+=slot
    check(type(r['sampled_process_rss_bytes']) is int and r['sampled_process_rss_bytes']>0 and type(r['elapsed_seconds']) in (int,float) and math.isfinite(r['elapsed_seconds']) and 0<r['elapsed_seconds']<=3600,'invalid measurements')
    return r


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--directory',type=Path,required=True);a.add_argument('--script-id');a.add_argument('--scratch-voice',action='store_true');a.add_argument('--verify',action='store_true');x=a.parse_args()
    if x.verify:print(verify_media(x.directory)['evidence_sha256'])
    else:render(x.directory,x.script_id,scratch=x.scratch_voice)

if __name__=='__main__':main()
