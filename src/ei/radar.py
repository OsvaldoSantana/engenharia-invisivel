"""EI-02.1: deterministic offline candidate intake; not a demand collector."""
import argparse
import csv
import hashlib
import io
import json
import re
import unicodedata
from pathlib import Path
from .contracts import ROOT, check, load, repository_text_bytes

FAMILIES = frozenset('construction mechanisms energy hydraulics transport appliances cities materials aviation physics_daily technology inventions industry_agriculture failures_safety environment'.split())
FIELDS = ('family', 'object', 'phenomenon', 'discovery_key', 'question', 'source', 'section', 'visual')
WEIGHTS = dict(demand=25, relevance=20, visual=20, surprise=15, sources=10, reuse=10)
KEY = re.compile(r'[a-z][a-z0-9_]*\Z')
# Reviewed public technical publishers; URL alone does not certify a claim.
CURATED_HOSTS = {
    'NASA': 'www1.grc.nasa.gov',
    'USGS': 'www.usgs.gov',
    'NIST': 'www.nist.gov',
}


def source_entry(key, entry):
    check(KEY.fullmatch(key), 'invalid source key')
    if isinstance(entry, str):
        check(re.fullmatch(r'https://openstax\.org/books/[a-z0-9-]+/pages/[a-z0-9-]+', entry), 'unsupported source lead')
        return entry, None
    check(isinstance(entry, dict) and set(entry) == {'url', 'publisher', 'sections'}, 'invalid curated source')
    publisher, url, sections = entry['publisher'], entry['url'], entry['sections']
    check(isinstance(publisher, str) and publisher in CURATED_HOSTS, 'unsupported publisher')
    check(isinstance(url, str) and re.fullmatch(r'https://' + re.escape(CURATED_HOSTS[publisher]) + r'/[a-zA-Z0-9/-]+/?', url), 'unsupported source URL')
    check(isinstance(sections, list) and sections and all(isinstance(x, str) and x.strip() == x and x for x in sections) and len(set(sections)) == len(sections), 'invalid sections')
    return url, set(sections)


def normalize(text):
    return ' '.join(re.findall(r'[a-z0-9]+', unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode().lower()))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build_batch(seed, source_catalog):
    """Strictly import manually reviewed source leads. Never approves a topic."""
    seed, source_catalog = Path(seed), Path(source_catalog)
    sources = load(source_catalog)
    check(isinstance(sources, dict) and bool(sources), 'source catalog must be nonempty')
    entries = {key: source_entry(key, entry) for key, entry in sources.items()}
    raw = repository_text_bytes(seed)
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t', strict=True)
    check(tuple(reader.fieldnames or ()) == FIELDS, 'invalid seed header')
    candidates, duplicates, reviews = [], [], []
    seen, questions, discoveries = {}, {}, {}
    for line, row in enumerate(reader, start=2):
        check(set(row) == set(FIELDS) and all(isinstance(v, str) and v.strip() == v and v for v in row.values()), f'invalid row {line}')
        check(row['family'] in FAMILIES, f'unknown family {line}')
        check(all(KEY.fullmatch(row[k]) for k in ('object', 'phenomenon', 'discovery_key')), f'invalid canonical key {line}')
        check(row['source'] in entries, f'unknown source {line}')
        url, sections = entries[row['source']]
        check((re.fullmatch(r'\d+\.\d+(?:-\d+\.\d+)?', row['section']) if sections is None else row['section'] in sections), f'unknown section {line}')
        q = normalize(row['question'])
        check(q and row['question'].endswith('?'), f'invalid question {line}')
        identity = (row['object'], row['phenomenon'], row['discovery_key'])
        lesson = (row['phenomenon'], row['discovery_key'])
        tid = 'RAD-' + digest('|'.join(identity).encode())[:20]
        if identity in seen or q in questions:
            duplicates.append({'line': line, 'candidate_id': tid, 'duplicate_of': seen.get(identity) or questions[q], 'record': row})
            continue
        if lesson in discoveries:
            reviews.append({'candidate_id': tid, 'compare_with': discoveries[lesson], 'reason': 'same learning objective'})
        discoveries.setdefault(lesson, tid)
        seen[identity], questions[q] = tid, tid
        candidates.append({'candidate_id': tid, **row, 'source_url': url,
                           'status': 'candidate', 'claim_ids': [], 'demand_status': 'not_measured',
                           'source_status': 'lead_requires_claim_review', 'scores': {k: (1 if k == 'sources' else None) for k in WEIGHTS},
                           'score_evidence': {'sources': [url, row['section']]},
                           'editorial_score': None, 'research_required': True})
    check(candidates, 'empty batch')
    return {'schema_version': 1, 'mode': 'offline_research', 'seed_sha256': digest(raw),
            'catalog_sha256': digest(repository_text_bytes(source_catalog)), 'weights': WEIGHTS,
            'candidates': candidates, 'duplicates': duplicates, 'review_pairs': reviews,
            'approved_count': 0, 'demand_measured_count': 0}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed', type=Path, default=ROOT/'research/radar/seed.tsv')
    p.add_argument('--sources', type=Path, default=ROOT/'research/radar/sources.json')
    p.add_argument('--report', type=Path, required=True)
    args = p.parse_args()
    result = build_batch(args.seed, args.sources)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open('x', encoding='utf-8') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({k: len(result[k]) for k in ('candidates', 'duplicates', 'review_pairs')} | {'approved_count': 0, 'demand_measured_count': 0}))


if __name__ == '__main__':
    main()
