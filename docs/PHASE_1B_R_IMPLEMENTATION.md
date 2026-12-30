# DragonGearBot Phase 1B-R reconciliation evidence

## Later closeout acceptance update

The owner accepted R01–R06 and completed **B12, 8/8 user-run live cases**, with the actual diagnostic/dedicated service account. Blank SW5e exit 0 was explicitly confirmed after its screenshot; the user also confirmed no spreadsheets were modified. See [PHASE_1B_ACCEPTANCE.md](PHASE_1B_ACCEPTANCE.md) for sanitized provenance and [PHASE_1B_CLOSEOUT.md](PHASE_1B_CLOSEOUT.md) for fresh offline verification and the reviewed baseline proposal. This agent did not run those live checks or inspect the original screenshots.

The original reconciliation report below remains historical evidence, including its **1,495 passed in 5.98s** and pending-B12 handoff at that time. Those pending statements are superseded by the acceptance update above. Source, dependency and version metadata remain unchanged in closeout; v0.2.0 is only a subsequent recommendation requiring explicit approval.

## Historical Phase 1B-R implementation and handoff

Date: 2026-12-29. Version remains **0.1.0**. R01–R06 are complete for offline implementation/review. **B12 remains pending**: supplied connector reconciliation and synthetic fixtures are not execution of DragonGearBot with its dedicated service account. No live access, credentials acquisition, spreadsheet changes, staging, commit, tag, push, deployment or Phase 1C work occurred.

## Starting evidence and scope

Protected HEAD and `v0.1.0^{commit}`: **d5da73152f76b90ded2064f380dea6bf3016573c**. Branch: **master**. The existing annotated v0.1.0 tag object remains `5bd3b361a45351bc75c35718cf7c3fc7f38f5ca6`. Existing remote configuration was snapshotted without displaying its values and is byte-identical after this pass. Staged diff was empty before and after. No reset, checkout, stash, branch/remote change or overwrite of unrelated work.

Initial working tree was the expected **19 authored Phase 1B files plus the unchanged local input contract**. Before editing, every authored file matched the previous Phase 1B preservation manifest. No unexpected divergence was found. Applicable AGENTS.md checks found no project/ancestor instructions. A private temporary snapshot captured 13,091 existing files (including ignored environments/runtime files) and Git configuration. No data/credential contents were printed. The reconciliation contract was read from the supplied Downloads path and was not copied into the repository.

The original Phase 1B report correctly identified unresolved synthetic marker assumptions. The user-supplied Phase 1B-R contract supersedes those assumptions with structural labels, named references and static-table evidence from a separate read-only connector inspection. This agent did not repeat that inspection, read any live workbook, use Google credentials, change sharing or contact Google. Fixtures contain invented values and original simplified formulas satisfying the supplied structural anchors, not copied character records or live formula bodies.

## Gates and work status

| Gate | Result | Evidence |
|---|---|---|
| R01 | Pass | Existing working-tree manifest matched; **237 passed in 3.73s** before edits; protected files/config snapshotted. |
| R02 | Pass | Seven fixed disjoint ranges, 226 cells/mode, 452 total; metadata-first and exactly two representations. Existing client/security/request limits unchanged; known-small grids omit unavailable ranges. |
| R03 | Pass, synthetic | Five independent sanitized analogs recognize the intended four IDs: legacy populated D&D, blank upgraded D&D, populated/blank SW Gestalt, blank Stranger Worlds. |
| R04 | Pass | Mandatory marker removal/corruption, exact punctuation/address checks, literal/formula distinction, complete named tokens, qualified/local A1 boundaries, partial upgrades and cross-family conflicts tested fail-closed. |
| R05 | Pass | **1,495 passed in 5.98s**, zero failures/skips; both isolated pip checks and compileall pass; dice-only **114 passed in 2.18s**. |
| R06 | Pass | Current normative predicate documentation, chronological prior-report update, README and this report; protected hashes/Git state and privacy audit verified. |
| B12 | **Pending** | User must execute the actual diagnostic with external dedicated credentials/Viewer sharing for the five references and negative cases. Connector evidence/fixtures do not satisfy this gate. |

## Exact correction-pass inventory

Seven existing authored files modified relative to the Phase 1B working tree:

