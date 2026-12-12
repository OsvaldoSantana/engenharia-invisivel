"""Reinspect actual local demonstration files; not proof of independent review."""
import argparse
import math
from pathlib import Path
from .contracts import check, load
from .panel import fingerprint, write_new
from .hydromech import build, SCENES
from .render_benchmark import probe_media

FIELDS={'origin','scene_id','plan_sha256','report_sha256','trace_sha256','media','render_encode_seconds','sampled_process_rss_bytes','vtk','python','renderer','font_sha256','independent_review','production_authorized','publication_authorized','evidence_sha256'}


def summarize(directory):
    p=Path(directory);fresh=build();a=fresh['artifact'];rows=[]
    for sid,tr in zip(SCENES,a['traces']):
        r=load(p/f'{sid}.json');check(isinstance(r,dict) and set(r)==FIELDS,'invalid evidence fields')
        check(r['evidence_sha256']==fingerprint({k:v for k,v in r.items() if k!='evidence_sha256'}),'evidence hash mismatch')
        check(r['origin']=='local_vtk_hydromech' and r['scene_id']==sid and r['plan_sha256']==a['plan']['plan_sha256'] and r['report_sha256']==fresh['artifact_sha256'] and r['trace_sha256']==tr['trace_sha256'],'evidence scope mismatch')
        check(all(r[k] is False for k in ('independent_review','production_authorized','publication_authorized')),'no release')
        check(type(r['render_encode_seconds']) in (float,int) and math.isfinite(r['render_encode_seconds']) and 0<r['render_encode_seconds']<=3600,'invalid timing')
        check(type(r['sampled_process_rss_bytes']) is int and r['sampled_process_rss_bytes']>0,'invalid memory sample')
        check(all(isinstance(r[k],str) and 0<len(r[k])<=500 for k in ('vtk','python','renderer')),'environment incomplete')
        check(isinstance(r['font_sha256'],list) and len(r['font_sha256'])==2 and all(isinstance(x,str) and len(x)==64 and all(c in '0123456789abcdef' for c in x) for x in r['font_sha256']),'font hash invalid')
        check(probe_media(p/f'{sid}.mp4')==r['media'],'media changed');rows.append(r)
    check(len({r['media']['sha256'] for r in rows})==3,'duplicate video')
    x={'version':'EI-HYDROMECH-MEDIA-2','report_sha256':fresh['artifact_sha256'],'plan_sha256':a['plan']['plan_sha256'],'clips':rows,'total_frames':sum(r['media']['frames'] for r in rows),'duration_seconds':sum(r['media']['duration_seconds'] for r in rows),'render_encode_seconds':sum(r['render_encode_seconds'] for r in rows),'max_sampled_process_rss_bytes':max(r['sampled_process_rss_bytes'] for r in rows),'independent_review':False,'production_authorized':False,'publication_authorized':False,'limitations':'Actual local video decoding and trace binding; timing and visual fidelity not independently authenticated.'}
    return dict(x,evidence_sha256=fingerprint(x))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',required=True,type=Path);p.add_argument('--report',required=True,type=Path);a=p.parse_args();write_new(a.report,summarize(a.directory))

if __name__=='__main__':main()
