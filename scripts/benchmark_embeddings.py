"""Optional CPU-only E5 benchmark. Requires approved, hash-verified local model files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
import threading
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from ei.contracts import check, load
from ei.dedup_review import corpus, evaluate_scores, write_new, fingerprint

MODEL='intfloat/multilingual-e5-small'

def file_hash(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def validate_snapshot(folder, manifest):
    folder=Path(folder)
    check(folder.is_dir() and not folder.is_symlink(), 'invalid local model directory')
    check(isinstance(manifest,dict) and set(manifest)=={'model_id','revision','files'}, 'invalid manifest')
    check(manifest['model_id']==MODEL and isinstance(manifest['revision'],str) and re.fullmatch(r'[0-9a-f]{40}',manifest['revision']), 'wrong model or unpinned revision')
    files=manifest['files'];check(isinstance(files,dict) and files, 'missing files')
    # Permit only flat inert config/tokenizer files and safetensors, no Python or pickle.
    for name,sha in files.items():
        check(isinstance(name,str) and re.fullmatch(r'[A-Za-z0-9_.-]+\.(json|safetensors|model|txt)',name) and not name.startswith('.'), 'unsafe model filename')
        check(isinstance(sha,str) and re.fullmatch(r'[0-9a-f]{64}',sha), 'invalid file hash')
    check({'config.json','tokenizer_config.json','model.safetensors'}<=set(files), 'required model files missing')
    check('tokenizer.json' in files or 'sentencepiece.bpe.model' in files, 'missing tokenizer')
    actual={p.name for p in folder.iterdir()}
    check(actual==set(files), 'snapshot file set mismatch')
    for name,sha in files.items():
        p=folder/name;check(p.is_file() and not p.is_symlink() and file_hash(p)==sha, 'snapshot hash mismatch: '+name)
    return fingerprint(manifest)

def run(folder, manifest, as_of, batch_size=8):
    snapshot_hash=validate_snapshot(folder,manifest)
    check(type(batch_size) is int and 1<=batch_size<=32,'invalid batch size')
    # Force local access before importing optional libraries.
    os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1'
    import torch
    import transformers
    import psutil
    from transformers import AutoTokenizer, AutoModel
    pairs,flagged,screen_sha=corpus(as_of)
    questions=sorted({r[k]['question'] for r in pairs+flagged for k in ('left','right')})
    process=psutil.Process();rss0=process.memory_info().rss;peak=[rss0];stop=threading.Event()
    def sample():
        while not stop.wait(.02): peak[0]=max(peak[0],process.memory_info().rss)
    worker=threading.Thread(target=sample,daemon=True);worker.start()
    start=time.perf_counter()
    try:
        torch.set_num_threads(min(4,os.cpu_count() or 1))
        tokenizer=AutoTokenizer.from_pretrained(str(folder),local_files_only=True,trust_remote_code=False)
        model=AutoModel.from_pretrained(str(folder),local_files_only=True,trust_remote_code=False,use_safetensors=True).to('cpu').eval()
        loaded=time.perf_counter();vectors={}
        with torch.inference_mode():
            for i in range(0,len(questions),batch_size):
                part=questions[i:i+batch_size]
                x=tokenizer(['query: '+q for q in part],padding=True,truncation=True,max_length=512,return_tensors='pt')
                hidden=model(**x).last_hidden_state;mask=x['attention_mask'].unsqueeze(-1)
                pooled=(hidden*mask).sum(1)/mask.sum(1).clamp(min=1)
                normalized=torch.nn.functional.normalize(pooled,p=2,dim=1)
                vectors.update(zip(part,normalized.unbind(0),strict=True))
        encoded=time.perf_counter()
        scores={r['id']:float(torch.dot(vectors[r['left']['question']],vectors[r['right']['question']]).clamp(-1,1)) for r in pairs+flagged}
        fit=evaluate_scores(pairs,{r['id']:scores[r['id']] for r in pairs},[i/100 for i in range(0,101)])
        peak[0]=max(peak[0],process.memory_info().rss)
    finally:
        stop.set();worker.join()
    return {'model_id':MODEL,'revision':manifest['revision'],'manifest_sha256':snapshot_hash,'screen_sha256':screen_sha,
            'input':'question_only_query_prefix','evaluation':fit,'flagged_pair_scores':{r['id']:scores[r['id']] for r in flagged},
            'question_count':len(questions),'batch_size':batch_size,'torch_version':str(torch.__version__),
            'transformers_version':transformers.__version__,'device':'cpu','load_seconds':loaded-start,'encode_seconds':encoded-loaded,
            'rss_before_bytes':rss0,'sampled_peak_rss_bytes':peak[0],'rss_sample_interval_seconds':.02,'release_authorized':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--model-dir',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True)
    p.add_argument('--as-of',required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    write_new(a.report,run(a.model_dir,load(a.manifest),a.as_of))

if __name__=='__main__':main()
