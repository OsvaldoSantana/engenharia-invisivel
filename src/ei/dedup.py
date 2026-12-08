"""Offline duplicate screening. A flag quarantines; no similarity approves a topic."""
import argparse
import csv
import io
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from .contracts import ROOT, check, repository_text_bytes
from .market import build_report
from .radar import digest, normalize, KEY
from .qa import validate_report

GATE = 'QG-RADAR-DEDUP-SCREEN'
METHODS = ('exact', 'lexical', 'concept')
GRID = (.25, .35, .45, .55, .65, .75, .85)
# Fixed exploratory vocabulary; no learned embeddings or market signals.
ALIASES = {'hydraulic_pressure':'hydrostatic_pressure',
           'pascal_law':'pascal_principle', 'force_amplification':'force_area_ratio',
           'pressure_height':'height_pressure', 'lever_arm':'lever_arm_force',
           'torque_arm':'lever_arm_force', 'archimedes_principle':'buoyancy',
           'displacement_weight':'displaced_water_weight', 'heat_expansion':'thermal_expansion',
           'expansion_restraint':'constrained_expansion', 'refrigeration_cycle':'refrigeration',
           'heat_transfer_work':'cold_to_hot_work', 'induction_heating':'induced_current_heating',
           'foucault_currents':'eddy_currents', 'light_guidance':'guided_light',
           'internal_total_reflection':'total_internal_reflection',
           'frequency_shift':'observed_frequency_shift', 'doppler_shift':'doppler_effect',
           'quartz_oscillator':'frequency_division', 'quartz_frequency':'quartz_ticks'}
FIELDS = ('object', 'phenomenon', 'discovery_key', 'question')


def item(row):
    check(isinstance(row, dict) and all(k in row for k in FIELDS), 'invalid topic')
    check(all(isinstance(row[k], str) and KEY.fullmatch(row[k]) for k in FIELDS[:3]), 'invalid topic keys')
    check(isinstance(row['question'], str) and 5 <= len(row['question']) <= 300 and row['question'].endswith('?') and normalize(row['question']), 'invalid topic question')
    return {k: row[k] for k in FIELDS}


def canonical(row):
    return tuple(row[k] for k in FIELDS[:3])


def grams(text):
    s = ' ' + normalize(text) + ' '
    return {s[i:i+3] for i in range(len(s)-2)}


def jaccard(a, b):
    return len(a & b)/len(a | b) if a or b else 0.0


def scores(a, b):
    a, b = item(a), item(b)
    exact = canonical(a) == canonical(b) or normalize(a['question']) == normalize(b['question'])
    lex = jaccard(grams(a['question']), grams(b['question']))
    ph, ob = (ALIASES.get(a['phenomenon'], a['phenomenon']), ALIASES.get(b['phenomenon'], b['phenomenon'])), a['object'] == b['object']
    dk = (ALIASES.get(a['discovery_key'], a['discovery_key']), ALIASES.get(b['discovery_key'], b['discovery_key']))
    concept = .35*(ph[0] == ph[1]) + .45*(dk[0] == dk[1]) + .05*ob + .15*lex
    return {'exact': float(exact), 'lexical': lex, 'concept': max(float(exact), concept)}


def predictions(pairs, method, threshold):
    return [scores(p['left'], p['right'])[method] >= threshold for p in pairs]


def metrics(pairs, pred):
    c = Counter(('tp' if hit else 'fn') if p['duplicate'] else ('fp' if hit else 'tn') for p, hit in zip(pairs, pred, strict=True))
    tp, fp, fn, tn = (c[k] for k in ('tp','fp','fn','tn'))
    precision = tp/(tp+fp) if tp+fp else None
    recall = tp/(tp+fn) if tp+fn else None
    f1 = 2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, precision=precision, recall=recall, f1=f1)


def benchmark(rows):
    check(isinstance(rows, list) and rows, 'empty benchmark')
    groups, ids, seen, splits = {}, set(), set(), {'dev': [], 'test': []}
    for row in rows:
        check(isinstance(row, dict) and set(row) == {'id','group','split','left','right','duplicate','rationale'}, 'invalid benchmark row')
        check(isinstance(row['id'], str) and row['id'] and row['id'] not in ids, 'duplicate pair id')
        check(isinstance(row['group'], str) and row['group'] and row['split'] in splits and type(row['duplicate']) is bool, 'invalid split or label')
        check(isinstance(row['rationale'], str) and len(row['rationale']) >= 10, 'missing rationale')
        check(all(isinstance(row[k], dict) and set(row[k]) == set(FIELDS) for k in ('left','right')), 'invalid pair sides')
        a,b = item(row['left']), item(row['right'])
        pair = tuple(sorted((tuple(a.values()), tuple(b.values()))))
        check(pair not in seen, 'duplicate benchmark pair')
        check(groups.setdefault(row['group'], row['split']) == row['split'], 'group leakage')
        # Prevent reuse of any literal topic or canonical identity across splits.
        for side in (a,b):
            for key in (('topic', *canonical(side)), ('question', normalize(side['question']))):
                check(groups.setdefault(key, row['split']) == row['split'], 'topic leakage')
        ids.add(row['id']); seen.add(pair); splits[row['split']].append(row)
    check(all({p['duplicate'] for p in part} == {True, False} for part in splits.values()), 'both labels required per split')
    results = {}
    for method in METHODS:
        options = (1.0,) if method == 'exact' else GRID
        dev = [(t, metrics(splits['dev'], predictions(splits['dev'], method, t))) for t in options]
        threshold, fit = max(dev, key=lambda x: (x[1]['f1'] or 0, x[1]['recall'] or 0, x[0]))
        test_pred = predictions(splits['test'], method, threshold)
        results[method] = {'threshold': threshold, 'dev': fit, 'test': metrics(splits['test'], test_pred),
                           'test_errors': [p['id'] for p, hit in zip(splits['test'], test_pred, strict=True) if hit != p['duplicate']]}
    return {'method_results': results, 'split_sizes': {k:len(v) for k,v in splits.items()},
            'label_source': 'author_curated_constructed_pairs', 'independent_validation': False,
            'embedding_benchmark': 'not_run', 'production_calibrated': False}


