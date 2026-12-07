# EI-02.2b / EI-02.3a - governed prospecting and demand evidence

Status: offline intake and research queue implemented; acquisition still human-assisted; not a live collector, market validation, or an approved production queue. The default zero-budget, no-external-collection and no-publication policy is unchanged. No Anthropic credential or paid call is required.

## Corpus and acquisition

On 2026-12-07, eight additional technical pages were manually consulted: USGS (water density, compressibility, specific heat), NASA Glenn (drag, lift, induced drag/winglets), NIST (quartz clocks, atomic clocks). The URLs and section labels are registered in `research/radar/sources02.json`; `seed02.tsv` contains eight original topic proposals. The initial OpenStax corpus remains unchanged. There are now 38 candidates in 11 families, 16 source leads across four technical publishers. No claim-level verification yet. A URL and publisher allowlist validate the input shape, not truth or permissions.

Manual public web searches on 2026-12-07 investigated jack, ship buoyancy, shower pressure, fiber optics, induction and Doppler. Seven useful research leads for four existing topics were recorded in `evidence01.json`. Two are indexed public video counters for the jack topic, five are editorial/educational coverage references. Indexed counters have unknown exact snapshot times; the retrieval date is not the observation date. They are not matched cohorts and must not be divided, combined, used as labels, or interpreted as viral probabilities. The nonrandom, selectively retrieved sample provides no prevalence estimate. Other topics remain unmeasured, not zero-demand. No copied media, transcript, comment text, user identifier, or platform API payload was acquired.

## Workflow and contracts

1. Import technical seed/catalog pairs with explicit source URL/section. The original v1 OpenStax catalog and report remain compatible; curated new sources use exact publisher hosts and declared section labels.
2. Combine batches, preserving duplicate records and flagging repeated canonical learning objectives. This is deterministic canonical matching, not semantic deduplication. IDs stay stable across changes in question phrasing.
3. Construct two PT-BR search queries per candidate. These are instructions for authorized human research, not network requests. No automation or scraping is invoked.
4. Import evidence with candidate ID, origin category, URL, date published (nullable), date retrieved, actual snapshot date (nullable), reported count (only for indexed video counters), and provenance note. Reject duplicate observations, missing candidates, impossible dates, invented coverage counts and extra scope fields. The output assigns review-only use, denies ranking/training, and marks evidence stale after a conservative 30-day internal review interval. Expiration removes references from the active review queue, not physical deletion; **do not import restricted API data into these Git files**.
5. Emit a reproducible JSON report, with input hashes and a research queue; interest and overall editorial scores remain null; no approvals. Outputs are inspection artifacts, not an operational transactional ledger.

## Acquisition protocol for subsequent experiments

- Research technical phenomena independently from demand. Preserve `source`, `section`, object, phenomenon, question and discovery key; validate claims in EI-03.
- For Google Trends, pre-register BR geography, PT query terms, date range (initially prior 90 days), category/search type, comparator anchor and export provenance. Record relative interest as a distinct metric, not volume. Manual exports only if permitted; official API is alpha/admission based: https://developers.google.com/search/apis/trends . Do not assume API access or compare independently normalized query groups without an anchor.
- For YouTube, public discovery links are review leads; any future API collector requires a specific collection approval, provider scope, quota, refresh/deletion policy and use-case review. See https://developers.google.com/youtube/terms/developer-policies and https://developers.google.com/youtube/terms/derived-metrics-policy . Advanced derived metrics/storage require explicit approval. No ranking or training on platform data in this increment. Do not use manual import as a workaround for API restrictions.
- Competitive sampling design: choose channels before observing performance; consecutive uploads, stratify by language, format and age, include low performers, record retrieval time and missingness. For future prospective observations, use comparable D+1/D+7/D+30 windows. Neither exact retention nor retrospective early-age views can be recovered from public lifetime counters. Implement only after governance approval. Public research notes are not a comparable cohort.
- First-party test (next increment): recruit consenting viewers; randomly display distinct topic cards, balance exposure by theme and randomize presentation order; capture anonymous study ID, candidate ID, treatment, exposure and choice/interest response. Record sample size, recruitment method, missingness and uncertainty; do not infer viral probability from preference alone. No participants recruited and no survey responses fabricated. Promotion of ranking requires a validated first-party dataset, protocol and minimum relevant effect; test sample size to be determined before collection.

## Run and acceptance

`python scripts/check.py` (97 tests on Linux/Python 3.13.5). `PYTHONPATH=src python -m ei.market --as-of 2026-12-07 --report logs/market-lote01.json` (PowerShell: `$env:PYTHONPATH = "src"`). Output path must be new. Results: 38 candidates, 7 exploratory leads, 4 topics with review leads, zero measured demand, zero approvals. Twelve added tests cover input integrity, duplicate handling, staleness, unknown values and restricted-use gates. No paid API or runtime external call. Windows/Python 3.12 acceptance and independent review still open.

## Next

EI-02.3b: first-party experiment protocol and consent-safe intake; collect real responses only after authorization. EI-02.4: semantic near-duplicate gold set and evaluation. EI-02.5: evidence-based ranking calibration (first-party permitted data only), then EI-03 claim-level verification and EI-04 narrative comparisons. Do not unlock budget until an explicit independent project budget and API cost envelope are approved.
