# Phase 1C-A closeout

Date: 2026-12-31. **Phase 1C-A, including A-R, complete and baseline-ready for review.** Declared/installed version remains **0.2.0**. Documentation-only closeout; no source/test/dependency/version changes, environment installation/build, live access, staging, commit, tag, push or deployment. Recommended subsequent release **v0.3.0** requires separate explicit approval and isolated release preparation/verification. No release is created here.

## Gate evidence

| Gate | Result | Evidence |
|---|---|---|
| AC01 | Pass | Exact reviewed16 hashes/status, protected branch/refs,42 tracked baseline files, one unchanged remote, empty index; private pre/post inventories available |
| AC02 | Pass | [Acceptance provenance](PHASE_1C_A_ACCEPTANCE.md): historical7 full/1 partial, corrected5/5, original negatives not repeated, explicit final exit0 and both no-modification confirmations |
| AC03 | Pass | Fresh2,432 full /937 installed /114 dice; metadata, dependency, compilation and help checks below; no failures/skips |
| AC04 | Pass | Runtime/tests/pins/build/version, all eight environments, live configuration/data/logs, historical reports, Git metadata and DiceGear preserved |
| AC05 | Pass | All18 proposed paths reviewed including untracked; private-ID/secret/artifact/whitespace audit; empty index |
| AC06 | Pass | Two new documents plus current README/mapping status only; both historical implementation reports remain byte-identical |
| AC07 | Pass | Exact18-path proposal, three modified tracked/fifteen new; no unauthorized Git/release/runtime operation |

Authoritative live source is section3 of the supplied closeout contract. This agent made no live command, independent screenshot review or Drive audit. The acceptance document separates user confirmations and historical campaigns from fresh offline checks. It supersedes pending status in the unchanged [original implementation](PHASE_1C_A_IMPLEMENTATION.md) and [reconciliation implementation](PHASE_1C_A_R_IMPLEMENTATION.md), retaining their counts, partial result and historical stale-wheel setup incident.

## Starting state and fresh verification

Repository branch **master**, one existing remote,42 tracked baseline files. HEAD and v0.2.0 target `711a3cc0aca4e277a6508074fab386cfd7fb2928`, annotated object `cdf60c2912653e9cb3aa962a8ada7aedba4d1cb3`. v0.1.0 target `d5da73152f76b90ded2064f380dea6bf3016573c`, annotated object `5bd3b361a45351bc75c35718cf7c3fc7f38f5ca6`. Both objects verified annotated tags. Index empty. Initial exact status:16 accepted authored paths (3 modified tracked/13 new) plus one unchanged excluded private input. All16 digests match the available final reconciliation manifest; no historical-manifest limitation or unexpected divergence. No applicable AGENTS.md found in checked ancestors/project source, tests or docs.

Fresh execution reused `.venv-phase1car` and `.venv-release-0.2.0-base` **read-only**, CPython3.10.8. No new environment, package resolution/install/build, network or system/site change. The40 accepted runtime/dev versions match prior observed resolution exactly, without a new lockfile. Verified pyproject unchanged: Python>=3.10, py-rolldice0.4.0, discord.py2.3.1, pytest9.0.2; optional google-api-python-client2.170.0/google-auth2.32.0/requests2.32.3; build setuptools>=65/wheel0.45.1. Existing full build tools65.5.1/0.45.1 preserved; base's existing setuptools63.2.0 was not changed (no build attempted).

Both selected installed package metadata versions are0.2.0, with module locations in their respective `Lib/site-packages/dragongear`. Verified from an external temporary working directory without PYTHONPATH; every installed full-environment runtime Python file matches current accepted source bytes. Installed character tests override pytest source pythonpath; no stale wheel masking. Base has no googleapiclient, yet current-source inspect/preview help succeeds via child-only PYTHONPATH. No bot launch or authentication.