def screen(candidates, evaluation):
    check(isinstance(candidates, list) and len(candidates) >= 2, 'insufficient candidates')
    ids = [c['candidate_id'] for c in candidates]
    check(all(isinstance(i, str) and i for i in ids) and len(set(ids)) == len(ids), 'duplicate candidate ids')
    for c in candidates: item(c)
    thresholds = {m:evaluation['method_results'][m]['threshold'] for m in METHODS}
    check(thresholds['exact']==1 and all(type(thresholds[m]) in (int,float) and thresholds[m] in GRID for m in METHODS[1:]), 'invalid screening thresholds')
    pairs, holds, examined = [], set(), 0
    for a,b in combinations(sorted(candidates, key=lambda x:x['candidate_id']), 2):
        examined += 1
        s = scores(a,b)
        same_lesson = (a['phenomenon'],a['discovery_key']) == (b['phenomenon'],b['discovery_key'])
        flags = [m for m in METHODS if s[m] >= thresholds[m]]
        if same_lesson: flags.append('same_lesson')
        elif ALIASES.get(a['phenomenon'], a['phenomenon']) == ALIASES.get(b['phenomenon'], b['phenomenon']):
            flags.append('same_phenomenon_distinct_objective')
        if flags:
            holds.update((a['candidate_id'],b['candidate_id']))
            pairs.append({'left':a['candidate_id'],'right':b['candidate_id'],'scores':s,'flags':flags,'disposition':'review_required'})
    total = len(ids)*(len(ids)-1)//2
    artifact = {'catalog_sha256': digest(json.dumps(sorted(candidates,key=lambda c:c['candidate_id']),sort_keys=True,ensure_ascii=False).encode()),
                'candidate_count':len(ids),'pairs_examined':examined,'thresholds':thresholds,'flagged_pairs':pairs,
                'candidate_dispositions':{i:'review_required' if i in holds else 'not_flagged_unreviewed' for i in sorted(ids)},
                'approved_count':0,'automatic_deletions':0}
    sha = digest(json.dumps(artifact,sort_keys=True,ensure_ascii=False).encode())
    flags = {'pair_coverage':examined == total, 'flags_quarantined':all(artifact['candidate_dispositions'][p[k]]=='review_required' for p in pairs for k in ('left','right')), 'no_automatic_approval':artifact['approved_count']==0 and artifact['automatic_deletions']==0}
    qa = {'schema_version':1,'gate_id':GATE,'artifact_sha256':sha,'review_kind':'automated_self_check',
          'criteria':[{'id':k,'result':'pass' if v else 'fail','evidence':'computed by local screening'} for k,v in flags.items()],
          'status':'pass' if all(flags.values()) else 'blocked','release_authorized':False}
    return {'screen':artifact,'screen_sha256':sha,'qa':validate_report(qa,expected_sha256=sha)}


def load_pairs(raw, candidates):
    by_object = {}
    for c in candidates:
        by_object.setdefault(c['object'], []).append(item(c))
    fields = ('id','group','split','anchor','object','phenomenon','discovery_key','question','duplicate','rationale')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t', strict=True)
    check(tuple(reader.fieldnames or ()) == fields, 'invalid benchmark header')
    pairs = []
    for r in reader:
        check(set(r)==set(fields) and all(isinstance(v,str) and v.strip()==v and v for v in r.values()), 'invalid benchmark row')
        anchors = by_object.get(r['anchor'], [])
        check(len(anchors)==1 and r['duplicate'] in ('yes','no'), 'ambiguous anchor or label')
        pairs.append({'id':r['id'],'group':r['group'],'split':r['split'],'left':anchors[0],
                      'right':item(r),'duplicate':r['duplicate']=='yes','rationale':r['rationale']})
    return pairs


def build(as_of, gold_path=ROOT/'research/radar/dedup_pairs.tsv'):
    gold_path=Path(gold_path)
    corpus=build_report(as_of=as_of)
    raw=repository_text_bytes(gold_path)
    evaluation=benchmark(load_pairs(raw,corpus['candidates']))
    return {'schema_version':1,'as_of':as_of,'benchmark_sha256':digest(raw),'benchmark':evaluation,
            **screen(corpus['candidates'],evaluation),'limitations':['Constructed author-labelled pairs, not independent gold labels.', 'No embedding model tested; controlled vocabulary is a heuristic.', 'Flags require editorial review; no flag does not prove originality.']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--as-of',required=True); p.add_argument('--report',type=Path,required=True)
    a=p.parse_args(); r=build(a.as_of)
    a.report.parent.mkdir(parents=True,exist_ok=True)
    with a.report.open('x',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2); f.write('\n')
    print(json.dumps({'benchmark':r['benchmark'],'pairs_examined':r['screen']['pairs_examined'],'flagged':len(r['screen']['flagged_pairs']),'qa':r['qa']['status']},ensure_ascii=False))


if __name__=='__main__': main()
