# DragonGearBot Phase 1C-A implementation evidence

Date: 2026-12-30. Package version remains **0.2.0**. Delivered: read-only normalized **transient character preview**, offline-tested and ready for implementation review. **CA11 live preview acceptance is pending**. No real Google/Discord operation, key access, sheet modification, persistence, registration, selection, writeback, gameplay transaction or Phase 1C-B/C work occurred. Nothing staged, committed, tagged, pushed or deployed.

## Baseline, clarification and scope

Initial repository HEAD and `v0.2.0^{commit}` matched **711a3cc0aca4e277a6508074fab386cfd7fb2928**; annotated tag object **cdf60c2912653e9cb3aa962a8ada7aedba4d1cb3**. Branch master, one existing remote, 42 tracked baseline files, tracked/staged diffs empty. Only expected visible untracked input was `docs/DRAGONGEARBOT_PHASE_1B_CONTRACT.md`, preserved and excluded because it contains private reference IDs. v0.1.0 commit/tag remain immutable. No applicable AGENTS.md was found in project/ancestor checks.

Before implementation, **1,495 baseline tests passed in 6.03s**. A private temporary before/after manifest captured existing source, configuration examples, tests, historical docs, protected environments/data/logs and Git configuration without printing private contents. Original DiceGear source hash matched. No reset/stash/checkout, existing-environment installation or remote/branch changes.

The original contract required base-ability labels without their exact coordinates/text. Implementation paused before edits under its material-uncertainty rule. The user supplied the sanitized headings/Score/Mod/Save Prof.?/Saving Throws labels across the existing Sheet B9:I20 range. Those exact anchors are implemented and documented; **no guessed labels, extra probes or live reads** were used. That clarification resolved the mapping blocker. The supplied design reconnaissance is not agent-run or CA11 execution.

## Gate matrix

| Gate | Result | Evidence |
|---|---|---|
| CA01 | Pass | Correct protected baseline; preflight 1,495; original test files/pins preserved; separate dice-only 114 pass. |
| CA02 | Pass | Frozen dataclasses/enums, pure bounded extractor/validation, no I/O/auth/Discord/SQLite imports in models; transient typed results and code/address issues; no new dependency/scope. |
| CA03 | Synthetic pass | Four unchanged template IDs; five independent invented analogs; blank incomplete/ready distinction; multiclass and shared-level Gestalt; independent sources with same name. |
| CA04 | Pass | Independent fixture mappings deliberately differ base/effective values, adjustment metadata, class/character levels, skills and HP; no double adjustment/recalculation. Exact supplied headers tested individually. |
| CA05 | Pass | 18 standard/9 custom bounded rows, SW variants, four tier states, partial/placeholder handling, duplicate ambiguity/error6 and sheet-defined optional passive pairs. |
| CA06 | Pass | HP preservation/warnings; legacy unknown capacity/no generic Pact; every regular level zero/partial/full, Pact capacities0..5, first-n checked=expended, marked-outside warnings, invalid capacity/level availability, typed no-pool N/A. |
| CA07 | Pass | Independent Force/Tech pools, DBZ current/max BP orientation, separate adjustments, reported PL deliberately unlike a naive formula, Arts inert die text/no RNG, optional invalid/zero/inconsistent resources. |
| CA08 | Pass | Unchanged inspect semantics/counts; marker handoff, exact extraction batch380/8 or SW376/7, <=832 cells/4 requests; no duplicate resource fetch, small/unknown grids, malformed responses and visible phase drift. |
| CA09 | Pass | Preview exits0/2/3/4/5/6, safe data errors, help/fresh-process traps, title/control/Unicode/ID/link sanitation, bounded output with numeric totals, optional dependency absence, genuine defects propagate. |
| CA10 | Pass | **2,047 tests**, zero failures/skips; base114; both pip checks/compileall/help pass; docs/privacy/whitespace/protected-file audit clean; no unauthorized operation. |
| CA11 | **Pending — not executed** | User-run five-reference preview acceptance after review, plus agreed negatives; no populated upgraded-D&D/DBZ live evidence claimed. |

## Architecture and exact authored inventory

Modified tracked files (3):

| File | Change |
|---|---|
| `src/dragongear/sheets/templates.py` | Small internal `_inspect_with_evidence` handoff retaining unformatted marker values; public `inspect_workbook` still returns the original pair and uses the exact original read plan/predicates. |
| `src/dragongear/sheets/diagnostics.py` | Explicit `sheets preview` branch before Discord; existing inspect output/exit/error behavior retained; new domain error6 only for required character extraction data. |
| `README.md` | Preview usage, safety/readiness/resource semantics and links; no historical Phase 1A/B report modifications. |