| Fresh check | Exit | Actual outcome | Child elapsed |
|---|---:|---|---:|
| Full source regression | 0 | **2,432 passed in10.60s**, no failures/skips; one known warning | 11.485s |
| Independently installed character suites | 0 | **937 passed in3.96s**, no failures/skips | 4.500s |
| Separate base dice suites | 0 | **114 passed in2.20s**, no failures/skips | 2.812s |
| Baseline byte/collection check | 0 | All v0.2.0 tests/fixtures identical; **1,495 collected in0.51s** | 1.109s |
| Full environment pip check | 0 | No broken requirements found | .860s |
| Base environment pip check | 0 | No broken requirements found | .906s |
| Runtime compileall | 0 | Private temporary pycache output | .344s |
| Full/base installed metadata/import | 0 | Version0.2.0, respective site-packages; no auth | .234s / .250s |
| Installed inspect / preview help | 0 | External cwd, source path absent | .235s / .218s |
| Base current-source inspect / preview help | 0 | Child-only source selection, Google absent | .234s / .219s |
| Base Google absence check | 0 | googleapiclient not installed | .109s |
| Final content/whitespace/Git audit | 0 | All18 candidates, no unexpected file, empty index, diff check pass | See preservation below |

Counts are separate:2,432 =1,495 baseline +552 retained Phase1C-A +385 reconciliation;937 and114 are subsets, not additions. No test/fixture/assertion/skip changed in closeout. Known Google API-core FutureWarning about Python3.10 maintenance remains nonblocking; no upgrade authorized. Git's existing LF-to-CRLF informational warnings are not whitespace failures.

Child wrapper removes DRAGONGEAR_* launch variables without logging values, clears inherited PYTHONPATH, disables user site/bytecode/plugin autoload and pytest cache; uses `-B`, private TEMP/TMP for test data and private PYTHONPYCACHEPREFIX for compilation. Accepted synthetic/fake transports, temporary DBs and external network/side-effect traps remain active (Windows asyncio internal loopback permitted). No actual external service-account file, credential/token access, live database opening, bot logs, Sheets/Discord operation or Git network request. GIT_OPTIONAL_LOCKS=0 avoids incidental index refresh writes.

Actual command forms, from project root under that child wrapper (help/metadata use external cwd; private paths omitted):

```powershell
.\.venv-phase1car\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider
.\.venv-phase1car\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider -o pythonpath= tests/test_characters.py tests/test_character_reconciliation.py
.\.venv-release-0.2.0-base\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider tests/test_core.py tests/test_discord.py
.\.venv-phase1car\Scripts\python.exe -B -m pytest --collect-only -q -p no:cacheprovider tests/test_core.py tests/test_discord.py tests/test_sheets.py tests/test_sheets_transport.py
.\.venv-phase1car\Scripts\python.exe -B -m pip check
.\.venv-release-0.2.0-base\Scripts\python.exe -B -m pip check
# PYTHONPYCACHEPREFIX redirected privately in this child.
.\.venv-phase1car\Scripts\python.exe -B -m compileall -q src
.\.venv-phase1car\Scripts\python.exe -B -m dragongear sheets inspect --help
.\.venv-phase1car\Scripts\python.exe -B -m dragongear sheets preview --help
# Base help selects current src only in the sanitized child; no installation.
git diff --check
git diff --cached --name-only
git status --short --untracked-files=all
```

## Semantic preservation and privacy

Read-only review of implementation and passing regression cases confirms four unchanged template IDs: dnd5e_v0_1, dnd5e_v0_2, sw5e_v0_1_1, dbznd5e_v0_1. Inspect retains its original shape-only output and `Character import: Not implemented`; preview is distinct. Scope remains exactly `https://www.googleapis.com/auth/spreadsheets.readonly`; accepted metadata mask, response/timeout/retry bounds, seven226-cell marker ranges per representation (452 total), reused unformatted evidence and one380-cell/8-range extraction batch (SW376/7), max four logical Sheets reads/832 cells excluding retries/auth exchange. No additional probe, Drive, formula execution or write API.

Frozen models are memory-only; effective Combat values remain authoritative, base optional; multiclass versus shared-level Gestalt, incomplete blank identity, optional unavailable versus explicit zero, issue/address/output bounds and exit0/2/3/4/5/6 retained. Checked means expended; legacy capacity unknown and Other not Pact; upgraded zero distinct. Independent SW pools and DBZ SP/BP(D31current/E31max)/reportedPL preserved. Arts K28:N28 independent optional safe text, O28 inert; no vocabulary/rules computation. Exact F43:F51 guarded instruction suppression preserves valid skills, duplicates and meaningful partial diagnostics. No persistence/registration/selection/refresh, Discord/SQLite startup in preview, RNG/reseed, character-aware roll or resource mutation; ordinary bot/dice/macro/DM behavior remains tested.

