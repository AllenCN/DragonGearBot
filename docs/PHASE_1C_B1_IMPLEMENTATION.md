# Phase 1C-B1 implementation evidence

Date: 2026-12-31. Version **0.3.0**, unchanged. Delivered for offline review: separate SQLite character registry, strict versioned normalized codec, trusted local operator registration/revocation, owner-scoped roster/selection/resolution/manual refresh and standalone plural `characters` CLI. **B11 user-run acceptance pending.** No live Sheets/Discord operation, external key read, production character registry, macro database opening, bot log/config change, staging/commit/tag/push, release/deployment or B2/C work.

## Baseline and gate matrix

Protected HEAD and v0.3.0 target **ddbb5b79a765f6befdebdd09f0a693919c92624f**, actual annotated tag object **531e622b5fb83c3371473521071ea6b0ab762761**. Master,57 tracked files, one existing remote, empty staged/tracked diffs; only expected excluded private Phase1B input untracked. No applicable AGENTS.md in checked ancestors/source/tests/docs. Before edits **2,432 passed in10.58s**, no failures/skips, one known Google warning. All accepted test/fixture bytes retained, including1,495 prior/5521C-A/385A-R cases. No baseline assertion adjustment, skip or deletion. Remote state not fetched; pushed baseline is supplied user evidence, local refs/config independently preserved.

Private exact before/after file-set/SHA256 inventories include ignored/untracked material, ten prior environments, data/logs/config, all Git metadata and original DiceGear. No reset/stash/checkout/clean, remote operation or installation in protected environments. Original/reconciliation/acceptance/closeout evidence and exact extraction mapping remain byte-identical. Existing source model/extractor/validator/service/formatter and Sheets transport/auth/client/reference/detection untouched.

| Gate | Offline result / evidence |
|---|---|
| B01 | Pass: correct protected baseline,2,432 preflight,57 baseline files and all accepted tests/pins preserved |
| B02 | Pass: exclusive init, separate marker/schema1, no implicit creation/repair, wrong/empty/macro-like/unknown/corrupt/WAL files rejected; synthetic alias/hardlink/permission guards, FK, busy and commit rollback |
| B03 | Pass: all four ready profile round trips, strict exact JSON/type/enum/text/time/size checks, unavailable/zero/Pact N/A, metadata corruption and codec failure closed, no dice evaluation |
| B04 | Pass: canonical refs, global source/per-owner alias constraints, duplicate precheck and transactional race recheck, unsigned TEXT identities, ready-only registration, no partial record/auto selection or foreign lookup leak |
| B05 | Pass: two owners/two guilds plus DM, idempotent select/clear, no fallback, owned FK/cascade, cached byte-preserving reads, reopen and fresh-process persistence |
| B06 | Pass: same-profile atomic replacement, source/owner/alias/UUID stable, captured active target despite selection change; accepted extractor integration with fake transports/four reads, no network under write lock |
| B07 | Pass: every existing typed Sheets category, unsupported/invalid/blank/drift, payload/last-success preserved, sticky access suspension versus auth failure, recovery and commit-failure/outcome-not-recorded behavior |
| B08 | Pass: deterministic interleavings across independent SQLite connections, newer success/failure/suspension/interruption defeats older result; revoke/re-register/new UUID/no resurrection, pending retry/overflow, select/revoke ordering and rollback |
| B09 | Pass: commands/flags/codes2..9, no raw args/path/source/error echo, bounded roster/stored show/status, legacy-terminal Unicode escape, fresh-process no optional/runtime startup, base-only cached CLI with Google absent |
| B10 | Pass: final2,623 full;1,128 independently installed character/lifecycle;191 base lifecycle;114 base dice; checks/preservation/hygiene below |
| B11 | **Pending separate user-run local operator acceptance; not executed by agent** |

No source/test repair outside B1 scope. Development found Python3.10 lacks newer SQLite error-code exports; new storage code uses primary5/6 where available plus exact engine busy constants, with safe categories. One new oversize-JSON test initially generated a Windows-too-long pytest environment label; short explicit test IDs preserve that test. The new fresh-process cached-show check caught legacy cp1252 Unicode output failure; final CLI escapes unencodable display codepoints and reapplies output budget, preserving stored Unicode. These were new implementation/test-development corrections, not baseline changes or unresolved failures. All final runs pass without suppression.

