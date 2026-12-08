"""Schema + semantic checks; foundation only, not production authorization."""
import json
from datetime import datetime, timezone
from pathlib import Path
from math import isfinite
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
class ContractError(ValueError): pass

def load(path):
    # Strict JSON: Python normally accepts NaN/Infinity and repeated keys.
    def pairs(xs):
        d = {}
        for k,v in xs:
            if k in d: raise ContractError(f"duplicate key: {k}")
            d[k] = v
        return d
    def invalid(s): raise ContractError(f"nonfinite JSON constant: {s}")
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=pairs, parse_constant=invalid)

def repository_text_bytes(path):
    """Canonical UTF-8 repository text for cross-platform provenance hashes.

    Only normalize CRLF to LF. Preserve BOM, spaces, encoding and all other
    bytes; never use for media, weights, provider responses or billing evidence.
    Legacy LF identifiers stay unchanged. Reject bare CR rather than silently
    treat another representation as equivalent.
    """
    raw = Path(path).read_bytes().replace(b'\r\n', b'\n')
    check(b'\r' not in raw, 'unsupported bare CR in repository text')
    raw.decode('utf-8')
    return raw

def check(ok, message):
    if not ok: raise ContractError(message)

def _finite(v):
    if isinstance(v,float): check(isfinite(v), 'nonfinite number')
    elif isinstance(v,list):
        for x in v: _finite(x)
    elif isinstance(v,dict):
        for x in v.values(): _finite(x)

def stamp(s): return datetime.fromisoformat(s.replace('Z','+00:00'))

def validate(name, data):
    schemas = {p.stem:p for p in (ROOT/'schemas').glob('*.json')}
    check(name in schemas, f'unknown schema {name}')
    _finite(data)
    schema = load(schemas[name]); Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(data))
    if errors:
        e=errors[0]; raise ContractError(f"{name}:{'/'.join(map(str,e.absolute_path))}: {e.message}")
    d = data
    if name=='scene_manifest':
        cursor=0; ids=set()
        for sh in d['shots']:
            check(sh['start_frame']==cursor and sh['end_frame']>cursor,'scene gap, overlap or empty shot')
            check(sh['scene_id'] not in ids, 'duplicate scene id'); ids.add(sh['scene_id'])
            check(sh['asset_id'] in d['assets'],'asset not declared')
            if sh['action']=='show_measurement':
                check((sh['params']['quantity'],sh['params']['unit']) in {('gauge_pressure','kPa'),('depth','m')}, 'incompatible measurement unit')
            cursor=sh['end_frame']
        check(cursor==d['frame_count'],'frame coverage mismatch')
    if name=='script':
        ids=[x['segment_id'] for x in d['segments']]; check(len(set(ids))==len(ids),'duplicate segment')
        check(d['segments'][0]['role']=='hook' and d['segments'][-1]['role']=='resolution','missing hook or resolution')
        if d['status']=='approved': check(any(x['claim_ids'] for x in d['segments']), 'approved script needs claims')
    if name=='source' and d['verification_status']=='verified': check(d['accessed_at'] is not None, 'verified source requires access timestamp')
    if name=='job':
        check(d['attempt']<=d['max_attempts'],'attempt limit exceeded')
        check((d['status']=='RUNNING') == (d['lease_expires_at'] is not None),'lease must exist only while running')
    if name=='publication':
        if d['status'] in {'PUBLISHED','OBSERVING','EVALUATED'}: check(all(d[x] for x in ['external_id','published_at','media_sha256']),'published state needs external receipt and media hash')
        elif d['status'] in {'DRAFT','SCHEDULED','CANCELLED'}: check(d['external_id'] is None and d['published_at'] is None,'unpublished state cannot carry published receipt')
    if name=='metric_observation':
        if d['status']=='available':
            check(d['value'] is not None and d['collected_at'] is not None,'available observation needs value and timestamp')
            check(d['unit']!='count' or (d['value']>=0 and int(d['value'])==d['value']), 'invalid count')
        else: check(d['value'] is None,'unavailable observation must not have value')
        if d['period_start'] and d['period_end']: check(stamp(d['period_start'])<=stamp(d['period_end']),'reversed period')
        if d['origin']=='platform':
            check(d['approval_id'] is not None or not (set(d['permitted_uses'])-{'authorized_reporting'}),'platform advanced uses require explicit grant')
        if d['origin']=='fixture': check(not d['permitted_uses'],'fixture cannot be used for production learning')
    if name=='policy':
        check(d['episode_budget_centavos']<=d['monthly_budget_centavos'],'episode budget exceeds monthly budget')
        if d['monthly_budget_centavos']>0: check(d['budget_approval_id'] is not None,'positive budget needs approval')
        for enabled,approval in [('external_collection_enabled','collection_approval_id'),('publication_enabled','publication_approval_id')]:
            check(not d[enabled] or d[approval] is not None, f'{enabled} requires approval')
        if d['mode']=='foundation': check(d['monthly_budget_centavos']==0 and not d['external_collection_enabled'] and not d['publication_enabled'] and not d['approved_platform_uses'],'foundation forbids external effects')
    if name=='decision':
        check(d['champion_version']!=d['challenger_version'],'versions must differ')
        check(d['rollback_version']==d['champion_version'],'rollback must reference champion')
        if d['status']=='approved':
            check(bool(d['approval_id'] and d['evidence_ids'] and d['sample_size'] and d['effect_minimum'] is not None and d['estimated_effect'] is not None and d['posterior_probability'] is not None),'promotion requires evidence and approval')
            check(d['effect_minimum']>0 and d['estimated_effect']>=d['effect_minimum'] and d['posterior_probability']>=.95,'promotion evidence below gate')
    return data

def validate_slice(folder):
    """Validate a synthetic reference slice and cross-contract identifiers."""
    folder=Path(folder); records={p.stem:validate(p.stem,load(p)) for p in folder.glob('*.json')}
    required={'source','claim','topic','script','scene_manifest','job','publication','metric_observation','cost_event','decision'}
    check(set(records)==required,'slice missing or extra contracts')
    src,claim,top,script,manifest,job,pub,metric,cost,decision=[records[k] for k in ['source','claim','topic','script','scene_manifest','job','publication','metric_observation','cost_event','decision']]
    check(claim['source_ids']==[src['source_id']],'claim source mismatch')
    check(top['claim_ids']==[claim['claim_id']],'topic claim mismatch')
    check(script['topic_id']==top['topic_id'],'script topic mismatch')
    check(manifest['script_id']==script['script_id'],'manifest script mismatch')
    check(set(manifest['assets'])<=set(top['required_assets']),'undeclared topic asset')
    check(manifest['frame_count']==manifest['fps']*script['target_duration_seconds'],'duration mismatch')
    for seg in script['segments']: check(set(seg['claim_ids'])<=set(top['claim_ids']),'unknown script claim')
    segs={x['segment_id']:x for x in script['segments']}
    for shot in manifest['shots']:
        check(shot['segment_id'] in segs,'unknown segment in shot')
        check(shot['action']==segs[shot['segment_id']]['visual_action'],'shot action differs from segment')
    check(set(segs)=={sh['segment_id'] for sh in manifest['shots']},'unmapped segment')
    check(len({manifest['episode_id'],job['episode_id'],pub['episode_id'],cost['episode_id']})==1,'episode mismatch')
    check(metric['publication_id']==pub['publication_id'],'metric publication mismatch')
    check(all(d['status']=='fixture' for d in (top,script)) and src['verification_status']==claim['verification_status']=='fixture' and manifest['audio_status']=='fixture' and metric['origin']=='fixture','reference slice must remain synthetic')
    return records
