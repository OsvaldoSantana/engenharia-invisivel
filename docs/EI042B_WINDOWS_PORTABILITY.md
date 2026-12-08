# EI-04.2b-W01 - Windows checkout portability regression

## Incident and root causes

2026-12-08: the operator reported a Windows PowerShell 5.1 / Python 3.13 checkout of PR #13. Dependencies installed successfully. The offline suite stopped with `stale selection` in five class setups (knowledge, scientific review, narrative, provider, live pilot), `WinError 32` in the foreign-schema SQLite test, and one optional sklearn skip. The QA guard stopped before journal initialization, credential prompt or paid submission. No provider call by that execution. The exact original checkout line-ending settings were not supplied.

Reproduced on Linux with the exact PR #13 tree `af232d96fd0bf90f5c8a2c8cf8bae9812f55ad5d`: converting only `assessments01.json` LF to CRLF changes the first decision from `SEL-a14a6714988dac45dcfe1fe0` to `SEL-50439d4dffa4a7a7209a68e4`, even while the candidate hash stays equal. Knowledge build raises `stale selection`. The file-byte provenance chain is sensitive to Git checkout conversion. The SQLite test used a connection context manager that commits/rolls back but does not close the connection. NTFS rejects deletion of the still-open database.

## Correction

- `.gitattributes` uses LF for Git text checkouts; binary assets remain auto-detected.
- `repository_text_bytes()` normalizes only CRLF to LF for UTF-8 repository text inputs in radar, market, duplicate screening and selection. No whitespace stripping, BOM removal or semantic JSON reformatting; invalid UTF-8 or bare CR fails. Existing LF identifiers are preserved. Hashes of binary assets, provider response bytes and external billing documents are unchanged; do not use this helper for those.
- Close the foreign-schema test connection explicitly and assert immediate removal after rejection; do not change the production schema guard.
- Two regression tests: equivalence of LF/CRLF, detection of a true content edit and invalid encodings; copy repository inputs into a temporary isolated root, compare seven canonical hashes from market through the actual live plan against the frozen original PR #13 LF values. Those frozen values are a regression baseline: intentional revisions of the input corpus or pipeline require an explicit documented baseline/version update, not blind regeneration.

## Evidence

Linux / Python 3.13.5. The initial concurrent runs were terminated by the execution time limit; the observed partial CRLF log had 182 distinct successful test IDs through panel. Completed the remaining 77 separately. LF completed in groups of 198, 59 and 2; all 259 distinct test IDs passed. The LF and CRLF sets of successful test IDs were checked to be identical, with no failures or skips in the counted groups. This is LF/CRLF emulation in Linux, not a Windows execution. Existing Windows run used Python 3.13 and skipped optional TF-IDF (sklearn not required for pilot). Live plan hash unchanged: `0e015d61b9171092074b32c05a6903f4979b1ea78f61a65a762d27693c177662`. No live transport, no credential access, no journal initialization, no spending, no release. Budget authorization, dates and submission code unchanged. Actual Windows confirmation remains required; independent review and CI remain pending.

## Acceptance and operator procedure

Check out the correction PR in the existing clean clone; use the installed `.venv` Python; `python scripts/check.py`. Do not bypass errors. An explicitly optional sklearn skip is acceptable for the canary; do not represent it as a successful executed test. Check actual interpreter and commit. If the suite passes and no prior pilot state exists, confirm dedicated workspace ID (`wrkspc_...`) and no prior pilot initialization/attempt, then follow `docs/EI042B_LIVE_PILOT.md` init and single canary commands. If a journal already exists, inspect `status` and reconcile rather than initialize a new one. No automatic remaining calls, no secret in a log or chat. Compare the first real report with attributable billing evidence and independent factual review. Do not assume that a valid local test proves a real provider response or a charge.
