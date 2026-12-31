# Phase 1C-A-R offline reconciliation evidence

Date: 2026-12-31. Version **0.2.0**. CAR01–05 pass offline. **CAR06 / CA11-R is pending user-run acceptance**. No live Sheets/Drive/Discord operation, credential-file read, spreadsheet change, persistence, gameplay calculation or subsequent phase work occurred. Nothing staged, committed, tagged, pushed or deployed. This report does not close out Phase 1C-A or authorize a release.

## Starting state and historical live evidence

HEAD and `v0.2.0^{commit}` remained `711a3cc0aca4e277a6508074fab386cfd7fb2928`; annotated tag object `cdf60c2912653e9cb3aa962a8ada7aedba4d1cb3`. Branch master, one existing remote, 42 tracked baseline files, empty index. Initial status matched the reviewed 14 authored Phase 1C-A paths exactly, plus the unchanged excluded `docs/DRAGONGEARBOT_PHASE_1B_CONTRACT.md` containing private references. All 14 authored hashes matched the prior final audit. No applicable AGENTS.md found in checked ancestors or project source/test/doc directories. No reset, stash, checkout or Git network operation.

Preflight: **2,047 passed in 8.37s**, no failures/skips, using the existing Phase 1C-A environment read-only. Its one Google API-core Python 3.10 support FutureWarning is unchanged. All accepted v0.2.0 test/fixture bytes match Git; collection confirms **1,495** baseline cases, including **114** dice cases. Private before/after inventories cover project files, seven protected environments, data/logs, Git configuration and original DiceGear source. No private contents or hashes of live data are published.

The supplied reconciliation contract records the following **historical user-run** initial CA11 results, not agent execution or corrected reruns:

| Case | Role | Exit | Initial result |
|---|---|---:|---|
| CA11-1 | Populated legacy D&D | 0 | Pass: multiclass/effective values, physical marks versus unknown capacity, no inferred Pact |
| CA11-2 | Blank upgraded D&D | 0 | Pass: incomplete identity, explicit zero regular/Pact capacity and level |
| CA11-3 | Populated SW Gestalt | 0 | Pass: shared character level, two tracks, system skills, separate pools |
| CA11-4 | Blank SW Gestalt | 0 | Pass: zero pools, HP current10/max6 preserved with G6 inconsistency |
| CA11-5 | Blank DBZ&D | 0 | **Partial, acceptance blocker**: common preview/BP1/1/PL60/zeroSP/inert +1d6 worked; textual ranks unavailable with invalid_number at K28:N28 |
| CA11-6 | Accessible unsupported | 5 | Pass: missing common tabs, no extraction |
| CA11-7 | Inaccessible | 3 | Pass: inaccessible_or_not_found, no character result |
| CA11-8 | Invalid reference | 2 | Pass: invalid_reference |

Initial total: **7 full passes, 1 partial**, not eight full passes. All five positive previews reported read-only/no persistence. Nine unnecessary instructional custom-row warnings were nonblocking. The user confirmed no spreadsheets were modified; this is user confirmation, not an independent Drive audit. The original Phase 1C-A implementation report remains byte-identical, retaining its historical counts and then-pending CA11 statement.

## Corrections and gates

| Gate | Offline result | Evidence |
|---|---|---|
| CAR01 | Pass | Four independent optional textual Arts labels, fixed existing addresses; bounded safe text; inert die; exact mapping/types/display tests |
| CAR02 | Pass | Nine exact row-specific instructional names, blank G/H/I plus numeric-zero/previously-blank J guards; partial replacements and malformed guards tested |
| CAR03 | Pass | No Sheets/detector/service/CLI changes in reconciliation; unchanged scope/read budgets/exits/side-effect traps and inspect regressions pass |
| CAR04 | Pass | 2,432 full, 937 installed character, 114 separate dice; both dependency checks, compilation, optional-dependency/help and hygiene pass |
| CAR05 | Pass | Mapping and this report, exact inventory, preserved historical evidence and live handoff |
| CAR06 / CA11-R | **Pending** | Five corrected user-run positive previews and no-modification confirmation required |

