"""EI-08: local, measured cue alignment and reproducible draft sound production.
No external calls, arbitrary SSML, cloned voices, approval or publication.
"""
import ctypes as ct
import ctypes.util
import hashlib
import json
import math
import re
import subprocess
import wave
from pathlib import Path
from xml.sax.saxutils import escape
from .contracts import ROOT, check, load, repository_text_bytes
from .panel import fingerprint, write_new
from .render_benchmark import file_sha
from .qa import validate_report

RATE=22050
GRID_FPS=10
FPS=30
SAMPLES=RATE//GRID_FPS
STRIDE=FPS//GRID_FPS
VERSION='EI-AUDIOVISUAL-1'
GATE='QG-AUDIOVISUAL-CANDIDATE'
CRITERIA=('parent_binding','voice_scope','measured_cues','sound_mix','fullhd_media','no_release')
# Two presets of the same formant voice (EI-08 drafts, kept as test fallback) and
# the local neural voice adopted as default in M1 (ADR-019).
PIPER_MODEL_SHA256='75e913eb463db0b6ac7ddf68d3e4c9ac19ace36dc3b710a81039b448352b8ffc'
PIPER_CONFIG_SHA256='6b6801319e5a70aa4d75c63343515f55d1cd671ecd1ac511586bc16216812261'
VOICES={
    'ESPEAK-BR-A':{'engine':'espeak_1_48_15','engine_version':'1.48.15','locale':'pt-BR','name':'brazil','rate':165,'pitch':47,'range':45,'quality':'formant_provisional','available_for_candidate':True},
    'ESPEAK-BR-B':{'engine':'espeak_1_48_15','engine_version':'1.48.15','locale':'pt-BR','name':'brazil','rate':155,'pitch':60,'range':50,'quality':'formant_provisional','available_for_candidate':True},
    'PIPER-FABER':{'engine':'piper-tts','engine_version':'1.9.1','locale':'pt-BR','model':'pt_BR-faber-medium','model_sha256':PIPER_MODEL_SHA256,'config_sha256':PIPER_CONFIG_SHA256,
        'sentence_silence_seconds':.25,'alignment':'piper_phoneme_alignment_word_boundaries','quality':'neural_local','available_for_candidate':True,
        'model_card':'https://huggingface.co/rhasspy/piper-voices/blob/main/pt/pt_BR/faber/medium/MODEL_CARD',
        'license_review':'engine piper-tts GPL-3.0-or-later used as a local tool (audio output not covered); dataset CC0 per model card; fine-tuned from Hi-Fi TTS speaker 92 (CC BY 4.0 dataset, LibriVox public-domain recordings)'}
}
DEFAULT='PIPER-FABER'
# Speech-only spelling aids; visible captions and scientific claims remain exact.
LEXICON={'newton-metros':'niúton-metros','newtons':'niútons','joules':'jáulis'}
LEXICON_STATUS='provisional_spelling_aids_require_listening_review'
SOUND={'version':'EI-SONIC-1','identity_hz':[392,523.25],'transition_hz':523.25,'identity_seconds':.28,'transition_seconds':.12,'maximum_effect_peak':.024,'duck_floor':.35,'target_lufs':-16.,'maximum_true_peak_dbtp':-1.5,'normalization_target_dbtp':-2.0,'music':False,'origin':'original_procedural_sine_envelope'}