Private before/after manifests include complete project file sets and SHA-256 hashes, all eight environments, Git metadata/configuration, local configuration/data/logs and original source. Historical reconciliation manifest was available for all16 accepted paths. Only the four documentation paths authorized for closeout differ; all other pre-existing project files, including both historical implementation reports and the two pre-existing Sheets adapter modifications, match exactly.

| Protected location | Unchanged files |
|---|---:|
| .venv | 1,783 |
| .venv-closeout | 3,089 |
| .venv-phase1b | 5,048 |
| .venv-phase1b-base | 3,089 |
| .venv-release-0.2.0 | 5,160 |
| .venv-release-0.2.0-base | 3,135 |
| .venv-phase1ca | 5,174 |
| .venv-phase1car | 5,174 |
| data / logs | 1 each |
| .git metadata/config/objects | 92 |

File sets and bytes match, not merely file counts. Branch, refs, remote configuration/presence and empty staged diff verified before/after. All runtime source/tests, dependency/build/version/config/ignore declarations, historical Phase1A/B evidence and excluded local input remain unchanged. Other projects were not edited. Original read-only `../RollBot/DiceGear.py` historical, pre- and post-closeout SHA-256:

```text
DBC5E89D407D47E076E15E101A4E8B839CB8394AF8748597568CA38493BD6524
```

Every candidate, including untracked files, reviewed for attribution, trailing whitespace, final newline/conflict markers, exact private references from excluded input, tokens/keys/account/path leakage, live identity data and generated artifacts. Authored tests retain intentionally synthetic data/formula strings; no copied live formula/grid/record/transcript/screenshot. Secret-signature and exact private-ID scans pass. No local config/database/log, environment, cache, wheel/build/egg-info, private manifest, external handoff contract or unrelated artifact is a candidate. No protected local material deleted/normalized or ignore rule changed; no staging used for audit.

## Exact cumulative proposal

Starting: **16 accepted authored paths** (3 modified tracked +13 untracked), separate private input excluded. Closeout changes only README and mapping status/links (already in16), and adds acceptance/closeout documents. Final: **18 proposed paths** (3 modified tracked +15 new/untracked); expected eventual tracked total57 =42+15, only after separately approved Git work. Actual visible changed/untracked paths19 includes the preserved excluded private input. Index remains empty.

Modified tracked (3):

```text
README.md
src/dragongear/sheets/templates.py
src/dragongear/sheets/diagnostics.py
```

New authored (15):

```text
src/dragongear/characters/__init__.py
src/dragongear/characters/models.py
src/dragongear/characters/fields.py
src/dragongear/characters/validation.py
src/dragongear/characters/extractors.py
src/dragongear/characters/service.py
src/dragongear/characters/formatting.py
tests/character_fixtures.py
tests/test_characters.py
tests/test_character_reconciliation.py
docs/CHARACTER_EXTRACTION_MAPPING.md
docs/PHASE_1C_A_IMPLEMENTATION.md
docs/PHASE_1C_A_R_IMPLEMENTATION.md
docs/PHASE_1C_A_ACCEPTANCE.md
docs/PHASE_1C_A_CLOSEOUT.md
```

Excluded unchanged visible/untracked input: `docs/DRAGONGEARBOT_PHASE_1B_CONTRACT.md`. It contains private references and must never enter this proposal. No unexpected paths/discrepancies or unresolved gates. Explicit path review is a proposal, not a staging operation.

## Limits and separate release decision

Four fixed profiles only, not arbitrary Sheets, legal-character/rule validation, formula correctness or transactional snapshot consistency. Conservative labels/text/bounded reads and upstream IFERROR masking remain. Populated upgraded-D&D/DBZ&D reference roles are synthetic-only; blank roles verified live. Safe rank labels do not establish a complete vocabulary/ordering; die text never executes. Narrow instructional suppression leaves meaningful partial configurations diagnosable. Legacy capacities/remaining unknown, Other not Pact; optional metadata unavailable and blank-SW HP10/6 discrepancy retained, no source repair. Python3.10 Google warning and all pins preserved.

Initial live7 full/1 partial is historical; corrected positives5/5 and original negative passes accepted as recorded, not new negative executions. Error4/6 adversarial/service paths remain offline-covered. No first-hand live/screenshot/Drive verification is claimed. No unresolved preservation/evidence blocker or scope deviation.