Previously `Arts.energy/focus/soul/lookup_rank` used numeric annotations and `Reader.number`. They now use **str | None** and `Reader.rank`: optional existing safe text, maximum64 characters, containing at least one Unicode letter. Absent/whitespace-only values yield `optional_unavailable`; invalid scalar/composite, numeric-only/letterless, unsafe or overlength labels yield `invalid_text`, precise cell only. No new issue enum, vocabulary, coercion, truncation, rank ordering or lookup calculation. Each field is independent; optional rank failure alone never causes error6. Transport-invalid composites/nonfinite values still fail4 before extraction. Numeric HP/SP/BP/PL contracts remain unchanged. Formatter applies existing safe-text display/reference redaction to ranks; O28 die remains inert.

Previously unused split instructional phrases were omitted but warned as incomplete custom skills. The mapping now lists exact F43:F51 phrases and provenance. Suppression requires its corresponding normalized phrase and blank G/H/I (including whitespace-only text), plus J numeric zero excluding bool or genuinely absent/None/empty under the prior unused-total policy. Whitespace-only J, numeric text, False, nonzero and malformed values are not zero. Numeric zero/False adjustment is configured evidence, not blank. A complete instructional-name skill imports normally; guard failures retain custom/tier diagnoses and duplicate checks. Standard rows and wrong-row phrases receive no exemption. Existing prefix policy is unchanged. No all-nine dependency, extra Sheet read or adjustment application.

Exact addresses, policies and limitations: [CHARACTER_EXTRACTION_MAPPING.md](CHARACTER_EXTRACTION_MAPPING.md). All four template IDs, exact base-heading checks, metadata mask, read-only scope, timeout/retry/error bounds and accepted detector predicates remain unchanged. Seven marker ranges remain226 cells/mode,452 total; reuse markers plus one extraction batch380/8 or SW376/7, at most four logical reads/832 cells. No dynamic probes, additional resource reads, writes, Dice/Discord/SQLite startup, RNG/reseed, storage or export mechanism.

## Retained and added tests

All **552** Phase 1C-A cases retained, without deletion/skip or general assertion weakening. Only contradictory rank fixture/expectation changes:

- `character_fixtures.py`: populated DBZ K28:N28 numeric1/2/3/4 changed to distinct invented textual `C`, `D+`, `a-b`, `Lookup Z`. Blank DBZ ranks changed from numeric zeros to C/C/C/B; blank die from N/A to inert +1d6 for the required realistic analog. Populated die2d6 and every other field/fixture remain unchanged. This is synthetic fixture data, not a copied live record.
- `test_characters.py`: the one existing resource-mapping tuple assertion changed from numeric1/2/3/4 to the four exact textual fixture labels. Its unequal BP/SP/PL checks remain.

New focused module adds **385** cases. Coverage includes all four rank fields independently: blank/absent, bool/numeric scalars/text, 64/65-character limits, safe compound/Unicode/case/punctuation labels, unsafe/formula/error/link/contact/control inputs, pure composites and transport-invalid values, independent lookup and reference-redacted display. Numeric resources still reject rank text. Die evaluation trap remains active. All nine instructional rows are individually exercised for normalization, blanks/absence, zero types, guard failures, wrong row, standard section, valid-name import, independent replacement, duplicates, old prefix policy and retained HP discrepancy. Five pristine synthetic reference roles have18 standard skills without false instructional warnings. Existing exact request-plan, inspect, exit2/3/4/5/6, negative, fresh-process/no-I/O, privacy and resource semantics tests pass unchanged.

One interim run after dependency bootstrap used the cached Phase 1B application wheel and produced2,423 passes/one failure: fresh-process import could not find `dragongear.characters`. This was a temporary environment setup issue, corrected by installing the new application wheel. No assertion was weakened; final source and installed runs pass. No unresolved automated failure.

## Isolated dependency and execution evidence

New ignored **.venv-phase1car**, CPython3.10.8, `include-system-site-packages=false`, user site disabled. No existing environment installation. Reused all **40 accepted runtime/dev versions exactly**, verified against the prior resolution, plus cached setuptools65.5.1/wheel0.45.1; pip22.2.2 from venv bootstrap. Direct pins remain py-rolldice0.4.0, discord.py2.3.1, pytest9.0.2, google-api-python-client2.170.0, google-auth2.32.0, requests2.32.3. No network, index, upgrades, new dependency or dependency/build metadata edits. Package remains0.2.0.