## Architecture, policies and exact schema

See [CHARACTER_REGISTRY_SCHEMA.md](CHARACTER_REGISTRY_SCHEMA.md) for exact DDL, decimal application ID, all JSON members/types/bounds, transactions, errors, CLI and security limitations. Fixed application_id0x44474348 (DGCH), SQLite user_version1, JSON schema1 independent of app version. Inline non-null snapshot ensures exactly one current payload. Registrations unique source and owner/alias, UUID4 OS entropy, canonical unsigned snowflakes TEXT. Selections owner/kind/key composite PK and owner/registration FK cascade; DM empty-string sentinel. No macro schema extension/migration, history, grant-only row or profile tables.

`OperatorLifecycle` accepts source only for register and exposes revoke/alias refresh. `OwnerLifecycle` requires explicit validated owner/context and has no arbitrary register/source/transfer/revoke endpoint. Missing versus foreign is constant not_found; source is private row metadata, omitted from JSON and public owner projections. Public body is a source-redacted immutable model; no storage handle/connection/raw row returned. B2 must authenticate identities from the real Discord author/guild or DM, not CLI arguments. CLI OS access is trusted operator authority, not Discord administrator rights or Viewer sharing.

Ready normalized data is encoded with a static explicit field registry, deterministic exact JSON,256KiB maximum, strict decode/semantic validation and canonical UTC timestamps. Reconstruct private source from row; discard arbitrary workbook title in favor of constant Stored character. Strictly reject embedded source-ID text, unsafe/formula/error/contact/link/control values, unknown/duplicate keys, nonfinite/type/version/metadata/identity faults. Preserve ordered tuples, enum/resource variants, optional None/false/zero, distinct base/effective values, reported discrepancies and all four textual ranks/inert dice. No gameplay rule engine, formula execution, reroll or player/raw-grid import.

Init alone creates using exclusive private file in existing parent. Known macro paths/same-file aliases, hardlinks, symlink/reparse/URI/UNC/alternate-stream forms rejected as practical. POSIX private modes enforced; Windows ACLs require operator manual restriction, not claimed audited/encrypted. Existing-file100-byte SQLite marker/version/journal header is checked before SQLite open; normal writes first read-only validate then revalidate under transaction. Foreign/unknown/WAL/corrupt DB never silently migrated/repaired. Foreign keys and trusted_schema=OFF each connection, rollback journal/delete, bounded busy timeout5s, parameterized SQL and closed/rolled-back short transactions. Read-only operations use mode=ro and do not mutate. Filesystem checks cannot provide a general hostile-filesystem sandbox or eliminate every replacement race; trusted local OS boundary remains.

Registration checks conflict before credentials/read, reads existing preview API once outside write transaction, requires ready matching source, then rechecks/encodes/inserts atomically. No selection automatically. Revoke owner-qualified cascades all contexts, including suspended or bad payload with valid structure; logical removal is not forensic erasure from pages/journals/backups. Select verifies owner, availability and strict decode; no default/cross-context fallback.

Refresh starts by atomically incrementing bounded generation and pending_or_interrupted marker, capturing immutable target; Google read occurs with no DB transaction held. Final CAS only latest-started same existing registration can commit whole success or failure/suspension. Revoke/re-register cannot revive old ID or selections. Changing active context cannot redirect captured read. Confirmed inaccessible_or_not_found alone suspends; auth/config/dependency/API/network/response/unsupported/core-invalid/not-ready/template-change failure preserves payload/time and explicit stale status, never clears prior suspension. Only committed same-profile ready refresh restores use. Pending process interruption retains last completed result; explicit retry supersedes. Failed storage cannot guarantee durable recording of observed access loss; response8 contains no candidate and says outcome not recorded. No automatic retry, recovery, TTL, refresh or admin unsuspend bypass.

Show labels stored last-known-good/time/status/read-only resources; suspended body/select blocked but metadata/clear/recovery allowed. List first50 with total/truncation, alias still addressable. Max65536 characters including status/header/legacy-terminal escapes and explicit clipping. Existing `sheets preview` still says no data saved; inspect keeps Character import: Not implemented. No-argument bot startup/dice/macro/DM behavior unchanged.