Capability remains transient preview with no persistent snapshot, registration/grants, active per-server/DM selection, manual refresh implementation, synchronization, character-aware Discord commands/rolls or resource mutation. Those are future separately bounded work. **v0.3.0 is recommended only**: separate approval must precede version increment, isolated rebuild/reverification and release evidence; staging, commit, tag, push and deployment need their appropriate explicit authority. Existing v0.1.0/v0.2.0 refs and remote baseline remain untouched. No GitHub release asserted. Stop for user review; no release preparation or Phase1C-B/C.


## Release preparation update — 2026-12-31, verified v0.3.0 proposal

The user separately approved the v0.3.0 release-preparation contract after accepting closeout. **Current declared and both newly installed release-verification versions are0.3.0. The working tree is verified and ready for final review, not released.** Everything above this section is preserved verbatim as historical v0.2.0 closeout evidence, including its test timings, eighteen-path proposal and then-pending release decision. README, mapping, acceptance and original/reconciliation reports retain their historical0.2.0 context unchanged. This update records offline version-only preparation, with no new live acceptance.

### Release gates and exact preparation changes

| Gate | Result | Current evidence |
|---|---|---|
| RP01 | Pass | All18 closeout candidate hashes matched available prior private manifest; exact status/master/42 tracked/one remote/empty index, old annotated objects/targets verified, no existing v0.3.0 tag; private preservation snapshot |
| RP02 | Pass | Sole project-version declaration0.2.0 to0.3.0, otherwise identical packaging bytes; private audited wheel installed into two new isolated environments offline |
| RP03 | Pass | Fresh2,432 full,937 installed character,114 installed dice; versions/provenance, dependencies, compileall and all four installed help checks pass |
| RP04 | Pass | Accepted behavior/live provenance/limits preserved; exact19-path proposal, content and preservation audit, no runtime/test/pin changes |
| RP05 | Pass | This append-only chronological evidence and review-only local baseline/tag proposal; no release or Git mutation |

Exactly **two repository files changed from accepted closeout**:

- `pyproject.toml`: only `version = "0.2.0"` became `version = "0.3.0"`; original line endings and every other byte preserved. No other authoritative package-version declaration found in source/packaging; historical strings and SQLite schema version are not package declarations.
- `docs/PHASE_1C_A_CLOSEOUT.md`: this dated section appended, retaining all earlier bytes/counts/inventory. No new report file, README, source, fixture, test, config or ignore edit.

### Offline wheel, environments and dependency provenance

Created previously absent, already ignored `.venv-release-0.3.0` and `.venv-release-0.3.0-base` with accepted CPython3.10.8; both `include-system-site-packages=false`, user site disabled in children. Existing environments were not reused for installation. Pip bootstrap22.2.2 and cached setuptools65.5.1/wheel0.45.1 in both new environments. Compared with the protected prior dice-only base, the new base explicitly installs the accepted cached build tools (old base setuptools63.2.0/no wheel remains untouched); this does not alter runtime/dev resolution or build declarations.

Reused the verified local wheelhouse and accepted exact private constraints with `--no-index`, no downloads/upgrades/global install. Full40 runtime/dev versions match accepted resolution; base22 runtime/dev versions match its accepted subset without Sheets dependencies. Resolution remains observed verification evidence, not a new lockfile. Direct pins unchanged: py-rolldice0.4.0, discord.py2.3.1, pytest9.0.2, google-api-python-client2.170.0, google-auth2.32.0, requests2.32.3; Python>=3.10, build setuptools>=65/wheel0.45.1 unchanged. Full observed transitive versions match prior release-resolution evidence byte-for-version; private metadata output retains the full inventory without publishing local paths.

Copied only updated pyproject and accepted runtime package files to a private temporary source tree. Built **dragongearbot-0.3.0-py3-none-any.whl**, a pure-Python local verification artifact in a private temporary wheel directory, not a published distribution. Build used no-deps/no-build-isolation/no-index; no source-root egg-info/build output. Seven create/build-tool/build/install commands all exited0 with no stderr warnings. No bit-reproducible-wheel claim.