Built from a private temporary copy of pyproject/src and installed the resulting wheel only in the new environment. Verified actual installed extractor location `.venv-phase1car/Lib/site-packages/dragongear/characters/extractors.py`, version0.2.0, from outside the repository. Installed character tests explicitly override pytest's source pythonpath. Source and wheel bytes match. No root egg-info/build artifacts created.

All children remove DRAGONGEAR_* launch variables only in their own environment, disable user site/bytecode and pytest plugin autoload/cache. Tests retain external network traps and temporary synthetic data. Pip uses no-index, disabled version checks/config/cache. Compile output uses a private temporary pycache prefix. No real key or token needed/read.

| Check | Actual result (all exit0) |
|---|---|
| Preflight | 2,047 passed8.37s; one known warning; no failures/skips |
| Final source full suite | **2,432 passed9.56s**; one known warning; no failures/skips |
| Independently installed character suites | **937 passed3.91s**; no failures/skips |
| Separate accepted-base dice regression | **114 passed2.19s**; no failures/skips |
| New/full and existing/base pip check | Both No broken requirements found |
| Compileall | Pass; private cache, .328s child elapsed |
| Installed preview help/import/version | Pass; external cwd, version0.2.0 |
| Dice-only source preview help | Pass; Google dependency independently confirmed absent, no install there |
| Original baseline tests/fixtures | Byte-identical to v0.2.0; 1,495 collected |
| Content/source/whitespace | Pass, including untracked authored files; no private IDs/tokens/keys/artifacts |
| Git diff --check | Pass; existing LF-to-CRLF informational warnings only |

Sanitized commands (child isolation as above; private paths intentionally placeholders):

```powershell
.\.venv-phase1ca\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider
.\.venv-phase1ca\Scripts\python.exe -B -m venv .venv-phase1car
.\.venv-phase1car\Scripts\python.exe -B -m pip install --no-index --find-links '<cached wheelhouse>' -c '<accepted constraints>' setuptools==65.5.1 wheel==0.45.1
# Bootstrap accepted dependencies, then replace the application with corrected wheel.
.\.venv-phase1car\Scripts\python.exe -B -m pip install --no-index --find-links '<cached wheelhouse>' -c '<accepted constraints>' '<cached baseline wheel>[dev,sheets]'
.\.venv-phase1car\Scripts\python.exe -B -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir '<private output>' '<private source copy>'
.\.venv-phase1car\Scripts\python.exe -B -m pip install --no-index --no-deps --force-reinstall '<corrected private wheel>'
.\.venv-phase1car\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider
.\.venv-phase1car\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider -o pythonpath= tests/test_characters.py tests/test_character_reconciliation.py
.\.venv-release-0.2.0-base\Scripts\python.exe -B -m pytest -q --tb=short -p no:cacheprovider tests/test_core.py tests/test_discord.py
.\.venv-phase1car\Scripts\python.exe -B -m pip check
.\.venv-release-0.2.0-base\Scripts\python.exe -B -m pip check
# PYTHONPYCACHEPREFIX points to private temporary output.
.\.venv-phase1car\Scripts\python.exe -B -m compileall -q src
.\.venv-phase1car\Scripts\python.exe -B -m dragongear sheets preview --help
git diff --check
git diff --cached --name-only
git status --short --untracked-files=all
```

## Exact inventory and preservation

**Nine reconciliation-authored paths**, seven amended existing Phase 1C-A paths and two new:

```text
src/dragongear/characters/models.py
src/dragongear/characters/validation.py
src/dragongear/characters/extractors.py
src/dragongear/characters/formatting.py
tests/character_fixtures.py
tests/test_characters.py
docs/CHARACTER_EXTRACTION_MAPPING.md
tests/test_character_reconciliation.py             (new)
docs/PHASE_1C_A_R_IMPLEMENTATION.md                  (new)
```

The whole proposed Phase 1C-A plus reconciliation inventory is **16 paths**, the original14 plus the two new paths above. Original14 retained:

```text
README.md
src/dragongear/sheets/templates.py
src/dragongear/sheets/diagnostics.py
src/dragongear/characters/__init__.py
src/dragongear/characters/models.py
src/dragongear/characters/fields.py
src/dragongear/characters/validation.py
src/dragongear/characters/extractors.py
src/dragongear/characters/service.py
src/dragongear/characters/formatting.py
tests/character_fixtures.py
tests/test_characters.py
docs/CHARACTER_EXTRACTION_MAPPING.md
docs/PHASE_1C_A_IMPLEMENTATION.md
```

