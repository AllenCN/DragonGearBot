# DragonGearBot Phase 1B implementation evidence

## Later closeout acceptance update

Phase 1B/1B-R and **B12 are accepted**: the user-run dedicated-service-account diagnostics passed **8/8**, including explicit confirmation of blank SW5e exit 0 and no spreadsheet modifications. See [sanitized live evidence](PHASE_1B_ACCEPTANCE.md) and [fresh offline closeout verification](PHASE_1B_CLOSEOUT.md). Closeout did not repeat live reads or change source, dependencies or version (still 0.1.0).

The 237-test implementation and 1,495-test reconciliation records below retain their historical chronology. References below to pending B12 or outstanding live acceptance describe those earlier handoffs and are superseded **only as acceptance status**, not rewritten as agent-run live results. The current detector remains the normative Phase 1B-R specification; its old six-range/provisional appendix remains historical. Proposed v0.2.0 release/Git decisions require separate approval.

## Phase 1B-R chronological update — current detector

The original report below records the earlier **237-test provisional implementation** and remains historical evidence. Its six-range/145-per-mode/290-total plan and direct-Creation/label assumptions are **superseded**, not current behavior. Phase 1B-R implements the supplied reconciled evidence: **seven ranges, 226 cells per mode / 452 total**, exact observed labels/checkboxes/static tables and named/local/qualified formula references. Current authoritative predicates are in [SHEET_TEMPLATE_DETECTION.md](SHEET_TEMPLATE_DETECTION.md); complete correction-pass evidence is in [PHASE_1B_R_IMPLEMENTATION.md](PHASE_1B_R_IMPLEMENTATION.md).

Preflight: **237 passed in 3.73s**. Reconciled suite: **1,495 passed**, zero failures/skips, including all 114 unchanged baseline tests and 1,258 added regression cases. Separate dice-only baseline: **114 passed**. Final run timing and preservation evidence are in the reconciliation report. Both existing isolated environments pass pip check; compileall passes. No dependencies, scopes, transport/auth/config/parser/models/CLI or version were changed by the correction pass. The original Python 3.10 maintenance warning remains.

Supplied connector evidence reconciles the structural assumptions; this agent did not access the workbooks. It is **not** DragonGearBot/service-account execution. B12 remains pending user-run diagnostics against the five local references and negative cases. No Phase 1C, release/Git or deployment operation is authorized/performed. All following original sections are retained as the **historical Phase 1B report**, including the now-superseded outstanding-marker discussion and historical test counts.

## Historical Phase 1B report — superseded detector details

Date: 2026-12-29. Version remains **0.1.0**. Result: read-only subsystem and standalone diagnostic implemented and offline-tested, **provisional pending user-run live acceptance**. No live Google/Discord access, real credential acquisition, spreadsheet changes, staging, commit, tag, push or deployment occurred. Character importing, Discord character commands, writeback and Phase 1C were not started.

## Work packages and acceptance gates

| Work package | Status / evidence |
|---|---|
| 1B.1 Baseline/dependencies | Complete: exact baseline/annotated-tag target confirmed, existing 114 tests run before changes, separate isolated environments, original pins preserved. |
| 1B.2 Authentication/config | Implemented and offline-tested: explicit external service-account file, exact readonly scope, lazy load, bounded fixed-endpoint refresh, safe errors; Windows ACL restriction remains user setup. |
| 1B.3 References | Complete: typed opaque ID / strict local URL parser, malicious/oversized forms rejected. |
| 1B.4 Read client | Complete offline: official discovery-generated metadata/batch values, injected fake transport, budgets/caps, finite timeouts/retries and stable redacted errors. |
| 1B.5 Detection | Implemented conservative profiles for all four IDs; blank/populated-like synthetic positives and negative cases pass. Exact live spelling/anchor assumptions are explicitly outstanding, not claimed audited facts. Safe unsupported/ambiguous path delivered for mismatches. |
| 1B.6 Diagnostic CLI | Complete offline: no-argument startup preserved; separate inspect/help path, exit codes, sanitized output, no Discord/SQLite/log initialization. |
| 1B.7 Evidence/docs | Complete automated evidence and handoff; formal live acceptance pending. |