Wheel audit: exactly31 runtime Python modules, including characters and Sheets, each byte-identical to accepted source; remaining entries are only expected0.3.0 dist-info metadata. Requires-Dist, Provides-Extra, Requires-Python and WHEEL contents match accepted0.2.0 wheel; no console entrypoints added or changed. No tests/docs/private input/local configuration, credentials, runtime data, caches or unrelated files packaged. Source inputs/wheel/candidates scanned against all five actual private standalone reference IDs from the excluded local input, plus secret/artifact signatures; none included. The same final wheel was installed with dev+sheets in full and dev in base, without stale baseline-wheel bootstrap.

External-cwd checks with inherited PYTHONPATH removed verify distribution version0.3.0 and imports from each environment's `Lib/site-packages/dragongear/__init__.py`. All31 installed runtime file bytes in both match current source. Base independently confirms googleapiclient absent. Protected prior corrected/full/base installations remain0.2.0 and unchanged; no force reinstall or metadata write there.

### Fresh v0.3.0 checks

| Check | Exit | Actual result | Child elapsed |
|---|---:|---|---:|
| Full source suite, new full environment | 0 | **2,432 passed in9.44s**, no failures/skips, one known warning | 10.250s |
| Installed character suites, source pythonpath disabled | 0 | **937 passed in3.74s**, no failures/skips | 4.281s |
| Installed dice suites, new base, source pythonpath disabled | 0 | **114 passed in2.13s**, no failures/skips; no source-relative failure | 2.687s |
| Baseline integrity/collection | 0 | v0.2.0 test/fixture bytes unchanged;1,495 collected in0.52s | 1.312s |
| Full/base pip check | 0 /0 | Both No broken requirements found | .813s /.797s |
| Full/base metadata/import | 0 /0 | Installed0.3.0, correct respective site-packages | .234s /.250s |
| Full inspect/preview help | 0 /0 | External cwd, no auth/source masking | .188s /.203s |
| Base inspect/preview help | 0 /0 | External cwd, Google absent, no auth | .250s /.250s |
| Base Google absence | 0 | No Sheets client installed | .125s |
| Compileall runtime source | 0 | Private pycache output | .344s |
| Content/whitespace/preservation/Git | 0 | Exact19 candidate set; all protected file sets/bytes unchanged; empty index; diff check passes | Final private audit |

2,432 =1,495 baseline +552 retained1C-A +385 reconciliation;937 and114 are independent subset runs, not additive totals. All test/fixture bytes match closeout; accepted narrow numeric-rank expectation corrections remain historical and receive no new edits. Existing missing-optional-dependency, fresh-process/no-argument dispatch, dice/macro/DM and no-I/O tests pass. Only expected Google API-core Python3.10 maintenance FutureWarning remains; no suppression or upgrade. Git's existing LF-to-CRLF informational warnings do not fail diff checks. No unexpected test/package/pin discrepancy or unresolved blocker.

Children remove DRAGONGEAR_* launch variables without printing values, clear inherited PYTHONPATH, disable user site/bytecode/plugin autoload, use -B/no pytest cache, private TEMP/TMP for fixtures and private compilation prefix. Network/side-effect traps and fake transports remain active; only permitted internal Windows asyncio loopback. No actual bot launch, Google access, external credential file read, live database opening or bot log write. No acceptance rerun, network Git, index access for staging or remote operation.

Sanitized actual command forms (private build/cache/constraints paths are placeholders):

```powershell
# New environments only, using accepted Python3.10.8.
python -B -m venv .venv-release-0.3.0
python -B -m venv .venv-release-0.3.0-base
# For each new environment only:
python -B -m pip install --no-index --find-links '<cached wheelhouse>' -c '<accepted constraints>' setuptools==65.5.1 wheel==0.45.1
# Build privately, then install the SAME wheel with [dev,sheets] / [dev].
.\.venv-release-0.3.0\Scripts\python.exe -B -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir '<private wheels>' '<private source>'
python -B -m pip install --no-index --find-links '<cached wheelhouse>' -c '<accepted constraints>' '<final wheel>[appropriate extras]'
.\.venv-release-0.3.0\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider
.\.venv-release-0.3.0\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider -o pythonpath= tests/test_characters.py tests/test_character_reconciliation.py
.\.venv-release-0.3.0-base\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider -o pythonpath= tests/test_core.py tests/test_discord.py
.\.venv-release-0.3.0\Scripts\python.exe -B -m pip check
.\.venv-release-0.3.0-base\Scripts\python.exe -B -m pip check
# Compile prefix redirected privately in this child.
.\.venv-release-0.3.0\Scripts\python.exe -B -m compileall -q src
# For EACH new interpreter, absolute path from external working directory:
python -B -m dragongear sheets inspect --help
python -B -m dragongear sheets preview --help
git diff --check
git diff --cached --name-only
git status --short --untracked-files=all
```