def text_sha(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()


def speech_text(text):
    check(isinstance(text,str) and 0<len(text)<=1000 and not any(ord(x)<32 and x not in '\n\t' for x in text),'invalid speech text')
    # Whole-word matching, longest key first; no numbers/units silently changed.
    pat=r'(?<![\w-])(?:'+ '|'.join(map(re.escape,sorted(LEXICON,key=len,reverse=True)))+r')(?![\w-])'
    hits=[]
    def sub(m):
        hits.append({'start':m.start(),'end':m.end(),'original':m.group(),'spoken':LEXICON[m.group()]});return LEXICON[m.group()]
    return re.sub(pat,sub,text),hits


def marked_text(texts):
    check(isinstance(texts,list) and 1<=len(texts)<=12,'invalid cue count')
    rows=[];ssml=['<speak>']
    for i,t in enumerate(texts):
        spoken,hits=speech_text(t);rows.append({'text':t,'spoken_text':spoken,'substitutions':hits})
        ssml.append(f'<mark name="c{i:02d}"/>'+escape(spoken))
    ssml.append('</speak>');return ' '.join(ssml),rows


def groups(texts):
    # Legacy eSpeak may omit MARK immediately after sentence punctuation.
    # Split only at an existing complete-sentence cue boundary; preserve words.
    check(isinstance(texts,list) and 1<=len(texts)<=12,'invalid cue groups')
    a=0;out=[]
    for i,t in enumerate(texts,1):
        if t.rstrip().endswith(('.', '!', '?')) or i==len(texts):
            out.append((a,i));a=i
    return out


def batch_marks(texts,batches):
    ranges=groups(texts);check(len(batches)==len(ranges),'speech batch coverage mismatch')
    offset=0;marks=[];rows=[];hashes=[]
    for (a,b),q in zip(ranges,batches):
        ssml,rr=marked_text(texts[a:b]);check(q['start_cue']==a and q['end_cue']==b and q['ssml_sha256']==text_sha(ssml),'batch markup changed')
        ms=check_marks([(f'c{k:02d}',v) for k,v in enumerate(q['marks_ms'])],b-a,q['samples'])
        marks.extend(offset+(x*RATE+500)//1000 for x in ms);offset+=q['samples'];rows.extend(rr);hashes.append(q['ssml_sha256'])
    check(len(marks)==len(texts) and marks[0]==0 and all(a<b for a,b in zip(marks,marks[1:])) and marks[-1]<offset,'global mark order mismatch')
    return offset,marks,rows,fingerprint(hashes)


class _Id(ct.Union):
    _fields_=[('number',ct.c_int),('name',ct.c_char_p),('string',ct.c_char*8)]


class _Event(ct.Structure):
    _fields_=[('type',ct.c_int),('unique_identifier',ct.c_uint),('text_position',ct.c_int),('length',ct.c_int),('audio_position',ct.c_int),('sample',ct.c_int),('user_data',ct.c_void_p),('id',_Id)]


_Callback=ct.CFUNCTYPE(ct.c_int,ct.POINTER(ct.c_short),ct.c_int,ct.POINTER(_Event))


class EspeakMarked:
    """Synchronous libespeak 1.48.15 API; MARK.audio_position is milliseconds.
    Isolate one engine per worker process. No untrusted library/SSML arguments.
    """
    def __init__(self):
        path=ctypes.util.find_library('espeak');check(path is not None,'local libespeak unavailable')
        l=self.lib=ct.CDLL(path);l.espeak_Info.argtypes=[ct.POINTER(ct.c_char_p)];l.espeak_Info.restype=ct.c_char_p
        self.version=l.espeak_Info(None).decode().split()[0];check(self.version=='1.48.15','unvalidated espeak ABI/version')
        l.espeak_Initialize.argtypes=[ct.c_int,ct.c_int,ct.c_char_p,ct.c_int];l.espeak_Initialize.restype=ct.c_int
        check(l.espeak_Initialize(2,0,None,0x8000)==RATE,'unexpected engine sample rate')
        l.espeak_SetVoiceByName.argtypes=[ct.c_char_p];l.espeak_SetVoiceByName.restype=ct.c_int
        l.espeak_SetParameter.argtypes=[ct.c_int,ct.c_int,ct.c_int];l.espeak_SetParameter.restype=ct.c_int
        l.espeak_SetSynthCallback.argtypes=[_Callback];l.espeak_SetSynthCallback.restype=None
        l.espeak_Synth.argtypes=[ct.c_void_p,ct.c_size_t,ct.c_uint,ct.c_int,ct.c_uint,ct.c_uint,ct.POINTER(ct.c_uint),ct.c_void_p];l.espeak_Synth.restype=ct.c_int
        l.espeak_Synchronize.argtypes=[];l.espeak_Synchronize.restype=ct.c_int;l.espeak_Terminate.argtypes=[];l.espeak_Terminate.restype=ct.c_int
        self.callback=_Callback(self._callback);l.espeak_SetSynthCallback(self.callback)
    def _callback(self,pcm,n,events):
        try:
            check(0<=n<=RATE*2,'unexpected synthesis block')
            if pcm and n:self.chunks.append(ct.string_at(pcm,n*2));self.count+=n
            check(self.count<=RATE*100,'speech exceeds bounded duration')
            for j in range(2048):
                e=events[j]
                if e.type==0:return 0
                if e.type==3:self.marks.append((e.id.name.decode('ascii'),int(e.audio_position)))
            raise ValueError('missing event terminator')
        except Exception:
            self.error=True;return 1
    def _synth_block(self,texts,voice_id='ESPEAK-BR-A'):
        check(voice_id in VOICES and VOICES[voice_id]['available_for_candidate'] is True and VOICES[voice_id]['engine']=='espeak_1_48_15','voice unavailable or not an eSpeak voice')
        v=VOICES[voice_id];ssml,rows=marked_text(texts);l=self.lib
        check(l.espeak_SetVoiceByName(v['name'].encode('ascii'))==0,'requested voice unavailable')
        for param,val in [(1,v['rate']),(2,100),(3,v['pitch']),(4,v['range'])]:check(l.espeak_SetParameter(param,val,0)==0,'voice parameter rejected')
        self.chunks=[];self.marks=[];self.count=0;self.error=False
        buf=ct.create_string_buffer(ssml.encode('utf-8'));uid=ct.c_uint()
        code=l.espeak_Synth(buf,len(buf),0,1,0,1|0x10|0x1000,ct.byref(uid),None)
        check(code==0 and l.espeak_Synchronize()==0 and not self.error,'local marked synthesis failed')
        raw=b''.join(self.chunks);check(len(raw)==2*self.count and self.count>0,'invalid voice bytes')
        marks=check_marks(self.marks,len(rows),self.count);return raw,marks,rows,text_sha(ssml)
    def synth(self,texts,voice_id='ESPEAK-BR-A'):
        pieces=[];batches=[]
        for a,b in groups(texts):
            pcm,marks,rr,sha=self._synth_block(texts[a:b],voice_id)
            pieces.append(pcm);batches.append({'start_cue':a,'end_cue':b,'ssml_sha256':sha,'samples':len(pcm)//2,'marks_ms':marks,'pcm_sha256':hashlib.sha256(pcm).hexdigest()})
        n,marks,rows,sha=batch_marks(texts,batches);raw=b''.join(pieces);check(len(raw)==n*2,'batch length mismatch')
        return raw,marks,rows,sha,batches
    def close(self):self.lib.espeak_Terminate()



def word_starts(alignments,offset):
    """Sample index where each spoken word begins, from Piper phoneme alignment.
    '^'/'$' are sentence markers; ' ' separates words; punctuation stays attached.
    """
    starts=[];cur=offset;new=True
    for a in alignments:
        ph=a.phoneme;n=int(a.num_samples);check(n>=0,'negative phoneme duration')
        if ph==' ':new=True
        elif ph not in ('^','$','_') and new:starts.append(cur);new=False
        cur+=n
    return starts,cur-offset


def aligned_batches(texts,rows,pcm,starts):
    """Cut one continuous synthesis into the sentence batches used by timing().
    Cue k starts at its first word; cue 0 starts at sample 0."""
    total=len(pcm)//2;counts=[len(r['spoken_text'].split()) for r in rows];check(all(counts) and sum(counts)==len(starts),'alignment word count differs from captions')
    marks=[];w=0
    for k,c in enumerate(counts):marks.append(0 if k==0 else starts[w]);w+=c
    check(all(a<b for a,b in zip(marks,marks[1:])) and marks[-1]<total,'aligned cue order invalid')
    batches=[]
    for a,b in groups(texts):
        lo=marks[a];hi=marks[b] if b<len(texts) else total;piece=pcm[2*lo:2*hi];ssml,_=marked_text(texts[a:b])
        batches.append({'start_cue':a,'end_cue':b,'ssml_sha256':text_sha(ssml),'samples':hi-lo,'marks_ms':[((marks[k]-lo)*1000)//RATE for k in range(a,b)],'pcm_sha256':hashlib.sha256(piece).hexdigest()})
    return batches


class PiperAligned:
    """Local neural voice (Piper pt_BR faber medium). Each narration segment is
    synthesized as continuous speech; cue starts come from the engine's phoneme
    alignment at word boundaries. No network access at synthesis time."""
    def __init__(self,model=None):
        import importlib.metadata,os
        from piper_tts import PiperVoice
        path=Path(model or os.environ.get('EI_PIPER_MODEL') or ROOT/'models/piper/pt_BR-faber-medium.onnx')
        check(path.is_file() and file_sha(path)==PIPER_MODEL_SHA256,'Piper model missing or changed (scripts/baixar_voz.py)')
        cfg=Path(str(path)+'.json');check(cfg.is_file() and file_sha(cfg)==PIPER_CONFIG_SHA256,'Piper config missing or changed')
        self.version=importlib.metadata.version('piper-tts');check(self.version==VOICES['PIPER-FABER']['engine_version'],'unvalidated piper-tts version')
        self.voice=PiperVoice.load(path,config_path=cfg,include_alignments=True);check(self.voice.config.sample_rate==RATE,'unexpected Piper sample rate')
        self.silence=b'\0\0'*round(VOICES['PIPER-FABER']['sentence_silence_seconds']*RATE)
    def synth(self,texts,voice_id=DEFAULT):
        check(voice_id=='PIPER-FABER','voice is not a Piper voice')
        _,rows=marked_text(texts);full=' '.join(r['spoken_text'] for r in rows);pieces=[];starts=[];pos=0
        for k,ch in enumerate(self.voice.synthesize(full,include_alignments=True)):
            check(ch.sample_rate==RATE and ch.sample_width==2 and ch.sample_channels==1,'unexpected Piper audio format')
            if k:pieces.append(self.silence);pos+=len(self.silence)//2
            audio=ch.audio_int16_bytes;check(ch.phoneme_alignments,'Piper alignment unavailable');ws,n=word_starts(ch.phoneme_alignments,pos);check(n==len(audio)//2,'alignment does not cover audio')
            starts+=ws;pieces.append(audio);pos+=n;check(pos<=RATE*100,'speech exceeds bounded duration')
        raw=b''.join(pieces);batches=aligned_batches(texts,rows,raw,starts)
        n,marks,rr,sha=batch_marks(texts,batches);check(n*2==len(raw) and rr==rows,'aligned batch coverage mismatch')
        return raw,marks,rr,sha,batches
    def close(self):pass


def engine_for(voice=DEFAULT):
    check(voice in VOICES and VOICES[voice]['available_for_candidate'] is True,'voice unavailable')
    return PiperAligned() if VOICES[voice]['engine']=='piper-tts' else EspeakMarked()

def check_marks(events,n,samples):
    check(type(samples) is int and 0<samples<=RATE*100 and 1<=n<=12,'invalid speech duration')
    check(events==[(f'c{i:02d}',x[1]) for i,x in enumerate(events)] and len(events)==n,'missing, duplicate or unordered mark')
    ms=[x[1] for x in events];check(all(type(x) is int and x>=0 for x in ms) and ms[0]==0 and all(a<b for a,b in zip(ms,ms[1:])) and ms[-1]*RATE<samples*1000,'invalid mark time')
    return ms


def timing(m,p,segments):
    """Construct exact frame coverage from measured MARK events + PCM lengths.
    No word-duration guesses and no loss or stretching of speech samples.
    """
    check(len(segments)==len(m['shots'])==5 and p['parent_manifest_sha256']==m['manifest_sha256'],'parent segment binding')
    cursor=0;rows=[];intervals=[];i=0;max_error=0.
    for src,a in zip(m['shots'],segments):
        texts=[x['text'] for x in src['captions']];check(' '.join(texts)==' '.join(src['narration_text'].split()),'source caption words differ')
        check(a['segment_id']==src['segment_id'] and a['text_sha256']==text_sha(src['narration_text']),'speech source mismatch')
        samples,marks,rr,sha=batch_marks(texts,a['batches']);check(a['speech_rows']==rr and a['ssml_sha256']==sha and a['samples']==samples and a['marks_samples']==marks,'speech normalization or batch timings changed')
        # Ceil the segment end; the only padding is silence after a complete segment.
        slots=(samples+SAMPLES-1)//SAMPLES;ends=[(x+SAMPLES//2)//SAMPLES for x in marks]+[slots]
        check(all(b-a>=10 for a,b in zip(ends,ends[1:])),'cue too short or collapsed')
        start=cursor;end=cursor+slots;intervals.append({'segment_id':src['segment_id'],'start_sample':start*SAMPLES,'end_sample':end*SAMPLES,'speech_samples':samples,'pad_samples':slots*SAMPLES-samples})
        for j,t in enumerate(texts):
            sh=p['shots'][i];check(sh['parent_shot_id']==src['shot_id'] and sh['caption']==src['captions'][j],'director cue mismatch')
            err=abs(ends[j]*SAMPLES-marks[j])*1000/RATE;max_error=max(max_error,err);check(err<=50,'caption snap outside grid tolerance')
            rows.append({'shot_id':sh['shot_id'],'segment_id':src['segment_id'],'text':t,'claim_ids':sh['claim_ids'],'start_sample':(start+ends[j])*SAMPLES,'end_sample':(start+ends[j+1])*SAMPLES,'start_frame':(start+ends[j])*STRIDE,'end_frame':(start+ends[j+1])*STRIDE,'mark_sample':marks[j],'nominal_start_frame':sh['start_frame'],'nominal_end_frame':sh['end_frame']});i+=1
        cursor=end
    check(i==len(p['shots']) and 45*GRID_FPS<=cursor<=90*GRID_FPS,'candidate duration outside 45-90 seconds')
    check(rows[0]['start_frame']==0 and rows[-1]['end_frame']==cursor*STRIDE and all(a['end_frame']==b['start_frame'] for a,b in zip(rows,rows[1:])),'timeline gap or overlap')
    return {'version':VERSION,'script_id':m['script_id'],'director_plan_sha256':p['plan_sha256'],'sample_rate':RATE,'visual_update_fps':GRID_FPS,'fps':FPS,'width':1080,'height':1920,'frames':cursor*STRIDE,'samples':cursor*SAMPLES,'duration_seconds':cursor/GRID_FPS,'segments':intervals,'cues':rows,'max_caption_mark_snap_ms':max_error,'alignment':'measured_engine_mark_to_cue_grid_not_acoustic_word_alignment','scientific_approval':False,'production_authorized':False,'publication_authorized':False}


def sample_index(row,i):
    start=row['start_frame']//STRIDE;end=row['end_frame']//STRIDE;ns=row['nominal_start_frame']//STRIDE;ne=row['nominal_end_frame']//STRIDE
    check(type(i) is int and start<=i<end and ne>ns and end>start,'sample outside cue')
    # Preserve exact source cue and endpoints even when measured duration differs.
    return ns+((i-start)*(ne-ns-1)+(end-start-1)//2)//max(1,end-start-1)


def grid_mapping(t):
    out=[]
    for row in t['cues']:
        for i in range(row['start_frame']//STRIDE,row['end_frame']//STRIDE):out.append({'sample':i,'frame_start':i*STRIDE,'shot_id':row['shot_id'],'nominal_sample':sample_index(row,i)})
    check(len(out)*STRIDE==t['frames'] and all(x['sample']==i for i,x in enumerate(out)),'retimed coverage invalid')
    return out


def write_pcm(path,pcm):
    path=Path(path);check(not path.exists() and len(pcm)%2==0 and 0<len(pcm)<=RATE*200,'invalid or existing PCM')
    with path.open('xb') as f:
        with wave.open(f,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(pcm)


def read_pcm(path):
    with wave.open(str(path),'rb') as w:
        n=w.getnframes();check((w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getcomptype())==(1,2,RATE,'NONE') and 0<n<=RATE*100,'PCM contract mismatch');data=w.readframes(n);check(len(data)==2*n,'truncated PCM');return data


def srt(t):
    def stamp(f):
        ms=(f*1000+FPS//2)//FPS;s,ms=divmod(ms,1000);h,s=divmod(s,3600);m,s=divmod(s,60);return f'{h:02}:{m:02}:{s:02},{ms:03}'
    return ''.join(f'{i}\n{stamp(row["start_frame"])} --> {stamp(row["end_frame"])}\n{row["text"]}\n\n' for i,row in enumerate(t['cues'],1))


def write_text_new(path,text):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f:f.write(text)


def prepare_voice(m,p,directory,engine,voice=DEFAULT):
    directory=Path(directory);segments=[];parts=[]
    check(voice in VOICES and engine.version==VOICES[voice]['engine_version'],'engine does not match voice profile')
    check(directory.is_dir() and not any((directory/x).exists() for x in ('voice.wav','captions.srt','audio_plan.json')),'audio output exists')
    for sh in m['shots']:
        raw,marks,rr,ssml_sha,batches=engine.synth([c['text'] for c in sh['captions']],voice);n=len(raw)//2
        segments.append({'segment_id':sh['segment_id'],'text_sha256':text_sha(sh['narration_text']),'ssml_sha256':ssml_sha,'speech_rows':rr,'samples':n,'marks_samples':marks,'batches':batches,'pcm_sha256':hashlib.sha256(raw).hexdigest()});parts.append(raw+b'\0\0'*((-n)%SAMPLES))
    t=timing(m,p,segments);pcm=b''.join(parts);check(len(pcm)==2*t['samples'],'speech length mismatch');write_pcm(directory/'voice.wav',pcm);write_text_new(directory/'captions.srt',srt(t))
    report={'voice_id':voice,'voice_profile':VOICES[voice],'engine_version':engine.version,'lexicon_status':LEXICON_STATUS,'segments':segments,'timeline':t,'voice_sha256':file_sha(directory/'voice.wav'),'srt_sha256':file_sha(directory/'captions.srt'),'natural_voice_approved':False,'pronunciation_approved':False}
    write_new(directory/'audio_plan.json',dict(report,audio_sha256=fingerprint(report)));return dict(report,audio_sha256=fingerprint(report))


def verify_voice(m,p,directory):
    d=Path(directory);a=load(d/'audio_plan.json');check(a['audio_sha256']==fingerprint({k:v for k,v in a.items() if k!='audio_sha256'}),'audio report changed')
    check(a['voice_id'] in VOICES and VOICES[a['voice_id']]['available_for_candidate'] is True and a['voice_profile']==VOICES[a['voice_id']] and a['engine_version']==VOICES[a['voice_id']]['engine_version'] and a['natural_voice_approved'] is False and a['pronunciation_approved'] is False and a['lexicon_status']==LEXICON_STATUS,'voice profile changed or promoted')
    t=timing(m,p,a['segments']);check(t==a['timeline'] and a['voice_sha256']==file_sha(d/'voice.wav') and a['srt_sha256']==file_sha(d/'captions.srt') and (d/'captions.srt').read_text(encoding='utf-8')==srt(t),'audio lineage or captions changed')
    pcm=read_pcm(d/'voice.wav');check(len(pcm)==2*t['samples'],'audio sample count differs')
    for x,seg in zip(t['segments'],a['segments']):
        j=x['start_sample']*2;k=j+seg['samples']*2;check(hashlib.sha256(pcm[j:k]).hexdigest()==seg['pcm_sha256'] and not any(pcm[k:x['end_sample']*2]),'speech or padding changed')
        for batch in seg['batches']:
            end=j+batch['samples']*2;check(hashlib.sha256(pcm[j:end]).hexdigest()==batch['pcm_sha256'],'batch audio changed');j=end
        check(j==k,'batch coverage changed')
    return a


def loudness(path):
    # Measured integrated loudness and true peak; no estimates from sample peaks.
    r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',str(path),'-af','loudnorm=I=-16:TP=-2.0:LRA=11:print_format=json','-f','null','-'],capture_output=True,timeout=90,check=True,text=True)
    matches=re.findall(r'\{[^{}]*"input_i"[^{}]*\}',r.stderr,re.S);check(len(matches)==1,'loudness output unavailable');o=json.loads(matches[0]);v={k:float(o[k]) for k in ('input_i','input_tp','input_lra','input_thresh','target_offset')};check(all(math.isfinite(x) for x in v.values()),'invalid loudness');return v


def sound_track(t,voice):
    import numpy as np
    check(len(voice)==t['samples'],'sound/voice length mismatch');y=np.zeros(len(voice),dtype=np.float64);events=[]
    for k,s in enumerate(t['segments']):
        start=s['start_sample'];duration=SOUND['identity_seconds'] if k==0 else SOUND['transition_seconds'];n=round(duration*RATE);x=np.arange(n)/RATE
        env=np.sin(np.pi*np.arange(n)/max(1,n-1))**2
        hz=SOUND['identity_hz'] if k==0 else [SOUND['transition_hz']];tone=sum(np.sin(2*np.pi*f*x) for f in hz)/len(hz);end=min(start+n,len(y));n=end-start
        # Local peak-following ducking; do not modify speech timing.
        gain=np.clip(1-2.5*np.abs(voice[start:end]),SOUND['duck_floor'],1.0)
        y[start:end]+=SOUND['maximum_effect_peak']*env[:n]*tone[:n]*gain
        events.append({'start_sample':start,'end_sample':end,'kind':'identity' if k==0 else 'transition','frequencies_hz':hz})
    check(float(np.max(np.abs(y)))<=SOUND['maximum_effect_peak']+1e-9,'effect peak exceeds policy');return y,events


def mix(directory,a):
    import numpy as np
    d=Path(directory);t=a['timeline'];pcm=read_pcm(d/'voice.wav');voice=np.frombuffer(pcm,dtype='<i2').astype(np.float64)/32768
    fx,events=sound_track(t,voice);write_pcm(d/'effects.wav',np.rint(fx*32767).astype('<i2').tobytes());raw=voice+fx
    check(np.max(np.abs(raw))<1,'unmixed peak clipping');write_pcm(d/'premix.wav',np.rint(raw*32767).astype('<i2').tobytes())
    measured=loudness(d/'premix.wav');# Use measured two-pass normalization, then verify duration and final levels.
    filt='loudnorm=I=-16:TP=-2.0:LRA=11:'+':'.join(f'{k}={measured[v]}' for k,v in [('measured_I','input_i'),('measured_TP','input_tp'),('measured_LRA','input_lra'),('measured_thresh','input_thresh'),('offset','target_offset')])+':linear=true'
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-i',str(d/'premix.wav'),'-af',filt,'-ar',str(RATE),'-ac','1','-c:a','pcm_s16le',str(d/'mix.wav')],check=True,capture_output=True,timeout=90)
    check(len(read_pcm(d/'mix.wav'))==len(pcm),'mix changed timeline length');final=loudness(d/'mix.wav');check(-18<=final['input_i']<=-14 and final['input_tp']<=SOUND['maximum_true_peak_dbtp'],'mix outside loudness/true peak limits')
    e={'version':SOUND['version'],'policy':SOUND,'audio_sha256':a['audio_sha256'],'events':events,'premix_measurement':measured,'mix_measurement':final,'samples':t['samples'],'files':{x:file_sha(d/x) for x in ('effects.wav','premix.wav','mix.wav')},'original_effects':True,'external_cost_micro_usd':0,'production_authorized':False}
    write_new(d/'mix.json',dict(e,mix_sha256=fingerprint(e)));return dict(e,mix_sha256=fingerprint(e))


def verify_mix(directory,a):
    import numpy as np
    d=Path(directory);m=load(d/'mix.json');check(m['mix_sha256']==fingerprint({k:v for k,v in m.items() if k!='mix_sha256'}) and m['policy']==SOUND and m['audio_sha256']==a['audio_sha256'] and m['samples']==a['timeline']['samples'] and m['production_authorized'] is False and m['external_cost_micro_usd']==0 and m['original_effects'] is True,'mix evidence changed')
    check(set(m['files'])=={'effects.wav','premix.wav','mix.wav'} and all(file_sha(d/x)==h and len(read_pcm(d/x))==2*m['samples'] for x,h in m['files'].items()),'mix files changed')
    voice=np.frombuffer(read_pcm(d/'voice.wav'),dtype='<i2').astype(np.float64)/32768;fx,events=sound_track(a['timeline'],voice);check(events==m['events'] and read_pcm(d/'effects.wav')==np.rint(fx*32767).astype('<i2').tobytes() and read_pcm(d/'premix.wav')==np.rint((voice+fx)*32767).astype('<i2').tobytes(),'effect/premix not reproducible')
    check(loudness(d/'premix.wav')==m['premix_measurement'] and loudness(d/'mix.wav')==m['mix_measurement'],'loudness evidence changed');v=m['mix_measurement'];check(-18<=v['input_i']<=-14 and v['input_tp']<=SOUND['maximum_true_peak_dbtp'],'mix gate failed');return m