New files (11):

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
docs/CHARACTER_EXTRACTION_MAPPING.md
docs/PHASE_1C_A_IMPLEMENTATION.md
```

**14 authored paths** in the proposed change inventory. The separate pre-existing local input contract remains untracked/excluded. New ignored `.venv-phase1ca` and temporary wheel/build/test/compile/manifests are not candidates. All 1,495 existing tests and their original fixtures are unchanged; new fixtures extend the synthetic structures independently without editing them.

Models are immutable tuples/frozen dataclasses/enums: source reference (hidden repr), identity/classes/progression, level/XP/proficiency, six base/effective abilities and save flags, ordered skills/passives, combat/health, typed per-system resources, UTC extraction time and typed issues/readiness. No raw grids/formulas enter a normalized model; no player name, display-class concatenation, attacks/spell/power lists or other out-of-scope fields. No speculative user grant/selection/storage interfaces.

Pure extraction uses validated values and explicit addresses. Required bad core/layout produces `CharacterDataError(category=invalid_character_data, exit=6)` without returning a usable partial model. Optional field/resource issues do not invent zeros or adjust reported totals. Missing identity produces a successful incomplete preview. Output says ready **for future registration review**, never registered/activated/legally validated. External clock is injected/default UTC; no snapshot persistence or refresh policy.

## Read, validation and display contract

See [CHARACTER_EXTRACTION_MAPPING.md](CHARACTER_EXTRACTION_MAPPING.md) for every exact address/header, class layout, row/tier policy, bounds, resources and issue codes.

Detection is unchanged in meaning: metadata plus at most two representations of the seven accepted marker ranges (226 cells/mode, 452 total). Internal evidence handoff avoids rereading marker resources. Only recognized templates get one additional **UNFORMATTED_VALUE** batch with Sheet B2:I5/B9:I20/H22:I26, Creation A3:B4/A9:B10/D10:G10 and Combat F1:J9/F15:J51. Omit D10:G10 for SW. Exact maximum380 cells/8 ranges, SW376/7; <=4 logical Sheets reads /832 cells total, excluding existing bounded retries. No third detection batch, formula-mode extraction, dynamic/named ranges, full grids, Drive or write API.

Known-infeasible required rectangles are omitted and yield safe data error6 before the extra batch; no clipping/default padding. Missing optional cells inside valid ranges can be unavailable. Malformed/missing response rectangles remain existing category4. Latest extraction class/header values take precedence where fixed Creation rectangles include previously seen cells, detecting visible phase drift. No transactional isolation, arbitrary reread or template reclassification based on character values.

Required core: positive level, integral proficiency/effective scores/mods/saves/standard skill totals/initiative/AC, six Boolean save flags, finite speed/HP and Boolean inspiration; selected present class levels integral/positive. Numeric text/bool/NaN/inf are not numbers. Integral-valued finite floats accepted without truncation; no tabletop maxima imposed. Optional base scores/modifiers never substitute for effective values. Optional XP/size/race/subclass/passives remain unavailable/issue when absent or unsafe. Missing selected-class level is incomplete identity; malformed present level is data error6. Class sum mismatch is warning, preserving authoritative character and class values.

Text bounds and unsafe-value policy are explicit in the mapping document. Required/identity unsafe text fails6; optional unsafe text becomes unavailable. Unicode/punctuation/legitimate whitespace remain in memory; controls/formatting codes, formula/error prefixes including escaped forms, links/contact patterns are rejected or suppressed in output. No identifier/numeric truncation into another stored value. Display-only truncation is labeled. Core numeric totals precede bounded verbose issues; output budget65,536 characters, first20 issue lines with count notice. No raw reference/URL/player name/formula/grid/credential/key path in default output or reports; no logging/export route.

Resources are reported, not derived. Checked boxes mean expended; legacy usable capacity/remaining unknown; generic Other not Pact. Upgraded capacities use first-n physical boxes, with outside-capacity warnings; typed N/A no-pool slot level is not coerced into a numeric value. Force/Tech independent and adjustments separate. DBZ D31=current BP, E31=max BP, D32=reported PL; Arts ranks/die inert. Negative/over-cap point values remain reported but inconsistent/unavailable; unusual HP remains with warnings. No spending/rolls/rests/calculator calls.

## Environment, dependencies and executed checks

CPython **3.10.8**, Windows 64-bit. Created one separate ignored `.venv-phase1ca`, `include-system-site-packages=false`, user site disabled. All **40 previously resolved runtime/dev distributions reused exactly** from the local verified release wheelhouse under private constraints. No new library, dependency declaration/version, global install or network access. Build tools setuptools65.5.1/wheel0.45.1 were also reused locally in the new environment only. Package version remains0.2.0.

Verified direct versions: py-rolldice0.4.0, discord.py2.3.1, pytest9.0.2, google-api-python-client2.170.0, google-auth2.32.0, requests2.32.3. `pyproject.toml`, build declarations and optional structure are byte-identical to v0.2.0. Prior full observed resolution remains documented in Phase 1B and release evidence; no new lockfile or silent transitive resolution.

Built the updated application wheel in a **private temporary source copy**, installed/reinstalled it only in the new environment so the operator's `preview` command runs final code. This does not publish/version/commit anything and does not touch shared source egg-info or installed metadata in protected environments. No installation in any of the six pre-existing environments. The separate base environment was executed read-only with `-B`, no bytecode/pytest caches, to verify baseline and optional-source help.

Sanitized commands, from project root unless a private build source is noted:

```powershell
git rev-parse HEAD 'v0.2.0^{commit}' v0.2.0
git branch --show-current
git status --short --untracked-files=all
git diff --cached --name-only
# Before edits: original 1,495 tests, child launch variables removed.
.\.venv-release-0.2.0\Scripts\python -B -m pytest -q --tb=short -p no:cacheprovider
python -B -m venv .venv-phase1ca
# Offline local wheelhouse/constraints; no index, no dependency upgrades:
.\.venv-phase1ca\Scripts\python -B -m pip install --no-index --find-links '<cached wheelhouse>' setuptools==65.5.1 wheel==0.45.1
.\.venv-phase1ca\Scripts\python -B -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir '<private output>' '<private source copy>'
.\.venv-phase1ca\Scripts\python -B -m pip install --no-index --find-links '<cached wheelhouse>' -c '<accepted constraints>' '<private wheel>[dev,sheets]'
# Final application-only reinstall in this NEW environment after implementation:
.\.venv-phase1ca\Scripts\python -B -m pip install --no-index --no-deps --force-reinstall '<final private wheel>'
.\.venv-phase1ca\Scripts\python -B -m pytest -q --tb=short -p no:cacheprovider
.\.venv-release-0.2.0-base\Scripts\python -B -m pytest -q --tb=short -p no:cacheprovider tests/test_core.py tests/test_discord.py
.\.venv-phase1ca\Scripts\python -B -m pip check
.\.venv-release-0.2.0-base\Scripts\python -B -m pip check
# PYTHONPYCACHEPREFIX directed to private temporary cache for compileall:
.\.venv-phase1ca\Scripts\python -B -m compileall -q src
.\.venv-phase1ca\Scripts\python -B -m dragongear sheets preview --help
git diff --check
git diff --cached --name-only
git status --short --untracked-files=all
```

Children remove DRAGONGEAR_* launch variables only from their own environment, use PYTHONDONTWRITEBYTECODE=1 / PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 and -B; pytest cache provider disabled. Build/install uses PIP_NO_INDEX, disabled version checks/config and private cache/source/output. No external key read or real token required. Existing fixtures block external sockets and restore RNG; test DBs/credentials are temporary/synthetic. Compilation goes to a private temporary prefix.

| Check | Actual result |
|---|---|
| Protected-baseline preflight | **1,495 passed in 6.03s**, no failures/skips |
| Final full suite | **2,047 passed in 7.98s**, no failures/skips; child elapsed8.735s |
| New tests | **552** added; original1,495 and their fixtures preserved byte-for-byte |
| Separate dice-only regression | **114 passed in 1.99s**, no failures/skips; child elapsed2.546s |
| New-environment pip check | Exit0, No broken requirements found; .860s |
| Existing base pip check | Exit0, No broken requirements found; .781s |
| Compileall | Exit0, .328s; private temporary output |
| Installed final preview help | Exit0, .203s; no auth/Discord/database |
| Dice-only new-source preview help | Exit0 with source selected only in sanitized child; Google dependency absent, no installation there |
| Whitespace/privacy/source/Git audit | Pass; no staged changes, no private input/artifact in authored proposal |

One unchanged Google API-core FutureWarning on Python3.10 support remains, not a failure/skip or reason for an unapproved upgrade. No probabilistic claims or network-dependent test outcomes. Accepted inspect/no-argument/dice/macro tests remain passing. New cases cover all clarified headers and required scalar/skill cells, five analogs, blank identity, multiclass/Gestalt, every regular capacity, Pact0..5/N/A, malformed optional resources, request/error/side-effect behavior and bounded safe display.

## Preservation and privacy

Before/after complete file sets and bytes match for **all six existing environments**: `.venv`1,783 files; `.venv-closeout`3,089; `.venv-phase1b`5,048; `.venv-phase1b-base`3,089; `.venv-release-0.2.0`5,160; `.venv-release-0.2.0-base`3,135. Live data/database and log remain one unchanged file each. No user credential/token/config values were printed, copied or modified; actual external key never accessed. Private manifests contain hashes only outside the baseline; no secret/data hashes published.

All accepted tests/fixtures, dependency/version/config/example/ignore declarations, historical Phase 1A/B docs, dice/macro/Discord source, transport/auth/client/reference/Sheet model and existing public detector predicates remain unchanged. Only the two described Sheets adapters and README were modified among tracked files. New characters code, independent tests and these two docs are the eleven untracked authored files. Original input contract remains unchanged, visible/untracked/excluded. No contract with private IDs, screenshots, selected actual character data or raw live formulas was copied.

Original `../RollBot/DiceGear.py` historical/initial/final SHA-256 remains:

```text
DBC5E89D407D47E076E15E101A4E8B839CB8394AF8748597568CA38493BD6524
```

HEAD/v0.2.0 target/object, v0.1.0 commit/tag, master and remote configuration are unchanged. Staged diff empty; no Git network operation. No other project/ASS Engine/DiceGear data changes. Whole authored content is audited for actual IDs from the excluded input contract, token/key/email/path leakage and runtime/generated artifacts. Only explicit invented fixture records/IDs and synthetic error data are new. Output hides source references, control characters and links; no raw formulas/grids or player values in a successful model/display.

## Limitations, policies and user-run CA11 handoff

No unresolved automated implementation blocker after the user's base-header clarification. This is bounded structural/typed extraction, not legality, formula correctness, named-range integrity, transactional isolation or arbitrary revision support. Upstream IFERROR results can mask defects. Exact English labels/punctuation and observed layouts remain conservative. Placeholder-name prefixes and bounded/unsafe-text policy are explicit implementation choices; unusual instructions/format-marked identifiers may warn/fail rather than guess. All source limits/issues/availability are in the mapping doc.

Existing client response validation still rejects nonfinite/malformed API values as error4 before extraction; valid responses with bad required typed character values fail6, and optional scalar/resource defects become issues. Required rectangle unavailability fails6 rather than trying partial/extra reads. No silent numeric coercion, extra adjustments or class/pool calculations were introduced. Legacy physical marks are not usable slot counts. Supported-zero Pact remains distinct from absent legacy Pact; N/A is categorical, not numeric coercion.

CA11 **has not been run**. After reviewing this implementation, the user alone runs the final installed `.venv-phase1ca` preview with existing external credentials/Viewer sharing. No key/ID needs to be sent to the agent; use the existing local input references:

```powershell
# Existing external restricted key PATH only; no dotenv loading or key copy.
$env:DRAGONGEAR_GOOGLE_CREDENTIALS = '<external service-account key path>'
.\.venv-phase1ca\Scripts\python -m dragongear sheets preview '<reference from local contract>'
$LASTEXITCODE
```

| Reference role | User-run expected comparison |
|---|---|
| Populated legacy D&D | recognized dnd5e_v0_1, populated identity/future-ready core; compare reported class levels/effective values/HP/skills; legacy capacity/remaining unknown |
| Blank upgraded D&D | recognized dnd5e_v0_2, incomplete identity/0; explicit regular/Pact capacity, checked-expended and no-pool semantics |
| Populated SW Gestalt | recognized sw5e_v0_1_1, one level/two shared tracks; effective values/independent Force/Tech readouts |
| Blank SW Gestalt | recognized sw5e_v0_1_1, incomplete identity/0; zero pools preserved |
| Blank Stranger Worlds | recognized dbznd5e_v0_1, incomplete identity/0; current/max BP orientation, reported PL/Arts/SP |

Compare locally against cells, expect exit0 with explicit readiness distinction and no sheet changes/Discord/SQLite initialization. Reuse user-controlled unrelated accessible workbook5, inaccessible3 and invalid URL2 if desired without changing original sharing. Error6 is covered offline; any live invalid-field/custom-skill/adjustment test must use a separate explicitly user-controlled disposable copy, never the original. Do not require changes to supplied workbooks.

Record sanitized field/address/result categories only, not personal stat profiles, workbook IDs/URLs, key paths/emails, formulas, transcripts or screenshots. Populated upgraded-D&D/DBZ previews are fully synthetic-tested, **not claimed verified live**; optional extra user-controlled populated copies may provide later evidence. Stop on mapping discrepancy for review rather than weakening checks/reclassifying or editing workbooks.

**Stop after Phase 1C-A review. No persistence/operator grants/active server-or-DM selection/Discord character commands or Phase 1C-B/C work. No stage/commit/tag/push/deployment/version change.**
