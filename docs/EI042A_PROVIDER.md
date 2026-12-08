# EI-04.2a - Controlled AI provider integration (offline acceptance)

## Status and decisions

This increment implements the Claude Messages wire adapter, a versioned prompt, provider/local JSON contracts, simulation-only accounting, persistent failure handling, structural QA and a paired comparison protocol. **No API key, live HTTPS dispatch, remote token count, real inference, paid reservation, or real billing is enabled.** `submit_live()` checks the existing policy and fails closed even under an otherwise permitted pilot. Actual transport authentication, authorized BRL ledger integration, current model/price validation, and reconciliation against provider records are EI-04.2b work. A Python module is not a sandbox against a person who edits the program; do not mistake this hard gate for protection against arbitrary code execution. No existing operational database or policy is changed.

Controlled experiment decision: change only the hook, not the locked four remaining segments (claims, numerical example, conclusion) or their order. The challenger produces a *review-only proposal*, not a ScriptVersion that can enter rendering. A question with a false premise can satisfy the format, so every proposed hook requires semantic/factual and safety review. Rationale is untrusted internal text, not narration. Exact source IDs alone do not prove entailment. QG-02, QG-03 and QG-07 remain blocked. This design is intentionally narrower than full generative rewriting and cannot demonstrate retention or revenue effects without real data.

## Eight work packages

| Package | Artifact and boundary |
|---|---|
| .1 Adapter | `prepare_wire`, `http_request`, count and Messages parsers; actual serialized HTTP request construction, fixed endpoint/version, no auth or real dispatch; fixture transport only. |
| .2 Prompt | `research/narrative/provider_prompt01.json`; fingerprint included in plan, fixed source context and explicit no-tools policy. |
| .3 Contract | `schemas/provider_hook.json` with stricter local constraints than the wire schema; parse rejects duplicate keys, invalid UTF-8 and oversized responses. |
| .4 Tokens/budget | fixed input/output assumptions, preflight margin, integer USD microdollar reserve and hypothetical cost, no actual spend. |
| .5 Failures | isolated SQLite journal; durable SUBMITTING before simulated message, no automatic retry, preserve request receipt, settle hypothetical charges even for rejected proposals, hold ambiguous or over-cap effects; reconciliation is fixture-only. |
| .6 QA | artifact-bound QG-NARRATIVE-PROVIDER-SIM, reconstruct success and locked core, quarantine free text, reject stale IDs and unsafe syntax; never pass complete editorial/release gates. |
| .7 Simulation | nine fictional successes, zero real responses, identical replay without extra simulated transport calls; failure, crash and concurrent-start tests. |
| .8 Comparison | nine paired randomized groups, 18 cards, separate unblinding map, declared review intake and descriptive paired counts; no winner or evidence of AI improvement. |

## Source compatibility, data and money

Official Claude documentation consulted 2026-12-08:
- https://platform.claude.com/docs/en/api/overview (fixed HTTPS host, version header and future workspace-scoped auth).
- https://platform.claude.com/docs/en/api/http/messages (POST /v1/messages and /v1/messages/count_tokens).
- https://platform.claude.com/docs/en/build-with-claude/structured-outputs (`output_config.format` JSON schema; keep local semantic constraints).
- https://platform.claude.com/docs/en/build-with-claude/token-counting (count is an estimate, not a billing receipt).
- https://platform.claude.com/docs/en/api/errors (request-id and retry behavior; our simulation deliberately disables retry).
- https://platform.claude.com/docs/en/about-claude/pricing (standard global synchronous USD/MTok, not Batch).
- https://platform.claude.com/docs/en/models/overview (model aliases; actual account availability and resolved versions must be verified before live use).

Only authored scientific/narrative context goes in the request body, no audience/platform data, account secrets, personal identifiers, tools, cache directives, streaming or images. Provider schema is a basic subset, not a guarantee of API acceptance until live contract testing. The count request omits max_tokens/stream and includes the same other fields. Actual provider usage may add dimensions and/or change the model name; current simulation rejects unknown usage or model, by design. Before real use test against a genuine redacted response, update billable dimensions, confirm exact returned model/snapshot and pricing, and validate any count endpoint differences. No real authentication header is constructed or logged; future workspace key must be scoped and supplied outside Git/ChatGPT, with provider-side spending cap and separate project approval. SDK automatic retry must be disabled if used.

| Model | Input USD/MTok | Output USD/MTok | Hypothetical reserve per call | Nine calls |
|---|---:|---:|---:|---:|
| Haiku 5.5 (<=100k prompt) | 0.10 | 0.50 | $0.001256 | $0.011304 |
| Sonnet 5.5 | 2.00 | 10.00 | $0.025120 | $0.226080 |

