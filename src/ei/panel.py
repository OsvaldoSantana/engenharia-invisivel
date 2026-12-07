"""EI-02.3b: offline, exploratory first-party topic interest study; no live collection."""
import argparse
from collections import Counter
import hashlib
import json
from math import sqrt
from pathlib import Path
import random
import re
from .contracts import ROOT, check, load
from .market import build_report
from .qa import panel_design_report

PROTOCOL = {'version': 'EI-PANEL-1', 'consent_version': 'EI-CONSENT-1',
            'seed': 20261207, 'cycles': 2, 'cards_per_slot': 6,
            'min_valid_per_topic': 10, 'min_coverage': 0.8,
            'question': 'Voce escolheria assistir a um video curto que respondesse a esta pergunta?',
            'primary_endpoint': 'yes among yes/no responses',
            'eligibility': 'consenting adults; voluntary convenience sample',
            'purpose': 'exploratory topic interest; no ranking or promotion'}


def fingerprint(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def make_plan(candidates):
    topics = sorted([{'candidate_id': c['candidate_id'], 'question': c['question']} for c in candidates], key=lambda c: c['candidate_id'])
    n = len(topics)
    k = PROTOCOL['cards_per_slot']
    check(n >= k and len({t['candidate_id'] for t in topics}) == n, 'invalid topic set')
    check(all(re.fullmatch(r'RAD-[0-9a-f]{20}', t['candidate_id']) and isinstance(t['question'], str) and t['question'].endswith('?') for t in topics), 'invalid topic card')
    rng = random.Random(PROTOCOL['seed'])
    blocks = []
    for _ in range(PROTOCOL['cycles']):
        order = [t['candidate_id'] for t in topics]
        rng.shuffle(order)
        for i in range(n):
            cards = [order[(i+j) % n] for j in range(k)]
            rng.shuffle(cards)
            blocks.append(cards)
    rng.shuffle(blocks)
    assignments = [{'slot': f'S{i:03d}', 'cards': b} for i, b in enumerate(blocks, 1)]
    plan = {'protocol': dict(PROTOCOL), 'topics': topics, 'assignments': assignments}
    return dict(plan, plan_sha256=fingerprint(plan))


def verify_plan(plan):
    check(plan == make_plan(plan['topics']), 'plan differs from frozen design')
    return plan


def cards_for_slot(plan, slot):
    verify_plan(plan)
    choices = [a['cards'] for a in plan['assignments'] if a['slot'] == slot]
    check(len(choices) == 1, 'unknown slot')
    questions = {t['candidate_id']: t['question'] for t in plan['topics']}
    return {'plan_sha256': plan['plan_sha256'], 'slot': slot, 'prompt': PROTOCOL['question'],
            'cards': [{'position': i, 'question': questions[cid]} for i, cid in enumerate(choices[0], 1)]}


def wilson(yes, n):
    p, z = yes/n, 1.959963984540054
    d = 1+z*z/n
    center = (p+z*z/(2*n))/d
    radius = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0., center-radius), min(1., center+radius)]


