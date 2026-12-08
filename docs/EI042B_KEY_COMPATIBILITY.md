# EI-04.2b-K01 - Personal Developer API key compatibility

## Incident

The operator reported that the hidden credential prompt ended in the generic
stop diagnostic. A personal key was subsequently pasted into the shell and chat.
Treat the exposed key as compromised: revoke it in the Claude Console, review
usage, and create a replacement scoped to the dedicated workspace. Never copy
its value into code, tickets, reports, test fixtures, or this document.

Inspection of PR #14 shows that the local constructor admitted only
`sk-ant-api<digits>-...`. The personal format `sk-ant-usr-...` would fail before
any network request even if entered correctly. Whether the earlier attempt
failed for empty input, format, or another reason has not been established.

## Correction

Accept the personal Developer key format as well as the previously admitted
legacy format. This is a local syntax gate, not proof of authentication or
workspace permissions. Known administrative and OAuth/setup formats remain
rejected; the provider must authenticate and authorize the supplied credential.
The fixed host, TLS, workspace header, preflight, receipt validation, reserve,
financial limits, plan, journal schema and all no-retry guards are unchanged.

Clarify the hidden prompt. For a rejected local format or unavailable hidden
input, give a fixed, non-secret diagnostic. Never print the input or remote
error body. Do not create a second journal or reset the existing one.

## Evidence and operation

Local Linux/Python 3.13.5 validation: 261 distinct tests passed in two
segments (186 before the full-suite execution timeout and 75 in a separate
completed tail suite). The four focused credential tests also passed. No
failures or skips in the counted results; Windows revalidation is pending.

New regressions use only invented strings and mocked transport. They check the
personal format, workspace and key headers, absent secret in repr/body, and
zero network dispatch for blank/invalid input and unavailable hidden input.
Existing administrative-format and hidden-input tests still pass. No real API
key was accessed, no real call was issued and no budget was consumed by this
correction. The Windows operator must verify status of the existing journal
before any new submission. If any attempt exists, inspect and reconcile rather
than submit again. If the report shows zero attempts, no unresolved state, and
no other expenditure occurred in the dedicated workspace, run a single canary
with the newly rotated key. Never supply the key as a PowerShell command.

Sources consulted: official Claude Developer API keys documentation
https://platform.claude.com/docs/en/manage-claude/api-keys and creation guide
https://platform.claude.com/docs/en/get-api-key (08/12/2026).