## Environment and final executed verification

New ignored `.venv-phase1cb1` (full/dev/sheets) and `.venv-phase1cb1-base` (base/dev), previously absent, CPython3.10.8, system site disabled; user site disabled in children. All40 accepted full runtime/dev distributions and22 base subset reused exactly from verified local wheelhouse/private constraints. Direct pins py-rolldice0.4.0, discord.py2.3.1, pytest9.0.2, google-api-python-client2.170.0, google-auth2.32.0, requests2.32.3; setuptools65.5.1/wheel0.45.1 build tools and pip22.2.2 bootstrap. No new dependency, lockfile, declaration/version or index/network access. All prior environments unchanged.

Updated application built privately as dragongearbot-0.3.0-py3-none-any.whl from copied pyproject/runtime sources, no root egg-info/build writes. Final wheel installed/reinstalled **only in the two new environments**, after corrections. External-cwd import/version checks confirm0.3.0 and each own Lib/site-packages/dragongear/characters/lifecycle.py. All36 packaged/installed Python modules match accepted working bytes; only runtime package and expected dist-info packaged. Base independently lacks Google client;191 new tests exercise actual installed local lifecycle/CLI without it. No stale source/wheel masking.

All children strip DRAGONGEAR_* only from child, clear inherited PYTHONPATH, disable user site/bytecode/plugin autoload/pytest cache, use -B/private TEMP/TMP for synthetic DBs/fixtures and private compilation prefix. Accepted external-network/side-effect traps retained; only Windows asyncio internal loopback allowed. No actual key/token, live bot/Google/Discord, existing logical database or live bot logger used. Manifest hashing of protected bytes is not application database access. No production registry created.

| Final check | Exit | Actual result | Child elapsed |
|---|---:|---|---:|
| Full source suite | 0 | **2623 passed, 1 warning in 18.42s**, no failures/skips | 19.422s |
| Installed character/lifecycle (source path disabled) | 0 | **1128 passed in 13.35s**, no failures/skips | 14.031s |
| Installed new lifecycle/CLI, base without Google | 0 | **191 passed in 9.28s**, no failures/skips | 9.891s |
| Installed dice-only base | 0 | **114 passed in 2.08s**, no failures/skips | 2.719s |
| Full pip check | 0 | Pass | 0.890s |
| Base pip check | 0 | Pass | 0.859s |
| Runtime compileall/private pycache | 0 | Pass | 0.328s |
| Full installed module/version | 0 | Pass | 0.328s |
| Base installed module/version | 0 | Pass | 0.297s |
| Full characters help | 0 | Pass | 0.281s |
| Base characters help | 0 | Pass | 0.250s |
| Full inspect help | 0 | Pass | 0.235s |
| Full preview help | 0 | Pass | 0.203s |
| Base inspect help | 0 | Pass | 0.203s |
| Base preview help | 0 | Pass | 0.203s |
| Base Google absence | 0 | Pass | 0.110s |

2,623 =2,432 preserved baseline +191 new cases.1,128 =937 existing character/reconciliation +191 new;114 and191 base runs are subsets, never additive totals. Only known Google API-core Python3.10 maintenance FutureWarning in full regression; no suppression/upgrade. All final failures/skips zero. Whitespace/source/secret audit and exact preservation pass (including untracked candidates); Git's LF-to-CRLF informational warnings are not failures. No unresolved automated blocker.

Sanitized actual command forms (private wheelhouse/constraints/source/output paths omitted):