| File | Reason |
|---|---|
| `src/dragongear/sheets/templates.py` | Reconciled predicates/probes; explicit named/string/A1 helpers; literal/checkbox/integer/blank availability; candidate conflict logic; safe known-grid probe omissions. |
| `tests/sheets_fixtures.py` | Replace provisional label/direct-Creation assumptions with independently specified sanitized observed-layout analogs, invented values and original formulas. Existing fake transport behavior retained. |
| `tests/test_sheets.py` | Adapt two superseded SW fixture-anchor assertions, preserve prior non-detection tests and add 1,258 parametrized regression cases for mandatory evidence/bounds/conflicts. |
| `tests/test_sheets_transport.py` | Update the quoted-formula-spoof test's superseded direct-Creation token to the actual named-token anchor; all transport/security coverage retained. |
| `docs/SHEET_TEMPLATE_DETECTION.md` | Add current normative predicates, exact probes/arithmetic, evidence provenance, failure precedence and B12 procedure. Preserve original provisional specification as clearly superseded history. |
| `docs/PHASE_1B_IMPLEMENTATION.md` | Prepend chronological reconciliation update; original 237-test report and old assumptions/budget remain explicitly labeled historical, not current behavior. |
| `README.md` | Correct current marker provenance/budget and link current reconciliation evidence; B12 still pending. |

New authored file: `docs/PHASE_1B_R_IMPLEMENTATION.md` (this report). **Eight files in this correction pass**. The cumulative Phase 1B proposal now contains 20 authored changes plus the separate unchanged local Phase 1B contract input. Do not blindly stage that input document; it contains the user-supplied local reference IDs and remains untracked. No new source/test files, dependency changes or environment creation were necessary in Phase 1B-R.

Source edits were confined to the detector module. Transport, authentication, external credential configuration, reference parser, typed models, public client, CLI, macro/dice code and `__main__` are unchanged from the existing Phase 1B working tree. Existing detector entry points and original helper interfaces were retained, including optional qualified-reference checks and text helper compatibility. No evaluator, resolver/calculator, importer or persistence changes.

## Current predicate and read contract

The complete authoritative inventory is the **Current normative predicates — Phase 1B-R reconciliation** section of [SHEET_TEMPLATE_DETECTION.md](SHEET_TEMPLATE_DETECTION.md). The later historical section is not current code. Key changes from the provisional detector:

- D&D v0.2 uses MulticlassSpellLvl capacities; IsWarlock/WarlockSlotLvl dynamic Pact prefix; WarlockSlots; exact Creation labels and ClassA/ClassB/level/INDIRECT/local-cell/quoted-selector linkage. Direct Creation references from Combat are not required.
- Both D&D profiles require the observed level/physical Boolean-checkbox structure. Legacy additionally requires literal Other and observed blank reserved capacities/metadata in both modes. False and zero are not blank; missing ranges are not blank. No generic older-version fallback.
- SW uses exact Forcecasting/Techcasting headings, labels on their observed rows, named MaxForcePoints/MaxTechPoints maxima and three Gestalt labels. Pool values/separators do not determine identity; generic SW lookup formulas are not D&D-upgrade signals.
- DBZ uses colon-terminated BP/PL labels, precise SP/Arts labels, anchored local/Sheet/OtherReference references, named SpellcasterLevel and typed static cost/progression tables. Exact progression amounts are not a fingerprint. Current BP D31 / maximum BP E31 values are not classified or recalculated; D32 must reference maximum BP E31 structurally.
- Literal labels must remain literal in both representations. Named identifiers are complete/case-insensitive/outside quoted strings, including escape handling and ASCII/Unicode boundary spoof rejection. A1 checks enforce qualification/locality, absolute markers and cell/range endpoints. Warlock/selector string literals are tested separately. None of these checks executes formulas or certifies named-range definitions/mathematics.
- Evaluate explicit candidates, never first-match selection. Positive mixed families or specific partial-v0.2 signals across families are ambiguous; incomplete lone profiles are unsupported. Missing common tabs prevent value reads; metadata containing both casting pairs already establishes an ambiguous family conflict without further reads. Arbitrary formulas do not constitute positive v0.2 signals.

Exact ordered probes:

| Range | Cells/mode |
|---|---:|
| `'Combat'!B31:E32` | 8 |
| `'Combat'!K5:O9` | 25 |
| `'Combat'!K22:P31` | 60 |
| `'Combat'!K36:P37` | 12 |
| `'Creation'!H5:J9` | 15 |
| `'Creation'!A3:A9` | 7 |
| `'OtherReference'!F1:H33` | 99 |
| **Total** | **226** |