| Gate | Result | Evidence |
|---|---|---|
| B01 | Automated pass | HEAD/tag/source preservation checks; existing 114 tests unchanged; protected environments/data/logs/reference hashes preserved. |
| B02 | Pass with disclosed warning | Both base and Sheets-extra installs succeed in isolated Python 3.10.8; pip check/compileall pass. Google API-core warns about future Python 3.10 support. |
| B03 | Pass | Positive/negative parser tests, strict host/path/scheme/length, query/gid handling, no supplied URL fetching. |
| B04 | Offline pass | Exact scope injection, external-file/type/key errors, lazy optional imports and help, fixed token endpoint; no ADC/delegation. Real auth and Windows ACL setup pending user. |
| B05 | Offline pass | Exact masks/ranges/render modes verified with fake transport and actual official discovery client; response caps, finite retry/timeout/redirect behavior and safe error mapping. |
| B06 | Synthetic pass only | All four profiles recognize blank/populated-like invented structures independently of title/pool values. Live predicate evidence pending. |
| B07 | Pass | Missing markers/tabs, conflicting families, partial upgrades, formula-looking literals and malformed API responses fail closed with appropriate categories. |
| B08 | Pass | Fresh-process no-side-effect traps, baseline no-argument tests, help, exit mappings, actual dice-only missing-extra guidance. |
| B09 | Pass | Tests enforce GET-only Sheets and fixed token POST, no Drive calls/mutations; no real IDs/keys/data introduced in authored files. |
| B10 | Pass | **237 total tests: 114 original + 123 new**, zero failures/skips. Baseline source files remain byte-identical. |
| B11 | Complete | This report, exact predicate document, README/config example, full resolved dependencies and preservation inventory. |
| B12 | **Pending, not executed** | User runs all five supplied references and negative cases after their own external-key/Viewer setup. No formal Phase 1B closeout yet. |

## Baseline audit and inventory

Repository: DragonGearBot under the shared PythonProjects workspace. Initial HEAD and `v0.1.0^{commit}` both equal **d5da73152f76b90ded2064f380dea6bf3016573c**, branch **master**, one existing remote present. Remote URL/credentials were neither changed nor used for network operations. No applicable AGENTS.md was found in the workspace ancestry or project source tree. Initial tracked diff/index were clean; the only visible untracked file was the user-supplied `docs/DRAGONGEARBOT_PHASE_1B_CONTRACT.md`. This is an expected task input, not unexpected baseline divergence.

The supplied contract contains local live acceptance reference IDs. It was preserved byte-for-byte and remains unstaged/untracked. It is **not** included in the proposed authored change inventory below and should not be staged blindly. No reference IDs were copied from it into application code, fixtures, README or the new reports.

Initial preservation snapshot covered 4,928 existing files, including ignored runtime files. The snapshot and verification outputs were written to an OS temporary audit directory, not the application/Git baseline. Existing config/token values were not printed or changed. No credentials were obtained; credential tests create only synthetic malformed JSON/invalid-key strings under temporary test directories and stub successful credential construction.

### Exact proposed authored changes (19 files)

Modified tracked files:

1. `.gitignore` — defense-in-depth ignores for conventional credential directories/key filenames; existing environment/runtime ignores retained.
2. `.env.example` — commented external Google credential **path** setting and permission/documentation notes; no automatic dotenv loading.
3. `README.md` — optional Sheets setup/diagnostic usage, exit codes and pending live gate; original dice/macro behavior unchanged.
4. `pyproject.toml` — optional `sheets` extra with three pinned direct dependencies; package/build/base/dev version declarations unchanged.
5. `src/dragongear/__main__.py` — optional argv dispatcher before Discord configuration/startup; no-argument body retained. `main()` remains callable without CLI args for existing tests.

New files:

```text
src/dragongear/sheets/__init__.py
src/dragongear/sheets/errors.py
src/dragongear/sheets/reference.py
src/dragongear/sheets/config.py
src/dragongear/sheets/models.py
src/dragongear/sheets/transport.py
src/dragongear/sheets/client.py
src/dragongear/sheets/templates.py
src/dragongear/sheets/diagnostics.py
tests/sheets_fixtures.py
tests/test_sheets.py
tests/test_sheets_transport.py
docs/SHEET_TEMPLATE_DETECTION.md
docs/PHASE_1B_IMPLEMENTATION.md
```

Generated ignored artifacts: new `.venv-phase1b/` and `.venv-phase1b-base/`, Python/pytest caches and refreshed editable-install `src/dragongearbot.egg-info` metadata. The existing `.venv` and `.venv-closeout` were never used for installation/test execution or changed. No live data/log files were created or modified. No version bump, lockfile or new project license.

## Dependencies and reproducible local commands

Host: Windows 10 build 19045, CPython **3.10.8** 64-bit. Both new environment configs report `include-system-site-packages = false`; Python/pip and optional modules resolve within their respective new environments (editable application resolves to project `src`). No global installs or system-site-packages fallback. Existing base pins remain py-rolldice **0.4.0**, discord.py **2.3.1**, pytest **9.0.2**. Build declarations remain setuptools>=65 / wheel==0.45.1; normal pip build isolation was used.

Direct optional dependencies: **google-api-python-client==2.170.0**, **google-auth==2.32.0**, **requests==2.32.3**. These versions were evidenced in the available interpreter before selection and verified through the isolated install/actual API tests. Requests is a direct dependency because the bounded HTTP adapter imports it; no gspread or additional Drive SDK was added. Google-auth-httplib2 is a transitive requirement of the official discovery client, not a separately chosen redundant application client. Source behavior/runtime pins were not changed to accommodate tests.