```powershell
# Preflight existing release environment, read-only execution.
.\.venv-release-0.3.0\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider
# New environments only, accepted Python3.10.8; no index/download.
python -B -m venv .venv-phase1cb1
python -B -m venv .venv-phase1cb1-base
python -B -m pip install --no-index --find-links '<cached wheels>' -c '<accepted constraints>' setuptools==65.5.1 wheel==0.45.1
python -B -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir '<private output>' '<private source>'
# Same wheel [dev,sheets] full / [dev] base, exact constraints; final app-only reinstall in NEW envs.
python -B -m pip install --no-index --find-links '<cached wheels>' -c '<accepted constraints>' '<private wheel>[appropriate extras]'
python -B -m pip install --no-index --no-deps --force-reinstall '<final private wheel>'
.\.venv-phase1cb1\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider
.\.venv-phase1cb1\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider -o pythonpath= tests/test_characters.py tests/test_character_reconciliation.py tests/test_character_codec.py tests/test_character_registry.py tests/test_character_admin.py
.\.venv-phase1cb1-base\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider -o pythonpath= tests/test_character_codec.py tests/test_character_registry.py tests/test_character_admin.py
.\.venv-phase1cb1-base\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider -o pythonpath= tests/test_core.py tests/test_discord.py
.\.venv-phase1cb1\Scripts\python.exe -B -m pip check
.\.venv-phase1cb1-base\Scripts\python.exe -B -m pip check
# PYTHONPYCACHEPREFIX private in child; external cwd for installed helps/import metadata.
.\.venv-phase1cb1\Scripts\python.exe -B -m compileall -q src
python -B -m dragongear characters --help
python -B -m dragongear sheets inspect --help
python -B -m dragongear sheets preview --help
git diff --check
git diff --cached --name-only
git status --short --untracked-files=all
```

## Exact authored inventory and preservation

**13 authored paths**:2 tracked modifications,11 new. No other application/config/dependency/test-baseline/report edit.

| Modified tracked | Change |
|---|---|
| README.md | Current trusted-local registry scope, usage/privacy/ACL/manual acceptance links |
| src/dragongear/__main__.py | Four-line characters dispatch branch before existing diagnostic/bot routing |

New paths:

```text
src/dragongear/characters/registry_types.py
src/dragongear/characters/codec.py
src/dragongear/characters/registry_store.py
src/dragongear/characters/lifecycle.py
src/dragongear/characters/admin.py
tests/registry_fixtures.py
tests/test_character_codec.py
tests/test_character_registry.py
tests/test_character_admin.py
docs/CHARACTER_REGISTRY_SCHEMA.md
docs/PHASE_1C_B1_IMPLEMENTATION.md
```

Existing private `docs/DRAGONGEARBOT_PHASE_1B_CONTRACT.md` separately untracked/unchanged/excluded. No input contract copied. New ignored B1 environments and private builds/wheels/test DBs/journals/caches/manifest artifacts not candidates. Actual visible changed/untracked paths14 including private input; index empty,57 tracked baseline unchanged in Git. No staging for audit.

Private before/after exact file sets/bytes match for all ten prior environments: .venv1,783 files; .venv-closeout3,089; .venv-phase1b5,048; .venv-phase1b-base3,089; .venv-release-0.2.0 5,160; .venv-release-0.2.0-base3,135; .venv-phase1ca5,174; .venv-phase1car5,174; .venv-release-0.3.0 5,174; .venv-release-0.3.0-base3,215. Data/logs remain one unchanged file each;121 existing Git metadata/config files unchanged. All other pre-existing project bytes/file sets match, including local configuration, all accepted tests/fixtures, schema/build/version/pins/ignore declarations, original characters/Sheets/dice/macro/Discord/config source and every historical report/mapping. No other project edited.

HEAD/master and old refs/remote config unchanged, no Git network operation. v0.2.0 target711a3cc0aca4e277a6508074fab386cfd7fb2928/objectcdf60c2912653e9cb3aa962a8ada7aedba4d1cb3; v0.1.0 targetd5da73152f76b90ded2064f380dea6bf3016573c/object5bd3b361a45351bc75c35718cf7c3fc7f38f5ca6. v0.3.0 target/object as above. Original read-only ../RollBot/DiceGear.py historical/pre/post SHA256:

```text
DBC5E89D407D47E076E15E101A4E8B839CB8394AF8748597568CA38493BD6524
```

All authored tracked/untracked content and final wheel inspected for exact five private reference IDs from excluded input, secret/key/token signatures, personal paths/contact leakage, copied live profiles/raw formulas/grids, temporary/generated/runtime artifacts and whitespace/final-newline/conflict markers. Only synthetic owner/source/model records and necessary sanitized schemas/mappings used. No live data/credential hashes, private paths/manifests or screenshots/transcripts published. No preservation item unverified or scope expansion required.

