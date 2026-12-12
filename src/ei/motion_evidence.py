"""Reinspect EI-06.1b local videos against their frozen frame-trace reports."""
import argparse
import math
from pathlib import Path
from .contracts import check, load
from .panel import fingerprint, write_new
from .motion import build
from .render_benchmark import probe_media

FIELDS={'origin','scene_id','plan_sha256','motion_report_sha256','trace_sha256','media','render_encode_seconds','sampled_process_rss_bytes','vtk','python','renderer','font_sha256','independent_visual_review','production_authorized','publication_authorized','evidence_sha256'}


def summarize(directory,trace=None):
    fresh=build()
    if trace is not None:check(fingerprint(trace)==fingerprint(fresh),'motion trace changed')
    directory=Path(directory);a=fresh['artifact'];rows=[]
    for t in a['traces']:
        sid=t['scene_id'];r=load(directory/f'{sid}.json')
        check(isinstance(r,dict) and set(r)==FIELDS,'motion evidence fields')
        check(r['evidence_sha256']==fingerprint({k:v for k,v in r.items() if k!='evidence_sha256'}),'motion evidence hash changed')
        check(r['origin']=='local_vtk_motion' and r['scene_id']==sid and r['plan_sha256']==a['plan_sha256'] and r['motion_report_sha256']==fresh['artifact_sha256'] and r['trace_sha256']==t['trace_sha256'],'motion evidence scope mismatch')
        check(all(r[k] is False for k in ('independent_visual_review','production_authorized','publication_authorized')),'draft evidence only')
        check(type(r['render_encode_seconds']) in (int,float) and math.isfinite(r['render_encode_seconds']) and 0<r['render_encode_seconds']<=3600,'invalid measured time')
        check(type(r['sampled_process_rss_bytes']) is int and r['sampled_process_rss_bytes']>0,'invalid RSS')
        check(all(isinstance(r[k],str) and 0<len(r[k])<=500 for k in ('vtk','python','renderer')),'invalid environment metadata')
        check(isinstance(r['font_sha256'],list) and len(r['font_sha256'])==2 and all(isinstance(x,str) and len(x)==64 and all(c in '0123456789abcdef' for c in x) for x in r['font_sha256']),'invalid font hashes')
        check(fingerprint(probe_media(directory/f'{sid}.mp4'))==fingerprint(r['media']),'video changed')
        rows.append(r)
    check(len({r['media']['sha256'] for r in rows})==3,'duplicate videos')
    result={'version':'EI-MOTION-MEDIA-1','motion_report_sha256':fresh['artifact_sha256'],'plan_sha256':a['plan_sha256'],'clips':rows,'total_frames':sum(r['media']['frames'] for r in rows),
            'total_duration_seconds':sum(r['media']['duration_seconds'] for r in rows),'total_render_encode_seconds':sum(r['render_encode_seconds'] for r in rows),'max_sampled_process_rss_bytes':max(r['sampled_process_rss_bytes'] for r in rows),
            'independent_review':False,'production_authorized':False,'publication_authorized':False,'limitations':'Local decoding and trace/hash checks; no independent evidence of pixel semantics or authenticity of timings.'}
    return dict(result,evidence_sha256=fingerprint(result))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();write_new(a.report,summarize(a.directory))

if __name__=='__main__':main()
