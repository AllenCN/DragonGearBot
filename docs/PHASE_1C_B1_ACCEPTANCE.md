# Phase 1C-B1 acceptance

Date: 2026-12-31. **B11: 9/9 passed; Phase 1C-B1 functional acceptance complete.** Version remains **0.3.0**. This current record supersedes the pending B11 disposition in the preserved [implementation report](PHASE_1C_B1_IMPLEMENTATION.md), without rewriting its historical counts or statements. [Closeout](PHASE_1C_B1_CLOSEOUT.md) separately records fresh offline verification and the proposed baseline inventory.

## Provenance and classification

The user supplied and authorized the Phase 1C-B1 Closeout Contract, recording accepted evidence from their December 31, 2026 execution. That sanitized record is the source for this acceptance document. The closeout agent did not independently observe the live commands/screenshots, rerun B11, access Google Sheets/Drive or inspect the disposable registry. User confirmations below are distinguished from an independent filesystem or Drive audit. No credentials, paths, workbook references, character profiles, actual Discord IDs, screenshots or exact live timestamps are reproduced.

| Evidence class | What it establishes |
|---|---|
| User-run B11 live Sheets/local CLI | Registration/refresh against populated legacy D&D and SW5e, blank upgraded-D&D registration rejection, plus local cached registry/selection/revocation checks in the disposable test database |
| Automated offline verification | Synthetic models, fake transports, temporary SQLite, strict codec, failure/suspension/concurrency/rollback, CLI privacy and regression; fresh results in closeout, not live acceptance |
| Historical Phase 1C-A | Earlier transient extraction/preview campaigns, initial seven full/one partial then five corrected positives, original negative passes; unchanged [acceptance record](PHASE_1C_A_ACCEPTANCE.md) |
| Synthetic-only scenarios | Populated upgraded-D&D and DBZ&D lifecycle, adversarial codec/storage, access suspension/recovery, template drift and concurrency; no live execution claimed |

Local CLI `--owner` exercises trusted operator authority. These results do not establish Discord identity binding, live Discord authorization, guild membership or remote multi-user operation; those remain B2 scope.

## Accepted B11 outcomes

| Case | Sanitized user-run evidence | Result |
|---|---|---|
| B11-1 | Disposable registry did not previously exist; schema1 initialized; initial owner roster empty | **PASS** |
| B11-2 | Populated legacy D&D5e and SW5e registered; both usable, normalized stored snapshots displayed correctly, no automatic active selection | **PASS** |
| B11-3 | Cross-owner duplicate source and duplicate owner alias rejected with registration_conflict/7; existing registrations unaffected | **PASS** |
| B11-4 | Blank upgraded-D&D registration rejected with registration_not_ready/7; roster unchanged | **PASS** |
| B11-5 | Independent guild/DM selections; clearing one guild preserved other contexts; cross-owner show/select rejected with not_found/7 | **PASS** |
| B11-6 | Roster and selections survived separate PowerShell sessions/Python processes; original successful-read timestamps preserved | **PASS** |
| B11-7 | Manual refresh succeeded; updated snapshot visible in both referencing contexts, unrelated character unchanged; verification commands exit0 | **PASS** |
| B11-8 | Revoke removed target and dependent selections; unrelated registration/selection preserved; revoked show/refresh/select not_found/7 | **PASS** |
| B11-9 | User confirmed no spreadsheets modified, no production registry created, all registry changes confined to the disposable B11 test database | **PASS** |

An initial incorrect credential path produced missing_invalid_credentials/2. Failed registration attempts left the roster empty. Correcting the operator's credential path enabled registration without implementation changes; no partial registrations or code reconciliation were needed.

Both initial registered snapshots reported refresh never. Cached reads and process reopening preserved their successful-read times. Manual refresh advanced only the targeted record's successful-read time; the unrelated record's time remained unchanged. No exact live timestamps are required to establish these relationships.

Stored snapshot display evidence was captured **before refresh**. Additional legacy resource display evidence was captured **after refresh**: unknown spell-slot capacities remained distinct from physical checkbox counts, with no Pact Magic capability inferred. The SW5e snapshot retained Gestalt progression and independent Force/Tech pools. Revoked registration could not be implicitly recreated by refresh or selection. The existing Google API Python3.10 warning remained nonblocking.

B11-4 proves blank-template **registration rejection**. It does not assert that a separate blank transient-preview command was rerun during B11; earlier blank-preview evidence stays historical Phase 1C-A evidence.

## Disposition and limits

All nine required user-run cases are accepted, with no outstanding B11 acceptance blocker. Fresh automated verification is separate and does not add live evidence. Source-access failure/suspension/recovery, other service errors, corruption, template drift and concurrency remain offline simulations; no deliberate sharing or source-data changes were required. No populated upgraded-D&D/DBZ&D live lifecycle, Discord authorization or resource mutation claim.

Fixed-template/schema/text/formula/IFERROR and nontransactional read limits persist. Legacy capacity can be unknown. Stored snapshots may become stale; remote access loss is not detected until explicit refresh. Operator filesystem permissions and backup privacy remain necessary; logical revoke is not forensic erasure. Python3.10 Google maintenance warning remains. No automatic synchronization, writeback, resource spending or combat automation.

**Phase 1C-B1 is accepted and baseline-ready for review**, not released or deployed. Discord adapter/identity binding and owner-facing commands remain Phase 1C-B2; character-aware dice remains Phase 1C-C. Version/release/Git actions require separate approval.