One unchanged metadata call (`includeGridData=false` and original restricted mask), then at most one UNFORMATTED_VALUE and one FORMULA batch with the same feasible ranges. At most **452 cells across two modes**, or **127/mode when OtherReference is absent**. Skip nonexistent tabs and whole probes excluded by known grid dimensions; do not clip/add ranges or manufacture evidence. Missing dimensions alone allow bounded probes. If no probes are possible, metadata-only unsupported. Required skipped evidence fails the affected profile; unaffected profiles can still recognize.

Client ceilings remain **16 ranges / 512 cells per batch**, original response caps/validation and representation order. No new named-range discovery, third values request, full grid, compendium, Drive request or write. Scope remains exactly `https://www.googleapis.com/auth/spreadsheets.readonly`. Retry/backoff, 15-second per-connection/read timeout including token endpoint, no-redirect policy, no global wall-clock guarantee and safe exit categories remain as documented in Phase 1B. No transport/auth/CLI source changes.

## Test evidence and commands

Used existing isolated environments only, CPython **3.10.8**, Windows 64-bit. No pip install/upgrade, dependency resolver run, global install, new interpreter or network request was performed. `pyproject.toml` remains byte-identical to the Phase 1B input: version 0.1.0; py-rolldice 0.4.0; discord.py 2.3.1; pytest 9.0.2; optional direct google-api-python-client 2.170.0, google-auth 2.32.0 and requests 2.32.3. Full previously resolved versions remain recorded in the Phase 1B report; complete environment byte hashes confirm no dependency resolution changed.

Commands from project root, through a child runner stripping `DRAGONGEAR_*` variables and setting `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` (caller/live environment unchanged):

```powershell
git rev-parse HEAD 'v0.1.0^{commit}'
git branch --show-current
git status --short --untracked-files=all
git diff --cached --name-only
# Snapshot files and Git configuration without displaying private contents.
.\.venv-phase1b\Scripts\python -m pytest -q --tb=short
# Apply bounded detector/fixture/documentation corrections, then:
.\.venv-phase1b\Scripts\python -m pytest -q --tb=short
.\.venv-phase1b\Scripts\python -m pip check
.\.venv-phase1b\Scripts\python -m compileall -q src
.\.venv-phase1b-base\Scripts\python -m pip check
.\.venv-phase1b-base\Scripts\python -m pytest -q --tb=short tests/test_core.py tests/test_discord.py
git diff --check
git diff --cached --name-only
git status --short --untracked-files=all
Get-FileHash ..\RollBot\DiceGear.py -Algorithm SHA256
```

| Check | Result |
|---|---|
| Preflight full suite | **237 passed in 3.73s**, zero failures/skips. |
| After fixture/predicate reconciliation, before regression expansion | **237 passed**; prior coverage retained. |
| Final full suite | **1,495 passed in 5.98s**, zero failures/skips. |
| Increase | **1,258 additional regression cases**; existing 114 baseline tests byte-identical and all prior non-detection coverage preserved. |
| Sheets environment pip check | Exit 0, No broken requirements found. |
| Dice-only environment pip check | Exit 0, No broken requirements found. |
| Compileall | Exit 0. |
| Dice-only baseline | **114 passed in 2.18s**, zero failures/skips. |
| Diff whitespace / staged diff | Whitespace check passes; staged diff empty. Existing autocrlf warnings are informational; no normalization setting changed. |

One unchanged Google API-core FutureWarning reports Python 3.10 maintenance/support limitations. It is not a failure/skip and was not hidden by dependency/interpreter changes.

Regression expansion tests every required literal/address, all nine regular capacity formulas, both Creation metadata rows/all formula anchors and named tokens, every checkbox position, individual SW labels/maxima, DBZ punctuation, every static-table value/type and ordered levels. It covers missing, wrong-address, formula-result labels, wrong/quoted/substring/Unicode tokens, formula-looking literals, qualified/local/absolute references, nonempty dynamic heading suffixes, partial groups individually, mixed families, generic SW lookups, title/state/pool/current/max variations, generic cost-table nonidentity, exact seven-range 226/452 arithmetic, absent OtherReference, known-small/unknown grids, unavailable-versus-ragged blanks and no-value-read short circuits. Existing API/response/malformed-envelope/read-only scope/no-write/timeout/auth/redaction/CLI/optional-dependency/no-Discord/SQLite tests remain passing.