### Preservation, final proposal and review-only handoff

Private before/after inventories prove every pre-existing project file outside the two authorized files retains its bytes/file set, including untracked candidates, all source/tests, README/mapping/acceptance and original/reconciliation reports, config/build/dependency/ignore declarations, root generated metadata and private input. All eight original environments retain exact file sets/bytes: .venv1,783; .venv-closeout3,089; .venv-phase1b5,048; .venv-phase1b-base3,089; .venv-release-0.2.0 5,160; .venv-release-0.2.0-base3,135; .venv-phase1ca5,174; .venv-phase1car5,174. Live data/logs remain one unchanged file each; all92 Git metadata/config files unchanged. New two ignored release environments and private artifacts are excluded. No work in other projects. Original DiceGear historical/pre/post SHA-256 remains `DBC5E89D407D47E076E15E101A4E8B839CB8394AF8748597568CA38493BD6524`.

HEAD/master, one unchanged remote and old annotated targets/objects remain exactly as listed in the historical starting-state section. No v0.3.0 Git tag exists. Index empty. All proposed tracked/untracked content reviewed for private IDs, tokens/keys, actual contact/personal paths, live records/formulas/grids and generated/runtime artifacts; synthetic fixtures remain permitted. Untracked-aware whitespace/final-newline checks and git diff --check pass, no staging used for audit. No unexpected files or scope deviations; no secret/data hash or private manifest published.

**Exact cumulative proposal19 paths: four modified tracked plus fifteen new authored.** Expected eventual tracked total57 if separately approved. Visible changed/untracked entries20 include the one excluded private input. Eighteen starting paths above remain the historical closeout inventory; adding pyproject is the only new candidate path.

Modified tracked (4):

```text
README.md
pyproject.toml
src/dragongear/sheets/templates.py
src/dragongear/sheets/diagnostics.py
```

New authored (15):

```text
src/dragongear/characters/__init__.py
src/dragongear/characters/models.py
src/dragongear/characters/fields.py
src/dragongear/characters/validation.py
src/dragongear/characters/extractors.py
src/dragongear/characters/service.py
src/dragongear/characters/formatting.py
tests/character_fixtures.py
tests/test_characters.py
tests/test_character_reconciliation.py
docs/CHARACTER_EXTRACTION_MAPPING.md
docs/PHASE_1C_A_IMPLEMENTATION.md
docs/PHASE_1C_A_R_IMPLEMENTATION.md
docs/PHASE_1C_A_ACCEPTANCE.md
docs/PHASE_1C_A_CLOSEOUT.md
```

Separate unchanged visible/untracked/excluded input: `docs/DRAGONGEARBOT_PHASE_1B_CONTRACT.md`. No handoff contract, local configuration/database/log, environment, wheel/build/cache/egg-info, private manifest, credential or unrelated artifact belongs in the proposal.

Live evidence remains [accepted historical CA11 seven full/one partial plus corrected five/five](PHASE_1C_A_ACCEPTANCE.md), final blank-SW exit0 and both no-modification statements user-confirmed; original negative5/3/2 not repeated. Version-only package verification adds no live evidence or independent Sheets audit. Four fixed profiles and read budgets, effective reported values, multiclass/Gestalt, incomplete identity, zero/unknown resources, legacy limitations, independent system pools/BP orientation/PL, textual ranks/inert die, guarded custom rows and genuine diagnostics unchanged. Populated upgraded-D&D/DBZ&D remain synthetic-only; conservative schema/text/rank/IFERROR/nontransactional limits and Python3.10 warning persist. No registration/persistence/selection/refresh/Discord character-aware rolls or mutation.

Proposed subsequent local baseline values **for review only**, not executed:

- Commit message: `Complete DragonGearBot Phase 1C-A character preview`
- Annotated tag: `v0.3.0`
- Tag message: `DragonGearBot Phase 1C-A accepted baseline`

No new commit SHA exists or is claimed. **Stop with verified v0.3.0 working tree for final review.** Staging, commit, tag and later push need separate appropriate approval. No remote change, fetch/push, GitHub/PyPI publication, deployment/restart, live access or Phase1C-B/C work.
