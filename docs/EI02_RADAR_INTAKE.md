# EI-02.1 / EI-02.2a - offline radar intake

Status: candidate intake only; no topics approved for production. This increment is independent of EI-01.2 at runtime and does not open the operational database. Default policy remains zero paid operations, external collections and publishing disabled.

## Contract and flow

`research/radar/sources.json` maps source leads to canonical OpenStax chapter URLs. `seed.tsv` has exactly eight columns (family, object, phenomenon, discovery_key, question, source, section, visual). Each row is a manually researched topic lead, not a verified claim. Sources accessed 2026-12-07; the cited sections need claim-level verification and applicability review in EI-03. The 30 questions are original editorial proposals, not scraped titles. Visual directions are ideas, not validated assets. No source text or media is reproduced. The current corpus is deliberately restricted to one publisher and should be diversified.

`build_batch` validates the catalog and input, canonical keys and taxonomy; assigns a stable ID from object/phenomenon/discovery; records exact identity or normalized question duplicates instead of silently discarding them; flags repeated learning objectives on different objects for human review; emits a deterministic report including input SHA-256 hashes. Canonical identifiers are supplied by the curator, not learned automatically. This is not embedding-based semantic deduplication, a demand model, a live crawler or an AI topic generator. Cross-family synonym and near-duplicate review remain open.

Demand, relevance, visual, surprise and reuse are null (unknown); a technical source lead gets only 1/4 in sources with URL and section. No aggregate score is emitted with missing evidence; no candidate can become an approved topic or be passed to the production pipeline. Conversion to `schemas/topic.json` requires claim IDs and actual asset review. The JSON report is an inspection artifact, not a transactional registry. It uses an exclusive new path and is not a crash-safe database.

## Local validation

Run `python scripts/check.py`. For a local report, set `PYTHONPATH=src` and run `python -m ei.radar --report logs/radar-lote01.json` (PowerShell: `$env:PYTHONPATH = "src"`). Choose a new report filename each run. The nine new tests cover cardinality, deterministic replay, duplicates and review pairs, missing demand, invalid family/source/columns and stable identity. No external requests or credentials.

## Next gates

EI-02.2b: source diversity and repeatable prospecting adapters only after approval of permitted uses. EI-02.3: independent demand research with an evidence ledger; unknown remains null. EI-02.4: synonym/semantic duplicate gold set and precision/recall, human review of near matches. EI-02.5: calibrate ranking against blinded human evaluation; EI-02.6: persist the candidate queue and provenance on the accepted operational core; EI-02.7: review before selecting approved topics. EI-03: scientific claims and citations. No claim of viral probability is made by this increment.