Git still shows only the original three tracked modifications; the remaining13 authored files are untracked. The pre-existing private input contract is separately visible/untracked/excluded. No other authored path or unexpected divergence. New ignored environment, private wheel/source/verification/cache/manifests are excluded. No input contract copied into the candidate inventory.

Before/after exact file sets and SHA-256 bytes match for all seven existing environments: .venv1,783 files; .venv-closeout3,089; .venv-phase1b5,048; .venv-phase1b-base3,089; .venv-phase1ca5,174; .venv-release-0.2.0 5,160; .venv-release-0.2.0-base3,135. Data/database and logs remain one unchanged file each; live local configuration unchanged. All project files outside the nine listed reconciliation paths are preserved, including dependency/version/build/ignore declarations, baseline tests, original Phase1C-A report, historical Phase1A/B evidence, detector/service/CLI and dice/Discord/macro code. Other projects were not edited.

Original `../RollBot/DiceGear.py` SHA-256 remains:

```text
DBC5E89D407D47E076E15E101A4E8B839CB8394AF8748597568CA38493BD6524
```

v0.1.0 commit `d5da73152f76b90ded2064f380dea6bf3016573c`, annotated object `5bd3b361a45351bc75c35718cf7c3fc7f38f5ca6`, v0.2.0 commit/object above, branch and remote configuration remain unchanged. Staged diff empty. Authored content inspected for exact private IDs from excluded input, secret signatures, identity leakage, unsafe values and generated artifact inclusion; only synthetic records and sanitized permitted mappings/defaults are present. No real client path, credential value, workbook ID/URL, live populated profile, raw formula/grid or transcript copied into documentation.

## Remaining limitations and user-run gate

No unresolved offline implementation blocker or scope deviation. Rank validation proves bounded safe letter-containing text, not a complete rules vocabulary/ordering or formula correctness. Existing conservative text policy, optional availability, upstream IFERROR and nontransactional read limitations remain. Exact instructional matching deliberately leaves other partial wording diagnosable. Populated upgraded-D&D and populated DBZ&D remain **synthetic-only** by live reference role. Google API-core FutureWarning is preserved without an unauthorized upgrade.

After review, the user alone runs the corrected installed environment with existing external credentials and references. No key or ID needs to be sent to the agent. Do not edit original sheets or sharing:

```powershell
# Existing restricted credential file PATH only, if not already configured.
$env:DRAGONGEAR_GOOGLE_CREDENTIALS = '<external credential file path>'
.\.venv-phase1car\Scripts\python.exe -m dragongear sheets preview '<existing user-controlled reference>'
echo $LASTEXITCODE
```

| Rerun | Required local comparison (all exit0) |
|---|---|
| **CA11-R5 DBZ&D first** | dbznd5e_v0_1, incomplete; zeroSP, BP1current/1max, reportedPL60; C/C/C, lookupB, inert+1d6; no rank invalid_number or false instructional warnings |
| CA11-R1 legacy D&D | dnd5e_v0_1, ready for future review, unchanged multiclass/effective values, unknown capacity, visible physical marks, Other not Pact |
| CA11-R2 upgraded D&D | dnd5e_v0_2, incomplete, explicit zero regular/Pact capacities and level |
| CA11-R3 populated SW | sw5e_v0_1_1, ready, one shared level/two tracks, SW skills and separate Force/Tech |
| CA11-R4 blank SW | sw5e_v0_1_1, incomplete, zero pools; source HP10/6 and G6 inconsistency retained if unchanged |

Untouched instructional rows should be quiet; real configured partial skills and unrelated legitimate warnings remain. Compare locally if source values changed. Every output must retain read-only/no persistence. Confirm no spreadsheets were modified. Record only sanitized category/exit results, not private profiles, references, paths or screenshots. Historical negatives5/3/2 remain offline-covered; optional live repetition is user-controlled and must be recorded separately, never presumed rerun. Do not modify source workbooks or deliberately disrupt access for error4/6; those are offline-covered. No corrected live pass is claimed until all five positive reruns and user no-modification confirmation arrive.

**Stop for review. No closeout, release, Git baseline creation or Phase1C-B/C authorization.**