An intermediate expanded test list incorrectly counted SW M6/M28 separator strings as mandatory structural labels; those test assumptions were corrected and replaced by explicit positive separator-invariance coverage. No production requirement was weakened, no original test was removed, and no accepted source behavior/dependency was altered to accommodate test failure.

## Preservation and hygiene

Before/after full file sets and SHA-256 contents match:

| Protected artifact | Files unchanged |
|---|---:|
| Working `.venv` | 1,783 |
| `.venv-closeout` | 3,089 |
| `.venv-phase1b` | 5,048 |
| `.venv-phase1b-base` | 3,089 |
| Live data | 1 |
| Live logs | 1 |

Only detector/fixture/tests/docs in the eight-file correction inventory were authored/changed. All three baseline test files, all non-detector runtime files, dependency/build/config declarations, existing configuration example/ignore rules, historical Phase 1A reports and user-supplied Phase 1B contract are preserved from the starting working tree. Expected regenerated caches outside protected environments are ignored. Live configuration/credential values were not read or printed; external settings were not modified.

Original `../RollBot/DiceGear.py` still matches historical and initial/final SHA-256:

```text
DBC5E89D407D47E076E15E101A4E8B839CB8394AF8748597568CA38493BD6524
```

Content hygiene audit checks authored changes for live IDs from the local input contract, credential/private-key/token patterns and unintended runtime artifacts. No such sensitive data was introduced. Formula strings in tests are invented structural analogs, never copied raw live formulas. Constant evidence messages do not expose values or formulas. No original workbooks, other projects, DiceGear data, ASS Engine, Google Sheets or sharing settings were touched. The reconciliation contract remains external local input; the original Phase 1B contract remains untracked and unchanged.

Final HEAD/tag/branch/remote configuration are unchanged. All changes remain unstaged/uncommitted; no stage/commit/tag/remote/push/deployment action. The user owns the later B12 and baseline decisions. No Phase 1C or release-number decision.

## Limitations and separate B12 handoff

No unresolved offline installation/regression/preservation blocker. The detector now implements the supplied reconciled evidence instead of the earlier guessed direct-Creation/label assumptions. English structural labels, exact punctuation, the observed physical checkbox arrangement and SW Gestalt metadata remain conservative. Unknown/custom/future layouts can be rejected. Bounded observations cannot detect invisible edits or prove formula math or named-range definition integrity. A valid-looking reference proves linkage only, not tabletop rules correctness. Missing reserved ranges cannot establish legacy. Static integer result checks do not require exact formula bodies or hardcoded progression amounts. The Python 3.10 dependency warning remains a maintenance item, not upgrade authorization.

For **user-run B12 only**, use the existing environment, external dedicated service-account key and Viewer sharing setup already documented in README. Do not send credentials to the agent. Run the diagnostic for the five references from the **existing local contract**, without copying their IDs into reports/fixtures:

```powershell
# Set the credential PATH locally only, to an existing external restricted file.
$env:DRAGONGEAR_GOOGLE_CREDENTIALS = '<external service-account file path>'
.\.venv-phase1b\Scripts\python -m dragongear sheets inspect '<reference from local contract>'
$LASTEXITCODE
```

Expected recognized/0 for populated legacy D&D→dnd5e_v0_1, blank upgraded D&D→dnd5e_v0_2, populated/blank SW Gestalt→sw5e_v0_1_1, blank Stranger Worlds→dbznd5e_v0_1. Also test unrelated shared workbook→5, user-controlled inaccessible workbook→3 and invalid reference→2. Existing config/auth/API/quota/network/malformed-response mappings remain unchanged. Do not revoke existing sharing merely for a failure test or edit workbooks to fit signatures. Confirm read-only/no sheet changes/no Discord/live DB initialization. Record sanitized structural mismatches only: no keys/account emails/live IDs/raw formulas/character data. Stop for review rather than automatic predicate weakening.

**Connector reconciliation and fixture passes do not satisfy B12. Stop here for review. Only after separate user-run B12 review should Phase 1B closeout/baseline be considered. No Phase 1C, Git/release or deployment operations are authorized by this report.**
