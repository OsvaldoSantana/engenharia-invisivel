"""EI-05.1: offline benchmark protocol, science-bound states and media evidence.

Not a SceneManifest or an approved episode. No model inference, network or release.
Heavy renderer dependencies are imported only by the optional worker.
"""
import argparse
import hashlib
import math
import statistics
import subprocess
from pathlib import Path
from .contracts import ROOT, check, load, repository_text_bytes
from .knowledge import build as knowledge_build, evaluate
from .panel import fingerprint, write_new
from .qa import validate_report

AS_OF = '2026-12-07'
WIDTH, HEIGHT, FPS, FRAMES, WARMUP, REPS = 1080, 1920, 30, 90, 10, 3
SCENE_HEIGHT = 1050
SCENES = (
    ('pressure', 'hydrostatic', 'HYD-LOW', 'HYD-HIGH'),
    ('lever', 'torque', 'TOR-NEAR', 'TOR-FAR'),
    ('pistons', 'hydraulic', 'JAC-EQUAL', 'JAC-GAIN'),
)
GATE = 'QG-RENDER-BENCHMARK-EVIDENCE'


def file_sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def make_plan():
    knowledge = knowledge_build(AS_OF)
    scenes = []
    for sid, model, start, end in SCENES:
        matches = [d for d in knowledge['artifact']['dossiers'] if {start,end} <= {c['case_id'] for c in d['pack']['cases']}]
        check(len(matches)==1, 'missing benchmark science pack')
        d = matches[0]; p = d['pack']; cases = {c['case_id']:c for c in p['cases']}
        a,b = cases[start],cases[end]
        check(a['model_id']==b['model_id']==model, 'model mismatch')
        check(sum(a['inputs'][k]!=b['inputs'][k] for k in a['inputs'])==1,'only one physical variable may change')
        scenes.append({'scene_id':sid,'candidate_id':p['candidate_id'],'pack_sha256':d['pack_sha256'],
            'claim_ids':[c['claim']['claim_id'] for c in p['claims']], 'model_id':model,
            'start_case':a,'end_case':b,'limitations':p['limitations'],
            'interpretation':'comparison of idealized equilibrium/model states, not a time-resolved simulation'})
    jobs = [{'scene_id':scenes[(i+j)%3]['scene_id'],'repetition':i+1} for i in range(REPS) for j in range(3)]
    a = {'version':'EI-RENDER-BENCH-1','knowledge_sha256':knowledge['artifact_sha256'],
         'width':WIDTH,'height':HEIGHT,'scene_height':SCENE_HEIGHT,'fps':FPS,'frames':FRAMES,
         'warmup_frames':WARMUP,'repetitions':REPS,'jobs':jobs,'scenes':scenes,
         'encoder':{'codec':'libx264','preset':'veryfast','crf':20,'threads':2,'pix_fmt':'yuv420p'},
         'implementation_sha256':{k:hashlib.sha256(repository_text_bytes(ROOT/k)).hexdigest() for k in ('src/ei/render_benchmark.py','src/ei/vtk_bench_worker.py','requirements-render.txt')},
         'scope':'offline draft benchmark only','production_authorized':False,'publication_authorized':False}
    return dict(a,plan_sha256=fingerprint(a))


def verify_plan(plan):
    check(fingerprint(plan)==fingerprint(make_plan()),'benchmark plan changed')
    return plan


def state(scene, frame):
    check(type(frame) is int and 0<=frame<FRAMES,'invalid frame')
    # Smooth transition between separate model states, not dynamics or actual motion.
    u = frame/(FRAMES-1); u = u*u*(3-2*u)
    a,b = (scene[k]['inputs'] for k in ('start_case','end_case'))
    inputs = dict(a) if frame==0 else dict(b) if frame==FRAMES-1 else {k:a[k]+(b[k]-a[k])*u for k in a}
    return {'frame':frame,'inputs':inputs,'outputs':evaluate(scene['model_id'],inputs)}


def probe_media(path):
    # No shell expansion, network input or user-defined filter graph.
    import json
    p=Path(path); check(p.is_file() and not p.is_symlink(),'missing regular media file')
    raw=subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries',
        'stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,nb_read_frames:format=duration',
        '-of','json',str(p)],timeout=120)
    d=json.loads(raw); streams=d.get('streams',[])
    check(len(streams)==1,'expected video-only media')
    v=streams[0]
    check(v.get('codec_type')=='video' and v.get('codec_name')=='h264' and v.get('width')==WIDTH and v.get('height')==HEIGHT and v.get('pix_fmt')=='yuv420p' and v.get('r_frame_rate')=='30/1' and v.get('nb_read_frames')==str(FRAMES),'media contract mismatch')
    check(abs(float(d['format']['duration'])-FRAMES/FPS)<1/FPS,'media duration mismatch')
    return {'width':WIDTH,'height':HEIGHT,'fps':FPS,'frames':FRAMES,'duration_seconds':FRAMES/FPS,'codec':'h264','pix_fmt':'yuv420p','audio':False,'bytes':p.stat().st_size,'sha256':file_sha(p)}