def analyze(plan, dataset=None, approval=None):
    verify_plan(plan)
    ph = plan['plan_sha256']
    if dataset is None:
        dataset = {'origin': 'none', 'plan_sha256': ph, 'participants': [], 'responses': []}
    check(isinstance(dataset, dict) and set(dataset) == {'origin', 'plan_sha256', 'participants', 'responses'}, 'invalid dataset fields')
    origin = dataset['origin']
    check(origin in ('none', 'fixture', 'first_party') and dataset['plan_sha256'] == ph, 'origin or plan mismatch')
    check(isinstance(dataset['participants'], list) and isinstance(dataset['responses'], list), 'invalid dataset lists')
    if origin == 'first_party':
        check(isinstance(approval, dict) and set(approval) == {'approval_id', 'plan_sha256', 'consent_version', 'purpose', 'recruitment'}, 'separate approval record required')
        check(isinstance(approval['approval_id'], str) and re.fullmatch(r'APR-[A-Za-z0-9_-]{4,64}', approval['approval_id']), 'invalid approval reference')
        check(approval['plan_sha256'] == ph and approval['consent_version'] == PROTOCOL['consent_version'] and approval['purpose'] == 'exploratory_reporting' and approval['recruitment'] == 'voluntary_adult_convenience', 'approval scope mismatch')
    else:
        check(approval is None, 'approval only for first-party data')
        check(origin != 'none' or not (dataset['participants'] or dataset['responses']), 'empty origin cannot contain data')
    assignments = {a['slot']: a['cards'] for a in plan['assignments']}
    participants, ids = {}, set()
    for p in dataset['participants']:
        check(isinstance(p, dict) and set(p) == {'slot', 'participant_id', 'adult_confirmed', 'consented', 'consent_version'}, 'invalid participant fields')
        slot, pid = p['slot'], p['participant_id']
        check(isinstance(slot, str) and slot in assignments and slot not in participants, 'unknown or duplicate slot')
        check(isinstance(pid, str) and re.fullmatch(r'PID-[0-9a-f]{32}', pid) and pid not in ids, 'invalid or repeated participant identifier')
        check(p['adult_confirmed'] is True and p['consented'] is True and p['consent_version'] == PROTOCOL['consent_version'], 'adult consent required')
        participants[slot] = pid
        ids.add(pid)
    seen, counts = set(), {t['candidate_id']: Counter() for t in plan['topics']}
    for r in dataset['responses']:
        check(isinstance(r, dict) and set(r) == {'slot', 'position', 'answer'}, 'invalid response fields')
        slot, pos, ans = r['slot'], r['position'], r['answer']
        check(isinstance(slot, str) and slot in participants and type(pos) is int and 1 <= pos <= PROTOCOL['cards_per_slot'], 'response not assigned to consenting participant')
        check(ans in ('yes', 'no', 'skip'), 'invalid answer')
        check((slot,pos) not in seen, 'duplicate response')
        seen.add((slot,pos))
        counts[assignments[slot][pos-1]][ans] += 1
    planned = Counter(cid for cards in assignments.values() for cid in cards)
    enrolled = Counter(cid for slot in participants for cid in assignments[slot])
    results = []
    for cid in sorted(planned):
        yes, no, skipped = (counts[cid][v] for v in ('yes', 'no', 'skip'))
        valid = yes+no
        coverage = valid/planned[cid]
        enough = origin == 'first_party' and valid >= PROTOCOL['min_valid_per_topic'] and coverage >= PROTOCOL['min_coverage']
        results.append({'candidate_id': cid, 'planned': planned[cid], 'enrolled': enrolled[cid],
                        'valid': valid, 'skipped': skipped, 'missing_enrolled': enrolled[cid]-valid-skipped,
                        'coverage': coverage, 'interest_fraction': yes/valid if enough else None,
                        'wilson95': wilson(yes, valid) if enough else None,
                        'status': 'exploratory_only' if enough else 'insufficient_or_nonreal'})
    # The design gate covers assignment integrity only, not recruitment, response validity or market acceptance.
    gate = panel_design_report(plan, frozen=True, balanced=len(set(planned.values())) == 1,
                               unique=all(len(set(cards)) == len(cards) for cards in assignments.values()),
                               blind=all(set(c) == {'position', 'question'} for slot in assignments for c in cards_for_slot(plan, slot)['cards']))
    return {'plan_sha256': ph, 'dataset_sha256': fingerprint(dataset),
            'approval_id': approval['approval_id'] if approval else None, 'origin': origin, 'participants': len(participants),
            'planned_slots': len(assignments), 'planned_cards': sum(planned.values()),
            'valid_responses': sum(r['valid'] for r in results), 'topics': results,
            'qa_report': gate,
            'qa': {'assignment_balance': len(set(planned.values())) == 1, 'input_validation': 'passed',
                   'human_consent_verification': 'external_pending' if origin != 'first_party' else 'declared_not_independently_verified',
                   'market_validation': 'not_established'},
            'ranking_allowed': False, 'promotion_allowed': False, 'training_allowed': False,
            'limitations': ['Convenience sample; no representativeness or causal inference.', 'Intent is not viewing or virality.', 'Per-topic Wilson intervals are descriptive; repeated measures across topics are dependent.', 'Approval and consent assertions require independent human verification.']}


def write_new(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--as-of', required=True)
    p.add_argument('--plan', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    p.add_argument('--responses', type=Path)
    p.add_argument('--approval', type=Path)
    p.add_argument('--slot')
    p.add_argument('--card-file', type=Path)
    args = p.parse_args()
    plan = make_plan(build_report(as_of=args.as_of)['candidates'])
    report = analyze(plan, load(args.responses) if args.responses else None, load(args.approval) if args.approval else None)
    check(bool(args.slot) == bool(args.card_file), 'slot and card-file must be supplied together')
    card = cards_for_slot(plan, args.slot) if args.slot else None
    outputs = [args.plan, args.report] + ([args.card_file] if args.card_file else [])
    check(len({x.resolve() for x in outputs}) == len(outputs) and not any(x.exists() for x in outputs), 'output exists or collides')
    write_new(args.plan, plan)
    write_new(args.report, report)
    if card is not None: write_new(args.card_file, card)
    print(json.dumps({k: report[k] for k in ('origin', 'participants', 'planned_slots', 'planned_cards', 'valid_responses', 'ranking_allowed')}))


if __name__ == '__main__':
    main()
