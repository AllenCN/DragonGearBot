# DragonGearBot Phase 1B accepted evidence

Recorded for the Phase 1B closeout, 2026-12-29. **Phase 1B / 1B-R accepted; B12 complete, 8/8 user-run functional outcomes passed.** The verified working-tree package version remains **0.1.0**. No release, version bump or new Git baseline is implied.

## Provenance and chronology

The closeout contract supplies the sanitized B12 record and user confirmation. The user ran the **actual standalone DragonGearBot diagnostic**, using the existing isolated Phase 1B environment, dedicated service account, external credentials and Viewer sharing. This is distinct from:

1. The earlier separately authorized Sheets connector reconnaissance that supplied reconciliation markers. That was not execution of DragonGearBot's service account.
2. Offline automated suites using synthetic workbooks, fake transport and credentials stubs. Those are not live acceptance.
3. This closeout agent's fresh offline verification and before/after preservation checks. The agent did not run live Google/Discord diagnostics or inspect/open a real key.

The original screenshots/terminal transcripts were not provided to this closeout context or independently inspected. They are deliberately not requested, copied or embedded: they contain full references and a local credential path. The contract states that seven listed exits were visible in screenshots; the blank SW5e screenshot showed recognition but did not show its completed exit output. The user subsequently **explicitly confirmed blank SW5e exit 0**. This document records that reported provenance rather than claiming direct visual verification. Individual execution timestamps are not supplied and are not inferred.

## Accepted user-run B12 matrix

| Case | Expected classification/category | Expected exit | User-reported observed classification/category | Observed exit | Result |
|---|---|---:|---|---:|---|
| B12-01 — populated legacy D&D | recognized, `dnd5e_v0_1` | 0 | recognized, `dnd5e_v0_1` | 0 | Pass |
| B12-02 — blank upgraded D&D | recognized, `dnd5e_v0_2` | 0 | recognized, `dnd5e_v0_2` | 0 | Pass |
| B12-03 — populated SW5e Gestalt | recognized, `sw5e_v0_1_1` | 0 | recognized, `sw5e_v0_1_1` | 0 | Pass |
| B12-04 — blank SW5e Gestalt | recognized, `sw5e_v0_1_1` | 0 | recognized, `sw5e_v0_1_1` | 0, explicitly user-confirmed | Pass |
| B12-05 — blank Stranger Worlds DBZ&D | recognized, `dbznd5e_v0_1` | 0 | recognized, `dbznd5e_v0_1` | 0 | Pass |
| B12-06 — unrelated accessible spreadsheet | unsupported | 5 | unsupported, missing required common tabs; no template ID | 5 | Pass |
| B12-07 — unshared/inaccessible spreadsheet | `inaccessible_or_not_found` | 3 | `inaccessible_or_not_found`, sanitized error | 3 | Pass |
| B12-08 — invalid non-Sheets URL | `invalid_reference` | 2 | `invalid_reference`, sanitized error | 2 | Pass |

**Five reference workbooks recognized, four supported template IDs verified, all three negative cases passed: 8/8.** The user explicitly confirmed **no spreadsheets were modified**. No workbook IDs/URLs, personal values, raw formulas, service-account emails, tokens, key material, credential paths, screenshots or transcripts are included.

## Observations and limits of the live evidence

- The five supported diagnostics reportedly displayed the expected system/template, recognized status, concise structural evidence, `Access: Read-only` and `Character import: Not implemented`.
- The unrelated workbook reported missing common tabs, no template ID and exit 5. The inaccessible case returned sanitized failure without claiming whether a workbook exists. Invalid input returned before the Google dependency warning appeared.
- The existing Google API-core Python 3.10 FutureWarning appeared on actual Google-backed diagnostics and did not prevent acceptance. No warning/dependency remediation is authorized by closeout.
- User confirmation of no sheet modifications is separate from automated read-only-scope/no-write tests and current local file-preservation evidence. Screenshots alone do not independently measure every HTTP call, scope or local file write. Offline transport/CLI tests support no Discord/SQLite initialization and restricted requests.
- API-disabled, quota, transient, timeout and other authentication/response failures retain offline coverage. They are **not** all claimed induced live by these eight cases. The external-key/Windows ACL setup remains the user's responsibility and was not audited through credential access by this agent.

## Offline evidence, separately counted

| Evidence | Provenance/result |
|---|---|
| Original Phase 1B | Historical 237 tests (114 baseline + 123 initial Phase 1B), before reconciliation expansion. |
| Phase 1B-R | Historical 1,495 tests (237 retained + 1,258 added regression cases); supplied marker reconciliation and five sanitized analogs. |
| Fresh closeout full suite | **1,495 passed in 5.91s**, zero failures/skips; existing tests unchanged. |
| Fresh dice-only baseline | **114 passed in 2.08s**, zero failures/skips; optional Google package absent in the base environment. |
| Packaging/compile | Both pip checks, temporary-cache compileall and help in both selected environments returned 0; package version 0.1.0 and accepted direct pins verified. |

These are offline closeout results, not additional live B12 cases or a combined live/automated total. See [PHASE_1B_CLOSEOUT.md](PHASE_1B_CLOSEOUT.md) for commands, timings, inventory, hygiene and preservation. Historical reports remain linked with chronological acceptance updates, preserving their original 237 and 1,495 records.

## Accepted scope and remaining limitations

Delivered capability is **standalone read-only Sheets connectivity and structural detection**, not character importing/validation/persistence, resource calculation/synchronization, gameplay automation or sheet-connected Discord commands. English, observed-version-specific layouts and exact structural labels may reject unknown/custom/future revisions. Named-reference checks do not certify named-range definitions or formula mathematics. Viewer access is workbook-level, not per-Discord-user authorization.

The seven disjoint probes request at most **226 cells/mode / 452 total**, one metadata plus at most two value batches before bounded retries. No full-grid/Drive discovery, broader scopes or writes. Existing external-key storage requirements, Windows ACL responsibility, transport timing/proxy limitations, Python 3.10 maintenance warning, resolved-but-unlocked transitives and py-rolldice license metadata discrepancy remain accepted disclosures.

Functional B12 acceptance is complete. The closeout deliverable is a **reviewed working-tree proposal**. Version remains 0.1.0; v0.2.0 is recommended only for a subsequent explicitly approved release/package verification and Git action. No staging/commit/tag/push/deployment/version change or Phase 1C is authorized by this evidence.