def summarize(plan, runs, directory):
    verify_plan(plan)
    check(isinstance(runs,list) and len(runs)==len(plan['jobs']),'incomplete benchmark')
    directory=Path(directory); seen=set(); results=[]
    for expected,row in zip(plan['jobs'],runs):
        check(isinstance(row,dict) and set(row)=={'scene_id','repetition','plan_sha256','backend','environment','timing','peak_sampled_rss_bytes','media','state_trace_sha256'},'unexpected run fields')
        check(type(row['repetition']) is int and all(row[k]==expected[k] for k in expected) and row['plan_sha256']==plan['plan_sha256'],'run order or scope changed')
        sid,rep=row['scene_id'],row['repetition']; check((sid,rep) not in seen,'duplicate run'); seen.add((sid,rep))
        check(row['backend']=='vtk_offscreen','backend not eligible in EI-05.1')
        check(isinstance(row['environment'],dict) and set(row['environment'])=={'python','platform','vtk','pillow','numpy','ffmpeg','renderer','render_window','font_sha256','worker_sha256','available_cpus','cgroup_cpu_max','cgroup_memory_max'},'environment evidence missing')
        check(all(row['environment']==r['environment'] for r in runs[:1]),'mixed environment')
        check(row['environment']['worker_sha256']==plan['implementation_sha256']['src/ei/vtk_bench_worker.py'],'worker code changed')
        check(all(isinstance(v,str) and bool(v.strip()) for k,v in row['environment'].items() if k in ('python','platform','vtk','pillow','numpy','ffmpeg','renderer','render_window')),'missing runtime version or renderer')
        check(isinstance(row['environment']['font_sha256'],list) and len(row['environment']['font_sha256'])==2 and all(isinstance(h,str) and len(h)==64 and all(c in '0123456789abcdef' for c in h) for h in row['environment']['font_sha256']),'invalid font provenance')
        timing=row['timing']; check(set(timing)=={'setup_seconds','warmup_seconds','render_encode_seconds','end_to_end_seconds','frame_pipeline_p95_ms','render_readback_median_ms','compose_median_ms'},'timing fields missing')
        check(all(type(x) in (float,int) and math.isfinite(x) and x>0 for x in timing.values()),'invalid measured time')
        check(timing['end_to_end_seconds']>=timing['render_encode_seconds']+timing['setup_seconds']+timing['warmup_seconds']-.001,'inconsistent timing')
        check(type(row['peak_sampled_rss_bytes']) is int and row['peak_sampled_rss_bytes']>0,'RSS evidence missing')
        scene=next(s for s in plan['scenes'] if s['scene_id']==sid)
        check(row['state_trace_sha256']==fingerprint([state(scene,i) for i in range(FRAMES)]),'science state trace mismatch')
        media=row['media']; check(isinstance(media,dict) and set(media)=={'width','height','fps','frames','duration_seconds','codec','pix_fmt','audio','bytes','sha256'},'media evidence missing')
        check((media['width'],media['height'],media['fps'],media['frames'],media['duration_seconds'],media['codec'],media['pix_fmt'])==(WIDTH,HEIGHT,FPS,FRAMES,FRAMES/FPS,'h264','yuv420p') and media['audio'] is False,'invalid media declaration')
        check(type(media['bytes']) is int and media['bytes']>0 and isinstance(media['sha256'],str) and len(media['sha256'])==64 and all(c in '0123456789abcdef' for c in media['sha256']),'invalid media hash/size')
        check(media==probe_media(directory/f'{sid}-r{rep}.mp4'),'media bytes or metadata changed')
        results.append(row)
    aggregate=[]
    for sid, *_ in SCENES:
        r=[x for x in results if x['scene_id']==sid]
        times=[x['timing']['render_encode_seconds'] for x in r]
        aggregate.append({'scene_id':sid,'repetitions':len(r),'render_encode_seconds_median':statistics.median(times),
            'render_encode_seconds_min':min(times),'render_encode_seconds_max':max(times),
            'end_to_end_seconds_median':statistics.median(x['timing']['end_to_end_seconds'] for x in r),
            'frame_pipeline_p95_ms_median':statistics.median(x['timing']['frame_pipeline_p95_ms'] for x in r),
            'peak_sampled_rss_bytes_max':max(x['peak_sampled_rss_bytes'] for x in r),
            'video_bytes_median':statistics.median(x['media']['bytes'] for x in r)})
    a={'plan':plan,'runs':results,'aggregate':aggregate,'media_reinspected':True,
       'backend_comparison_complete':False,'unmeasured_backends':['three_js','blender_eevee'],
       'independent_visual_review_pending':True,'target_hardware_verified':False,'audio_verified':False,
       'energy_measured':False,'vram_measured':False,'production_authorized':False,'publication_authorized':False,
       'limitations':['Three-second drafts; no extrapolation to a complete short.','Only VTK measured. No backend winner selected.','RSS sampled per frame, includes worker and child processes; not peak VRAM or true high-water mark.','State trace verifies numbers, not rendering fidelity or scientific truth of every pixel.','No independent visual or scientific approval.']}
    sha=fingerprint(a)
    qa={'schema_version':1,'gate_id':GATE,'artifact_sha256':sha,'review_kind':'automated_self_check',
        'criteria':[{'id':k,'result':'pass','evidence':'recomputed from frozen plan and inspected local media'} for k in ('plan_frozen','run_coverage','state_trace','media_reinspection','no_release')],
        'status':'pass','release_authorized':False}
    return {'artifact':a,'artifact_sha256':sha,'qa':validate_report(qa,expected_sha256=sha)}


def verify_report(report, directory):
    a=report['artifact']
    check(fingerprint(report)==fingerprint(summarize(a['plan'],a['runs'],directory)),'benchmark report differs from reinspection')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',type=Path,required=True);a=p.parse_args()
    # Dependency / executable checks and process launch live in optional worker.
    from .vtk_bench_worker import run_benchmark
    run_benchmark(a.directory)


if __name__=='__main__':main()