## Limitations and B11 operator handoff (pending)

Trusted local OS account/CLI/database access, not Discord authentication or a hostile-host security boundary. Windows directory/file/journal ACLs must be restricted and verified by operator; no encryption/ACL audit/forensic-delete guarantee. Portable path identity checks and transactions cannot prevent every external filesystem attack; exact schema1 only, no migration/repair. Header/structure/codec validation deliberately fails closed. JSON text/rank/source-duplication policies are conservative; small coincidental source substrings can be rejected rather than stored. No full Arts vocabulary/rules legality/formula integrity/transactional Sheets snapshot proof. Last-known-good can be stale; confirmed access observation can only suspend durably if final transaction succeeds. Concurrency proved by deterministic independent SQLite connections, not a live multi-user/Discord deployment.

Accepted initial CA11 seven full/one partial and corrected five/five are historical Phase1C-A evidence, not B11. Populated upgraded-D&D/DBZ&D remain synthetic-only by reference role. No new live evidence. B11 is pending user execution **after offline review**, only in a new disposable private character DB outside repo under an existing restricted directory; never macro/production DB. Existing external credentials path only if needed, no key/reference IDs sent to agent, no workbooks/sharing modified. Invent owner1001/1002 and guild2001/2002 for local simulation, not real Discord identity proof.

```powershell
$python = '.\.venv-phase1cb1\Scripts\python.exe'
$db = '<new private disposable database path>'
# If needed for register/refresh only: existing restricted external key PATH.
$env:DRAGONGEAR_GOOGLE_CREDENTIALS = '<existing external credential path>'
& $python -m dragongear characters --db $db init
& $python -m dragongear characters --db $db list --owner 1001
& $python -m dragongear characters --db $db register --owner 1001 --alias blue '<existing populated legacy D&D reference>'
& $python -m dragongear characters --db $db register --owner 1001 --alias indigo '<existing populated SW Gestalt reference>'
& $python -m dragongear characters --db $db select --owner 1001 --alias blue --guild 2001
& $python -m dragongear characters --db $db select --owner 1001 --alias indigo --guild 2002
& $python -m dragongear characters --db $db select --owner 1001 --alias blue --dm
# Run echo $LASTEXITCODE immediately after each command, not only at block end.
```

| B11 case | User-run expected comparison |
|---|---|
| 1 | Init/list empty exit0; separate macro data untouched |
| 2 | Register Blue/Indigo0, two ready cached records, no automatic active context; show/status compare locally to preview |
| 3 | Duplicate source under another alias/owner and duplicate alias/different source7 conflict, no extra record/read |
| 4 | Blank upgraded D&D registration7 registration_not_ready, no row/selection; separate transient preview still incomplete/0 |
| 5 | Exact guild2001 Blue/guild2002 Indigo/DM Blue0; changing/clearing one independent; owner1002 empty/none, cannot show/select owner1001 alias7 |
| 6 | New processes reopen same DB: list/active/status/show persisted, no automatic refresh and same last-read time |
| 7 | Refresh existing alias0 using stored source; new success time/status, multiple contexts share latest snapshot; other alias/context unaffected; no sheet edit needed |
| 8 | Revoke disposable selected registration0 clears all its contexts, other alias unaffected; old show/refresh/select7; optional operator re-register is fresh ID/read/no old selections |
| 9 | Explicit user confirmation no spreadsheets modified and no live macro/config/log/production registry used/modified; cached commands local |

Do not deliberately change sharing or original source data for access-failure tests. Suspension/recovery/drift/corruption/concurrency/rollback are offline-covered; additional live failure tests need separate safe-copy approval. Record only sanitized scenario/category/expected/observed/exit and user no-modification confirmation, not real identifiers, profile values, credentials, private DBs or screenshots. User controls retention/deletion of disposable DB. Stop on live discrepancy for review; no claimed B11 pass yet.

**Stop after B1 offline delivery.** No closeout/release/version/Git action, production registry or bot startup integration, B2 Discord adapters/public sharing, character-aware rolls, automatic refresh, source writeback/resource spending or Phase1C-C work.
