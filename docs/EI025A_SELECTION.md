# EI-02.5a - research triage, conditional multicriteria scoring and QA

## Scope and premises

Base candidate PR #7 tree `c64dda42a9d1692efe05cbb7c0509c0bd5df99df`. This increment implements a reproducible **research** queue, not a ranking for production, an audience prediction, or a full QG-01. The 38 annotations in `research/radar/assessments01.json` are preliminary manual judgements by the implementer dated 2026-12-07; no independent rating or audience observation. Each annotation is bound to the full candidate fingerprint. The earlier market evidence and panel protocol do not authorize ranking or training. No access to Anthropic, no collection, spend, or publication. Preserve all originality holds, including the five pairs reviewed preliminarily in EI-02.4b.

## Rubric and data flow

`market.build_report` and `dedup.screen` recomputed -> candidate/annotation integrity validation -> evaluate known rubric contributions -> segregate originality holds -> deterministic within-queue sort -> decision record -> artifact-bound self-check. Explicit fixed weights from EI-00: demand 25, relevance 20, visual 20, surprise 15, source 10, reuse 10. Rating scale 1-4 for the three authored hypotheses; definitions are in `RUBRIC`. Score source lead 1 (not a verified claim). Demand and reuse remain null. No panel or public evidence counts are used to assign ratings or rank. Each authored score has a rationale and a visual complexity note. No automatic estimation of asset availability or money: `estimated_cost_centavos=null`, `cost_basis=unmeasured`. The visual risk tier is only a complexity proxy used as tie-break, not a forecast of render time, cost or QA. Conceptual visual potential is not evidence of implemented scenes.

For a candidate, compute known weighted quarters K = sum(w*r) for non-null ratings, and U = sum(4*w) for null ratings. Conditional interval [K/4,(K+U)/4] keeps the current provisional annotations fixed and varies only the unknown ratings over 0-4. It is **not** a statistical confidence interval or calibrated score. The full `editorial_score` is null; even a conditional upper bound >=75 cannot authorize research-to-production transition. Within each separate queue order by decreasing K, then low/medium/high hypothesized visual complexity, then stable candidate ID. Queue position guides allocation of manual research effort only; do not promote based on position. Reuse and cost ranking deferred to real asset/renderer/operational evidence. A different human rubric could yield a different queue.

Each decision includes the input fingerprints (market including provenance, dedup screen, benchmark, assessment file, rubric), candidate hash, component ratings/rationales, block reasons and stable content-derived ID. A changed input generates new IDs. Output is a reproducible audit artifact, not yet a transactional append-only ledger; store operational decisions and previous snapshots outside Git when a real database integration exists. Reject stale annotations, unknown/duplicate candidates, missing coverage, extra fields and score injection. `verify()` recomputes the entire report against the local inputs and compares canonical JSON fingerprints; do not accept an artifact merely because it contains a valid-looking hash or QA structure. Hashes do not authenticate the operator.

## QA

Subgate `QG-RADAR-RESEARCH-TRIAGE`: candidate coverage, unknowns preserved, originality holds, queue ordering, no automatic approval. Only local self-check; report `pass` means correct construction, not scientific or audience quality. `release_authorized=false`; QG-01 remains unimplemented as a full gate. No approval of a topic without verified claims, independent originality review, adequate and authorized demand evidence, viable scenes and separate production permission. Do not bypass by manipulating the rubric or reclassifying fixtures.

## Reproducible run and result

PowerShell in a compatible installed environment (no API):

```powershell
$env:PYTHONPATH = 'src'
python -m ei.selection --as-of 2026-12-07 --report logs/ei025a-selection.json
python scripts/check.py
```

Linux/Python 3.13.5: 149/149 tests (136 prior + 13 new; full suite). 38 candidates, 28 research and 10 originality review; 11 low, 17 medium and 10 high visual complexity hypotheses. Zero measured demand/cost, verified claims or approved candidates. Report artifact fingerprint `a7e05fc392bdc4fc186a2bb8cb35b83aa59aee61cd9ecef43674e23a9d37eb81`; file SHA-256 `34a580cca344377e4fbe454912cb90bc1d7b8bf3dda4c3b12adf415fbd998981`. Top three research positions: shower near tank (K/4=57.5), door handle (53.75), hydraulic jack (52.5); not measured demand. Tests include stale/missing annotations, score injection, duplicate records, source/cost/demand nulls, changed public counter (one million increment, no rank change), expiry, stable identity, report tampering even with recomputed hash, report isolation and strict bool/number replay. No paid calls or effects.

## Remaining gates and next increment

Windows/Python 3.12, CI, independent reviewer, external neural benchmark, survey recruitment and original data remain unfulfilled. Independent review requested: score rationales/definitions, stale evidence, ranking policy, holds, output binding, assumptions of the conditional score interval, and lack of currency estimates. Do not merge stacked PRs into retired branches; retarget only after verified parent integration, otherwise reconcile into main separately. Next: EI-03.1 - scientific knowledge pack for three priority research candidates (shower, door handle, hydraulic jack), source-level verification with exact conditions/units, claim linkage, counterexample tests and QG-02 subgate; not automatic production approval. EI-02.5b empirical calibration stays pending real panel data and independent review. Maintain EI-02.4b embedding/QA tasks in parallel, not prerequisites for drafting a research pack.
