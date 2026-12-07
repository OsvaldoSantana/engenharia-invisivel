# EI-03.1 - Scientific research dossiers and computational QA

Status: three pilot research drafts, not scientific approval, production or release. Uses the first three rows of the EI-02.5a research queue at 2026-12-07, tied to candidate hash and selection decision. The gate fails if the upstream candidate, order/decision or research date changes. A changed upstream selection needs an explicit revised dossier, not silent reassignment.

## Research method and results

Five sections manually consulted at OpenStax: University Physics vol. 1 sections 14.1 (hydrostatics), 14.7 (flow resistance), 10.6 (torque), 14.3 (Pascal's principle), and College Physics section 11.5 (work and conservation of energy). Full URLs, section/eq locators and retrieval date in `research/knowledge/pilot01.json`. All are from one publisher; independent corroboration/reviewer still required. Original paraphrases, no reproduced figures. References consulted do not establish an empirical device rating or audience demand. Six claims have the v1 claim contract and review stage `source_matched_by_implementer`; verification_status remains pending. The separate source metadata preserves a retrieval date without inventing an exact timestamp for the foundation source contract.

- Shower: at 0.5 m and 3 m below an atmospheric reservoir free surface, ideal static gauge pressures are 4.905 and 29.430 kPa (rho=1000 kg/m3; g=9.81 m/s2). Equal elevations imply equal static pressure in the same connected fluid, not equal flowing delivery. At zero head the model gives zero gauge pressure. Real installation requires flow/loss model, fittings and pump data. No sizing or installation recommendation.
- Door handle: ideal planar 20 N perpendicular force produces 16 N*m at 0.8 m and 2 N*m at 0.1 m. Radial force produces zero torque. Same required torque, resistance and geometry are assumed for the mechanical advantage comparison; no inference of actual opening effort.
- Hydraulic pistons: ideal force ratio 100 yields 10,000 N at 100 N applied at the small piston; a 0.1 m input displacement gives 0.001 m output; both ideal works 10 J. Equal areas and reversed area ratio are controls. Same-height pressure-increment idealization, negligible losses and incompressibility; displacement calculation is an abstract volume-conservation model, not a full pressure/elevation-dependent trajectory or hardware stroke/capacity. Do not interpret as instructions to lift a vehicle.

## Executable contract and subgate

`ei.knowledge` validates strict field sets, existing claim schema, source link and candidate/decision coverage, allowlisted model/formula pairs, declared conditions and limitations, finite nonnegative SI numbers and independent expected numerical outputs. No eval or dynamically executed model formula. Formula labels are linked to fixed Python calculators. QG-KNOWLEDGE-PACK-CHECK binds a self-check to the artifact hash. Full QG-02, claim approval, production and publication remain blocked. This does NOT verify the semantic truth of free text, confirm a source URL still exists, authenticate a reviewer or prove actual physics outside the stated ideal models. The expected numeric examples and prose were authored by the same implementer. `verify` recomputes the artifact from local inputs, including the selection; a hash alone is not an authorization or signature. No calls to AI vendors, media rendering, data collection or external effects.

## Run

`python scripts/check.py`

`PYTHONPATH=src python -m ei.knowledge --as-of 2026-12-07 --report logs/ei031-knowledge.json`

PowerShell: set `$env:PYTHONPATH = 'src'` before the second command. Report path must be new. Windows/Python 3.12 and CI remain unverified. Reviewers: inspect the five exact sources, assumptions, counterexamples, safety, numerical model/units, and candidate linkage. Attempt unsupported formula, missing/foreign source, altered numeric case, false approval, altered artifact and stale selection. Require a separate independent claim-by-claim judgment; do not mark verified by test count.

## Next

EI-03.2: independent source/claim review protocol, cross-publisher corroboration, adversarial counterexamples, validated handoff to narrative draft generation. EI-04: build offline narrative contracts and controlled provider adapter, then authorize an explicit paid experiment only after a budget and credential are approved. No use of Anthropic balance in EI-03.1.
