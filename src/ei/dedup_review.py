"""EI-02.4b: blind review package and offline score evaluation; never release topics."""
import argparse
import json
import math
import random
from pathlib import Path
from .contracts import ROOT, check, load, repository_text_bytes
from .dedup import benchmark, build, item, load_pairs, metrics
from .market import build_report
from .radar import digest

LABELS = ('equivalent', 'distinct', 'uncertain')

def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode())

def corpus(as_of):
    candidates = build_report(as_of=as_of)['candidates']
    by_id = {c['candidate_id']: c for c in candidates}
    report = build(as_of)
    pairs = load_pairs(repository_text_bytes(ROOT/'research/radar/dedup_pairs.tsv'), candidates)
    # Validate split and pair identity before using any external scores.
    benchmark(pairs)
    flagged = [{'id': f"R{i:02d}", 'left': item(by_id[p['left']]), 'right': item(by_id[p['right']]),
                'candidate_ids': [p['left'], p['right']]} for i,p in enumerate(report['screen']['flagged_pairs'],1)]
    return pairs, flagged, report['screen_sha256']

def review_kit(as_of, seed):
    check(type(seed) is int and 0 <= seed < 2**32, 'invalid seed')
    pairs, flagged, screen_sha = corpus(as_of)
    rows = pairs + flagged
    rng = random.Random(seed)
    rng.shuffle(rows)
    cards, mapping = [], []
    for i,row in enumerate(rows,1):
        left,right = row['left'],row['right']
        if rng.getrandbits(1): left,right = right,left
        blind_id = f'PAIR-{i:03d}'
        # No model score, label, split, candidate id or rationale in the reviewer view.
        cards.append({'pair_id':blind_id, 'left':left, 'right':right})
        mapping.append({'pair_id':blind_id,'source_id':row['id']})
    kit = {'schema_version':1, 'definition':'Same central learning outcome, not merely the same phenomenon.',
           'allowed_labels':list(LABELS),'cards':cards}
    kit_sha = fingerprint(kit)
    return {'kit':kit,'kit_sha256':kit_sha,'private_mapping':{'kit_sha256':kit_sha,'screen_sha256':screen_sha,
            'as_of':as_of,'seed':seed,'mapping':mapping},'release_authorized':False}

def compare_reviews(kit, first, second):
    expected = fingerprint(kit)
    ids = {c['pair_id'] for c in kit['cards']}
    check(len(ids)==len(kit['cards']) and ids, 'invalid kit ids')
    def read_review(r):
        check(isinstance(r,dict) and set(r)=={'kit_sha256','reviewer_id','labels'}, 'invalid review fields')
        check(r['kit_sha256']==expected, 'review for another kit')
        check(isinstance(r['reviewer_id'],str) and 1<=len(r['reviewer_id'])<=80, 'missing reviewer id')
        check(isinstance(r['labels'],dict) and set(r['labels'])==ids, 'incomplete or extra labels')
        check(all(v in LABELS for v in r['labels'].values()), 'invalid label')
        return r['labels']
    a,b=read_review(first),read_review(second)
    check(first['reviewer_id']!=second['reviewer_id'], 'reviewer ids must differ')
    agreed = sum(a[k]==b[k] for k in ids)
    n=len(ids); p=agreed/n
    chance=sum(sum(v==x for v in a.values())*sum(v==x for v in b.values()) for x in LABELS)/n**2
    adjudicate=[k for k in sorted(ids) if a[k]!=b[k] or 'uncertain' in (a[k],b[k])]
    return {'kit_sha256':expected,'pair_count':n,'agreement':p,'cohen_kappa':(p-chance)/(1-chance) if chance<1 else None,
            'adjudication_required':adjudicate,'reviewer_identity_verified':False,'independence_verified':False,
            'release_authorized':False}

def evaluate_scores(pairs, values, thresholds):
    benchmark(pairs)  # validates labels, identity and split leakage
    check(set(values)=={r['id'] for r in pairs}, 'score coverage mismatch')
    check(all(type(v) in (int,float) and math.isfinite(v) and -1<=v<=1 for v in values.values()), 'invalid similarity')
    check(thresholds and all(type(t) in (int,float) and math.isfinite(t) and -1<=t<=1 for t in thresholds), 'invalid thresholds')
    dev=[r for r in pairs if r['split']=='dev']; test=[r for r in pairs if r['split']=='test']
    def result(rows,t): return metrics(rows,[values[r['id']]>=t for r in rows])
    threshold,fit=max(((t,result(dev,t)) for t in thresholds),key=lambda x:(x[1]['f1'] or 0,x[1]['recall'] or 0,x[0]))
    return {'threshold':threshold,'dev':fit,'test':result(test,threshold),
            'test_errors':[r['id'] for r in test if (values[r['id']]>=threshold)!=r['duplicate']],
            'independent_validation':False,'production_calibrated':False,'release_authorized':False}

def tfidf_scores(pairs):
    # Fit vocabulary and IDF exclusively on development questions; no semantic model.
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn import __version__
    dev=sorted({r[k]['question'] for r in pairs if r['split']=='dev' for k in ('left','right')})
    vectorizer=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),lowercase=True,strip_accents='unicode',norm='l2')
    vectorizer.fit(dev)
    a=vectorizer.transform([r['left']['question'] for r in pairs]); b=vectorizer.transform([r['right']['question'] for r in pairs])
    scores={r['id']:float(v) for r,v in zip(pairs,a.multiply(b).sum(axis=1).A1,strict=True)}
    return scores,__version__

def write_new(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as f: json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--as-of',required=True);p.add_argument('--seed',type=int,default=2402)
    p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--tfidf',action='store_true');a=p.parse_args()
    out=a.output_dir;out.mkdir(parents=True,exist_ok=False)
    bundle=review_kit(a.as_of,a.seed);write_new(out/'blind-kit.json',bundle['kit']);write_new(out/'private-mapping.json',bundle['private_mapping'])
    template={'kit_sha256':bundle['kit_sha256'],'reviewer_id':'REPLACE','labels':{c['pair_id']:None for c in bundle['kit']['cards']}}
    write_new(out/'response-template.json',template)
    pairs,flagged,sha=corpus(a.as_of)
    report={'kit_sha256':bundle['kit_sha256'],'screen_sha256':sha,'pair_count':len(bundle['kit']['cards']),
            'independent_reviews_received':0,'embedding_status':'not_run','release_authorized':False}
    if a.tfidf:
        import time
        t=time.perf_counter();scores,version=tfidf_scores(pairs)
        report['tfidf']={**evaluate_scores(pairs,scores,[i/100 for i in range(5,96,5)]),'sklearn_version':version,'wall_seconds':time.perf_counter()-t}
    write_new(out/'status.json',report);print(json.dumps(report,indent=2))

if __name__=='__main__': main()
