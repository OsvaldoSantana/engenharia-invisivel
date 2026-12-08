"""EI-02.2b/03a: offline research queue and manual evidence ledger; no API access."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from .contracts import ROOT, check, load, repository_text_bytes
from .radar import build_batch, digest, normalize

DATA = ROOT / 'research/radar'
FIELDS = {'candidate_id', 'kind', 'url', 'published_on', 'retrieved_on',
          'snapshot_on', 'reported_views', 'note'}
COVERAGE = {'editorial_coverage': {'portal6.com.br', 'redeglobo.globo.com', 'www.correiobraziliense.com.br'},
            'educational_coverage': {'www.frm.org.br', 'www.institutoclaro.org.br'}}
TTL_DAYS = 30  # Conservative internal review expiry; not a legal permission.


def iso_day(value, nullable=False):
    if value is None and nullable:
        return None
    check(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), 'invalid date')
    try:
        return date.fromisoformat(value)
    except ValueError:
        check(False, 'invalid calendar date')


def combine_batches(batches):
    """Keep cross-batch duplicates visible; never merge objectives silently."""
    candidates, duplicates, reviews = [], [], []
    ids, questions, lessons = {}, {}, {}
    for batch in batches:
        duplicates.extend(batch['duplicates'])
        for row in batch['candidates']:
            cid, question = row['candidate_id'], normalize(row['question'])
            lesson = (row['phenomenon'], row['discovery_key'])
            if cid in ids or question in questions:
                duplicates.append({'candidate_id': cid, 'duplicate_of': ids.get(cid) or questions[question], 'record': row, 'reason': 'cross_batch'})
                continue
            if lesson in lessons:
                reviews.append({'candidate_id': cid, 'compare_with': lessons[lesson], 'reason': 'same learning objective'})
            lessons.setdefault(lesson, cid)
            ids[cid] = cid
            questions[question] = cid
            candidates.append(row)
    return candidates, duplicates, reviews


def ingest_evidence(rows, candidate_ids, as_of):
    """Validate hand-curated references. Public counters are not training labels."""
    check(isinstance(rows, list), 'evidence must be a list')
    out, seen = [], set()
    for row in rows:
        check(isinstance(row, dict) and set(row) == FIELDS, 'invalid evidence fields')
        cid, kind, url = row['candidate_id'], row['kind'], row['url']
        check(isinstance(cid, str) and cid in candidate_ids, 'unknown candidate')
        check(isinstance(kind, str) and isinstance(url, str) and url.strip() == url and not any(c.isspace() for c in url), 'invalid evidence URL')
        parsed = urlsplit(url)
        check(parsed.scheme == 'https' and not parsed.fragment and not parsed.username and not parsed.password, 'unsupported URL')
        if kind == 'indexed_video_counter':
            check(re.fullmatch(r'https://www\.youtube\.com/watch\?v=[A-Za-z0-9_-]{11}', url), 'invalid video URL')
            check(type(row['reported_views']) is int and row['reported_views'] >= 0, 'invalid view count')
        else:
            check(kind in COVERAGE and parsed.netloc in COVERAGE[kind] and parsed.path.startswith('/') and not parsed.query, 'unsupported coverage source')
            check(row['reported_views'] is None and row['snapshot_on'] is None, 'coverage cannot assert measurement')
        retrieved = iso_day(row['retrieved_on'])
        published = iso_day(row['published_on'], True)
        snapshot = iso_day(row['snapshot_on'], True)
        check(retrieved <= as_of and (published is None or published <= retrieved) and (snapshot is None or snapshot <= retrieved) and (not published or not snapshot or published <= snapshot), 'inconsistent dates')
        check(isinstance(row['note'], str) and 10 <= len(row['note'].strip()) <= 500, 'missing provenance note')
        key = (cid, url, retrieved)
        check(key not in seen, 'duplicate observation')
        seen.add(key)
        expires = retrieved + timedelta(days=TTL_DAYS)
        out.append({'evidence_id': 'EVD-' + digest('|'.join(map(str, key)).encode())[:20],
                    **row, 'acquisition': 'manual_public_web_research', 'permitted_use': 'manual_review_only',
                    'ranking_allowed': False, 'training_allowed': False,
                    'expires_on': expires.isoformat(), 'status': 'stale' if as_of >= expires else 'exploratory'})
    return sorted(out, key=lambda x: x['evidence_id'])


def build_report(data=DATA, *, as_of):
    data = Path(data)
    batches = [build_batch(data / seed, data / catalog) for seed, catalog in
               [('seed.tsv', 'sources.json'), ('seed02.tsv', 'sources02.json')]]
    candidates, duplicates, reviews = combine_batches(batches)
    raw = data / 'evidence01.json'
    evidence = ingest_evidence(load(raw), {c['candidate_id'] for c in candidates}, iso_day(as_of))
    by_topic = defaultdict(list)
    for row in evidence:
        if row['status'] == 'exploratory':
            by_topic[row['candidate_id']].append(row['evidence_id'])
    queue = []
    for c in sorted(candidates, key=lambda x: (x['family'], x['candidate_id'])):
        cid = c['candidate_id']
        queue.append({'candidate_id': cid, 'family': c['family'], 'question': c['question'],
                      'research_queries': [c['question'], c['question'].rstrip('?') + ' explicacao animada'],
                      'review_evidence_ids': by_topic[cid], 'next_action': 'review_public_leads' if by_topic[cid] else 'research_demand',
                      'demand_status': 'not_measured', 'demand_score': None,
                      'editorial_score': None, 'approved': False})
    return {'schema_version': 1, 'as_of': as_of, 'mode': 'offline_review_only',
            'inputs': [{'seed_sha256': b['seed_sha256'], 'catalog_sha256': b['catalog_sha256']} for b in batches],
            'evidence_sha256': digest(repository_text_bytes(raw)), 'candidates': candidates,
            'duplicates': duplicates, 'review_pairs': reviews, 'evidence': evidence, 'research_queue': queue,
            'summary': {'candidates': len(candidates), 'families': dict(sorted(Counter(c['family'] for c in candidates).items())),
                        'review_leads': len(evidence), 'topics_with_current_review_leads': sum(bool(x['review_evidence_ids']) for x in queue),
                        'stale_leads': sum(e['status'] == 'stale' for e in evidence),
                        'demand_measured': 0, 'approved': 0},
            'limitations': ['Nonrandom hand-picked discovery sample; no valid prevalence or viral probability.',
                            'Search-index counters have unknown snapshot ages and are not comparable.',
                            'No platform API access, automated collection, derived metrics or model training authorized.',
                            'No verified scientific claims; research leads only.']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--as-of', required=True)
    p.add_argument('--report', type=Path, required=True)
    args = p.parse_args()
    report = build_report(as_of=args.as_of)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open('x', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps(report['summary'], ensure_ascii=False))


if __name__ == '__main__':
    main()