The adapter uses official discovery to construct Sheets reads, with a small requests-backed httplib2-compatible response adapter. This avoids httplib2/google-auth wrapper hidden retries and makes the timeout/redirect/token-refresh policy explicit. It does not replace Sheets discovery or implement an alternate Sheets API. Public API references consulted: [official discovery client](https://googleapis.github.io/google-api-python-client/docs/epy/googleapiclient.discovery-module.html) and [service-account credential helper](https://google-auth.readthedocs.io/en/latest/reference/google.oauth2.service_account.html). Installed versions were exercised offline rather than assuming current online documentation matches every pinned implementation detail.

Executed installation/verification commands, from project root:

```powershell
git rev-parse --show-toplevel HEAD 'v0.1.0^{commit}'
git branch --show-current
git status --short --untracked-files=all
# Confirm remote presence only; do not fetch/push/change it.
Get-FileHash ..\RollBot\DiceGear.py -Algorithm SHA256
# Snapshot existing files without exposing credential/data contents.
python -m venv .venv-phase1b
Get-Content .venv-phase1b\pyvenv.cfg
.\.venv-phase1b\Scripts\python -m pip install --index-url https://pypi.org/simple -e '.[dev]'
.\.venv-phase1b\Scripts\python -m pytest -q --tb=short
# Implement optional extra, then:
.\.venv-phase1b\Scripts\python -m pip install --index-url https://pypi.org/simple -e '.[dev,sheets]'
.\.venv-phase1b\Scripts\python -m pytest -q --tb=short
.\.venv-phase1b\Scripts\python -m pip check
.\.venv-phase1b\Scripts\python -m compileall -q src
.\.venv-phase1b\Scripts\python -m pip freeze
.\.venv-phase1b\Scripts\python -m pip list --format=json
# Verify the final base path independently without optional Google dependencies:
python -m venv .venv-phase1b-base
.\.venv-phase1b-base\Scripts\python -m pip install --index-url https://pypi.org/simple -e '.[dev]'
.\.venv-phase1b-base\Scripts\python -m pip check
.\.venv-phase1b-base\Scripts\python -m pytest -q --tb=short tests/test_core.py tests/test_discord.py
.\.venv-phase1b-base\Scripts\python -m dragongear sheets inspect --help
.\.venv-phase1b-base\Scripts\python -m dragongear sheets inspect SYNTHETIC_ID
git diff --check
git diff --cached --name-only
git status --short --untracked-files=all
```

Installation used approved network-enabled tool execution only for project-local dependencies. All test commands ran through a child runner stripping `DRAGONGEAR_*` settings and setting `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, without changing the caller environment. Existing fixtures block external connections, allow Windows internal asyncio loopback and restore RNG state. No Google credentials or live workbook URLs were passed to any operation. Build/install metadata refresh is disclosed and ignored; no existing runtime environment was recreated.

Resolved environment (observed versions, **not a lockfile**):

```text
aiohappyeyeballs==2.7.1
aiohttp==3.14.5
aiosignal==1.4.0
async-timeout==5.0.1
attrs==26.1.0
cachetools==5.5.2
certifi==2026.11.20
charset-normalizer==3.5.3
colorama==0.4.6
discord.py==2.3.1
exceptiongroup==1.3.2
frozenlist==1.8.0
google-api-core==2.30.3
google-api-python-client==2.170.0
google-auth==2.32.0
google-auth-httplib2==0.4.4
googleapis-common-protos==1.76.0
httplib2==0.32.1
idna==3.22
iniconfig==2.3.1
multidict==7.1.0
packaging==26.4
pluggy==1.7.0
propcache==0.5.4
proto-plus==1.29.0
protobuf==7.37.1
py-rolldice==0.4.0
pyasn1==0.6.5
pyasn1_modules==0.4.2
Pygments==2.21.1
pyparsing==3.3.4
pytest==9.0.2
regex==2026.9.29
requests==2.32.3
rsa==4.9.1
tomli==2.5.0
typing_extensions==4.16.0
uritemplate==4.2.0
urllib3==2.8.1
yarl==1.25.1
```

Additionally: dragongearbot 0.1.0 editable, pip 22.2.2, seeded persistent setuptools 63.2.0. Pip's temporary build environment separately satisfies the unchanged build requirements; its exact transient setuptools resolution was not retained. Pip freeze represents the editable local project using the existing remote/HEAD because the tree is Git-connected; **that entry does not contain the uncommitted Phase 1B implementation** and is not a portable Phase 1B reproduction recipe. Use this reviewed working tree and local `pip install -e '.[dev,sheets]'`, not the freeze VCS line. No remote was fetched or modified.

## Automated acceptance evidence

| Run | Result |
|---|---|
| Before source changes, base install | **114 passed in 2.39s**, no failures/skips; optional Google package absent. |
| Final Sheets-extra suite | **237 passed in 3.22s**, 114 original + **123 new**, no failures/skips. |
| Final Sheets-extra pip check | Exit 0, `No broken requirements found.` |
| Final compileall | Exit 0. |
| Final separate dice-only install | Install and pip check exit 0; actual googleapiclient absent. |
| Final dice-only baseline regression | **114 passed in 2.12s**, no failures/skips. |
| Dice-only diagnostic help | Exit 0, no authentication/Discord/DB. |
| Dice-only inspect synthetic ID | Expected exit 2 with actionable `[sheets]` install guidance, no live request. |
| Diff whitespace check | Pass; expected existing autocrlf normalization warnings only. |

One **FutureWarning**, no skips: google-api-core 2.30.3 warns that Python 3.10.8 is no longer supported for its future releases. Actual declared Python 3.10 installation/import/tests passed. This is a maintenance limitation and must be reviewed before future dependency work; no unauthorized interpreter/dependency upgrade was made to hide it.

New tests cover parser attacks/lengths/gid, safe missing/malformed/wrong-type/internal credential files, exact scope injection, lazy dependency absence, real invalid-key rejection, response shape/caps/ragged values, no invented missing cells, metadata masks and render modes, three-request budgets, bounded retries/backoff, fixed token endpoint/redirects/timeouts, actual official discovery request construction under fake sessions, sanitized HttpErrors, GET-only transport/no Drive/write access, all four blank/populated-like signatures, unrelated/renamed/extra-tab workbooks, partial/conflicting/missing markers, literal-vs-formula distinction, CLI exits/title sanitization, programming-error propagation and fresh-process side-effect traps. Existing 114 tests were not edited or weakened.

## Exact read-only, auth, error and detection contract

- References: opaque 1–256 ASCII `[A-Za-z0-9_-]` ID; URL input at most 4096 characters, exact HTTPS docs.google.com authority, no userinfo/ports, canonical `/spreadsheets/d/<id>` optionally `/edit` or `/view`; query/fragment ignored. No published/encoded/traversal/extra paths, arbitrary URL fetching or gid-specific detection.
- Credential config: only explicit `DRAGONGEAR_GOOGLE_CREDENTIALS` external path. File limit 64 KiB; valid JSON object/type service_account, fixed OAuth token URI, default Google universe, nonempty email/private-key fields and actual Google helper key validation. Reject in-repository paths, subject/delegates and POSIX group/other permissions. No implicit ADC, dotenv, browser or domain-wide delegation. Windows ACL checking remains manual. Only scope **https://www.googleapis.com/auth/spreadsheets.readonly**.
- Metadata: one spreadsheets.get, `includeGridData=False`, fields **properties(title),sheets(properties(sheetId,title,hidden,gridProperties(rowCount,columnCount)))**. No grid/Drive listing. Metadata and batch values have separate client/transport methods.
- Ranges: at most two values.batchGet calls during detection, unformatted then formula, `majorDimension=ROWS`, fields **valueRanges(range,majorDimension,values)**. Six disjoint probes, max145 cells/mode /290 total, under the client's 16-range/512-cell per-batch cap. Complete range/response caps and exact signatures are in [SHEET_TEMPLATE_DETECTION.md](SHEET_TEMPLATE_DETECTION.md).
- Network: 15-second requests timeout applies to each connection/read operation, including the fixed OAuth token exchange. Automatic retries/redirects are disabled; proxy/netrc inheritance is disabled. The outer client makes at most three attempts per logical request on transient/quota/network categories, with .25/.5-second backoff, no retries on invalid config/auth/permanent access/response failures. The token adapter raises before google-auth can run its own HTTP-status retry loop. No automatic refresh retry on a Sheets 401; it is a stable auth error. This is **not a hard wall-clock deadline**: DNS/platform behavior, refresh plus request and chunked body reads can exceed 15 seconds. Every attempt is size-capped; aggregate elapsed time is not claimed bounded by one socket timeout.
- Stable categories: invalid_reference / missing_invalid_credentials / missing_dependency →2; authentication_failure / inaccessible_or_not_found →3; api_configuration / quota_transient / timeout_network / malformed_response →4; recognized→0, unsupported/ambiguous→5. Errors contain no raw input, exception, email, token, key, HTTP body or full ID. Expected failures have no traceback; genuine programming errors propagate instead of becoming unsupported.
- Diagnostic output: sanitized/capped workbook title intentionally shown locally, constant structural evidence, system/template/status, read-only, `Character import: Not implemented`. No raw formulas/grids or diagnostic logs. Unknown CLI args use safe usage. No Discord/SQLite/bot logger or worker initialization.

Four IDs are in the explicit registry: dnd5e_v0_1, dnd5e_v0_2, sw5e_v0_1_1, dbznd5e_v0_1. Exact conjunctions/precedence and conservative assumptions are documented in the detection report. Positive legacy slot structure is required; partial new markers/conflicts never silently fall back. Full formula math is not evaluated or certified. Exact live marker spelling/reference assumptions remain **outstanding evidence**, not a claimed completed audit.

## Preservation and hygiene

Before/after hash snapshots confirm `.venv` **1,783 files**, `.venv-closeout` **3,089 files**, one live database and one live log unchanged, with identical file sets. Original three baseline test files and every runtime source file except the authorized `__main__.py` dispatcher remain byte-identical. Existing `src/dragongear/config.py`, historical Phase 1A/closeout reports, package version/base/dev pins and user-supplied Phase 1B contract are preserved. The original reference `../RollBot/DiceGear.py` still matches the historical SHA-256:

```text
DBC5E89D407D47E076E15E101A4E8B839CB8394AF8748597568CA38493BD6524
```

No original DiceGear script was imported or modified. No ASS Engine, Google Sheets, external application, live account setting, credential file or sharing rule was changed. No source/test fixture contains a real service-account email, key, spreadsheet ID or character record. Existing historical machine paths/placeholder credentials were not rewritten. The user-supplied contract's local IDs remain only in that unchanged input document and are excluded from the authored change proposal.

All five tracked modifications remain unstaged, all fourteen authored new files remain untracked, and the pre-existing contract remains untracked. Index is empty. HEAD, annotated v0.1.0 tag target, branch and remote configuration remain unchanged. No stage/commit/tag/push/remote creation, deployment or live service connection occurred. No version bump, new gameplay behavior, character model/import/writeback/Discord sheet command or Phase 1C implementation.

## Limitations, deviations and manual handoff

The exact cell-level predicates not fully specified in the audit guidance were implemented as **strict synthetic profiles with a safe unsupported/ambiguous handoff**. This is the primary unresolved live evidence requirement. No live support guarantee is inferred from positive synthetic fixtures. If the user sees unsupported for a supplied reference, report sanitized address/marker presence and seek review before changing the predicates; do not guess from filename, stats, missing upgrades or extra scopes.

Other disclosed limits: English/exact structural tab/label assumptions; imperfect observability of edits outside probes; formula references checked structurally rather than full formula semantics; Windows ACL permissions require manual verification; no authenticated proxy inheritance; 15-second transport timeout is not a global wall-clock bound; Google API-core Python 3.10 maintenance warning; transitive versions resolved rather than locked. Upstream py-rolldice licensing discrepancy remains disclosed and unresolved as before; no project license was invented. No additional live acceptance is claimed, and Phase 1B is not formally closed.

User setup/acceptance (do not send credentials to the agent):

1. Use the separate `.venv-phase1b`; installation command above is already verified. For a new checkout/environment, repeat it with network access.
2. In a dedicated Google Cloud project enable Sheets API and create a dedicated service account. Create a key only if organization policy permits; otherwise stop live acceptance and report the policy restriction. No bypass, ADC or browser-flow substitute is implemented.
3. Store the JSON externally, restrict OS access to the user, and set **only its path** in `DRAGONGEAR_GOOGLE_CREDENTIALS` locally. Never paste or copy its contents into chat/repository. No dotenv file is loaded automatically.
4. Share each selected workbook with the account email as Viewer. Do not use public sharing and do not change existing sharing merely to manufacture a failure case.
5. Run `.venv-phase1b\Scripts\python -m dragongear sheets inspect '<reference>'` for the five references supplied in the local contract. Their IDs are intentionally not reproduced here. Expected versions: legacy populated D&D→dnd5e_v0_1; current blank D&D→dnd5e_v0_2; populated/blank SW→sw5e_v0_1_1; blank Stranger Worlds→dbznd5e_v0_1. Check exit0/title/system/evidence/read-only/no import and unchanged sheets. If observed structure differs, record only sanitized structural evidence and stop for review.
6. Test a user-controlled unshared workbook (safe inaccessible3), unrelated shared workbook (unsupported5) and invalid reference (2). Authentication3, API-disabled/transient/network/response4 and missing-extra2 remain separately documented categories. Do not publish keys/emails/IDs/formulas/grid data in acceptance results.
7. If a Discord smoke check is desired, use a separate test configuration/data path and the existing no-argument launch; do not alter live macro data. The automated suite already verifies unchanged no-argument wiring without a real login.
8. Record user-run results separately and review **B12** before formal closeout. Service-account Viewer sharing is not per-user Discord authorization for future integration.

**Stop here for review. All changes are unstaged and uncommitted. No Phase 1C.**