Each reserve assumes 10,000 input tokens and at most 512 output tokens; local preflight admits estimate*1.25 (rounded up) + 256 <= 10,000, and reserves the whole ceiling. This is **not** a hard maximum on a live bill; if reported input/output or charge exceeds the assumption, record the observed hypothetical charge and halt new work. Haiku above 100k uses the separately recorded high-context rates. Unexpected cache/tool/service usage is ambiguous, not zero. Integer microdollars round up per request. Proposed test envelope $0.30 is exclusively a simulation cap, not an approved real budget or a currency conversion. Current policy remains zero reais. Fixture tokens (1,200 input and 160 output) are invented to exercise accounting, not real token measurements. Nine Haiku fixtures sum to $0.001800 modeled cost; nine Sonnet fixtures to $0.036000. Actual cost and external calls: zero. A rejected response can still be billable; no automatic retries, no inferred zero for HTTP errors. Unknown/over-cap states block new submissions until manual review. A process killed after reserve leaves SUBMITTING; restart does not send again. Fixture reconciliation records previous state/detail and keeps original provider receipt, settlement reference and amount; exact replay permitted, conflicting settlement rejected. Not a real immutable financial ledger or provider idempotency guarantee, and no real invoice/FX/tax reconciliation; use EI-01 budget checks and real provider usage report before any paid dispatch.

## Comparison protocol (freeze before real experiment)

- Unit: baseline draft (3 topics x 3 strategies = 9 paired drafts). One hook-only challenger per pair, same factual middle, conclusion, visual direction and duration bounds. No cherry-picking, no retry to improve results. Pre-register one resolved model, prompt hash, configuration, nine requests, stopping rules and maximum authorized real budget. Preserve all failures and usage; do not compare only successful/liked responses.
- Current packet demonstrates the protocol with 9 local texts plus 9 **implementer-authored fixtures**, not AI-generated proposals. Shuffle order within pairs and order of pairs using seed 20261208; keep mapping separate. Rebuild/verify fixture content and cost before export. In real run, preserve provider receipts and quarantine genuine proposals separately; extend and test live comparison intake before collection. Blind only arm labels, not content. Never label this demonstration as Claude performance.
- Primary exploratory editorial measure: 1-5 ordinal hook interest, paired higher/tie/lower; secondary promise/payoff, clarity, progression and visual potential. Review each card with a factual/safety verdict (pass/fail/uncertain) and reason. Any uncertainty/fail in either arm removes that pair from preference count and is reported as safety hold; no automatic winner. At least two separately recruited reviewers, disclosure of conflicts, independent expert check of every new factual implication, adjudicate disagreements. The intake records only declared reviews and descriptive counts, cannot authenticate identity or independence. No simulated ratings counted as observations. The paired pilot is tiny, repeated topics and reviewer dependence matter; do not make confirmatory statistical, causal or viral-probability claims.
- Before promotion: actual audio duration 45-90 s, full scientific and narrative approval, no new unsupported factual claims or misleading promises, real cost per approved hook (including failed/unknown calls), no quality/safety regression. Pre-register practical effect threshold and confirmation sample before audience data. Then consented randomized preview study with watch time/comprehension; separate from editorial ratings, not public duplicate uploads. Freeze and preserve rollback to local baseline. If cost/quality inconclusive retain baseline. No provider-generated content published until separately authorized.

## Reproducibility

`python scripts/check.py`

PowerShell: `$env:PYTHONPATH = "src"`

`python -m ei.provider --as-of 2026-12-07 --db logs/ei042-haiku.sqlite --report logs/ei042-haiku.json --blind-packet logs/ei042-blind.json --review-key logs/ei042-key.json`

Use fresh output filenames for replays, same database/plan; compare reports, transport call counters in tests. Use different databases for another model or scenario; `--model claude-sonnet-5-5` is also synthetic. Baseline as-of is 2026-12-07 because it is frozen; price snapshot is 2026-12-08. No paid endpoint called by these commands. Never commit real keys or provider responses. Data directory `logs/` is ignored.

Acceptance for this increment is protocol, accounting, fault/replay and structural QA under fixture conditions. Actual improvement, account connectivity, real provider token/billing semantics, Windows/Python 3.12, CI and independent scientific/editorial review are unverified. No approval or actual spend inferred from passing tests.

## Next EI-04.2b

Resolve outstanding PR reviews and scientific claims, then authorize a project-specific small paid budget and scoped credential (never paste into chat). Validate provider-side cap and FX mapping into EI-01, implement and test real HTTPS transport with no retries, sandbox count and one real request with manual reconcile; only then run nine paired candidates under explicit approval. Do not consume the user's balance in this increment.
