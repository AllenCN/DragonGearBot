# Phase 1C-A acceptance

Date: 2026-12-31. **Functional acceptance complete, including Phase 1C-A-R.** Declared and installed version remains **0.2.0**. This record supersedes the then-pending live status in the preserved [original implementation report](PHASE_1C_A_IMPLEMENTATION.md) and [reconciliation report](PHASE_1C_A_R_IMPLEMENTATION.md); their historical results remain unchanged. See [closeout](PHASE_1C_A_CLOSEOUT.md) for fresh offline checks, preservation and the separate baseline proposal.

## Provenance

The supplied Phase 1C-A closeout contract, section3, is the authoritative sanitized user-run evidence. The user ran the initial CA11 campaign in the installed Phase 1C-A environment, then the five corrected positive previews in `.venv-phase1car` after review. The contract records the reviewing assistant's earlier screenshot evaluation. This closeout agent did **not** execute or independently observe those live commands/screenshots, access Sheets/Drive, or perform an independent Drive audit. No credential, private reference, populated character profile, console transcript or screenshot is reproduced here.

The user explicitly confirmed spreadsheets were unmodified after **both** campaigns. For the final blank-SW reconciliation run, the exit code fell below the screenshot boundary; the user separately confirmed **exit0**. Those confirmations are user evidence, distinguished from fresh offline verification.

## Initial CA11: eight executed scenarios

| Case / role | Expected / observed exit | Historical disposition |
|---|---|---|
| CA11-1 populated legacy D&D, dnd5e_v0_1 | 0 / 0 | Pass: ready for future registration review; multiclass/effective values; unknown slot capacity separate from physical expended marks; Other not Pact |
| CA11-2 blank upgraded D&D, dnd5e_v0_2 | 0 / 0 | Pass: incomplete identity, zero regular/Pact capacities and level; preview only |
| CA11-3 populated SW Gestalt, sw5e_v0_1_1 | 0 / 0 | Pass: shared level/two tracks, system skills, independent Force/Tech |
| CA11-4 blank SW Gestalt, sw5e_v0_1_1 | 0 / 0 | Pass: incomplete identity, zero pools, source HP current10/max6 retained with reported_inconsistency at Combat G6 |
| CA11-5 blank DBZ&D, dbznd5e_v0_1 | 0 / 0 | **Partial, blocker at that time**: SP0/BP1/1/PL60/inert +1d6 displayed, but valid textual Arts ranks K28:N28 were unavailable with invalid_number |
| CA11-6 accessible unsupported workbook | 5 / 5 | Pass: unsupported, missing common tabs, no extraction |
| CA11-7 inaccessible workbook | 3 / 3 | Pass: inaccessible_or_not_found, no character data |
| CA11-8 invalid reference | 2 / 2 | Pass: invalid_reference |

Historical total: **7 full passes + 1 partial, 8/8 executed**. A zero exit did not make every extracted field acceptable. All five positive outputs showed read-only/no persistence; each had nine false instructional custom-row warnings, a nonblocking refinement. Source spreadsheets remained unmodified per user confirmation.

## CA11-R: five corrected positive reruns

Actual execution order:

| Case / role | Observed exit | Accepted comparison |
|---|---:|---|
| CA11-R5 blank DBZ&D (first) | 0 | Recognized, incomplete identity; SP0, BP1current/1max, reportedPL60; Arts C/C/C with independent lookupB and inert +1d6. Four rank invalid_number warnings gone; genuine optional/identity issues retained |
| CA11-R1 populated legacy D&D | 0 | Multiclass/effective values consistent, capacity unknown, physical marks preserved, Other not Pact; legacy limitation and unavailable optional size still reported |
| CA11-R2 blank upgraded D&D | 0 | Incomplete identity; zero regular/Pact capacities, expended/remaining and slot level; genuine optional/identity issues retained |
| CA11-R3 populated SW Gestalt | 0 | Ready for future review, not registered; shared level/two tracks, SW skills, independent pools; no character extraction issues, known Google Python warning only |
| CA11-R4 blank SW Gestalt | **0, user-confirmed** | Incomplete identity, zero pools, source HP10/6 and inconsistency retained; exit separately confirmed because outside screenshot boundary |

**5/5 corrected positive reruns passed.** All showed read-only/no persistence and none of the nine false instructional-row warnings. Legitimate identity, optional availability, legacy limitation and source inconsistency diagnostics were retained. User again confirmed spreadsheets unmodified.

The original three negative live cases were **not rerun** during reconciliation. Their historical passes remain accepted with current offline regression coverage. Eight original scenarios and five repeat runs are separate campaigns, not thirteen independent perfect cases or an unreconciled initial8/8.

## Accepted disposition and limits

The initial Arts blocker and instructional-row refinement are resolved. **CA11 obligations and CAR06 are accepted after reconciliation.** Fresh offline closeout separately verifies 2,432 full cases, 937 installed character cases and114 dice cases; subset counts are not additive. Exact rank, placeholder, resource and read policies remain in [the mapping](CHARACTER_EXTRACTION_MAPPING.md).

Live positive reference roles for upgraded D&D and DBZ&D were **blank templates**; populated versions remain synthetic-only. No claim of live testing every rank/custom configuration, service error, resource mutation, rules legality, formula correctness or transactional consistency. Error4/API-network and error6/required-data adversarial paths remain offline-covered. Textual ranks prove bounded safe labels, not a complete rank vocabulary/order; die text stays inert. Legacy capacity remains unknown, Other not Pact; optional unavailable metadata and blank-SW HP discrepancy are preserved, without source repair. Fixed profiles, conservative headers/text, possible upstream IFERROR masking and the Google Python3.10 maintenance warning remain.

Preview is transient memory-only: no registration, persistent snapshots, selection, synchronization/refresh, Discord character commands, character-aware rolls or resource mutation. Acceptance creates no release, Git baseline or deployment. Phase1C-A including A-R is **complete and baseline-ready for review**; subsequent release/version/Git actions and Phase1C-B/C require separate approval.
