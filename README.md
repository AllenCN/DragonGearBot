# DragonGearBot

Independent Python 3.10+ Discord prefix bot, with optional standalone read-only Sheets inspection and transient character preview. Accepted baseline is **v0.3.0**. Phase 1C-B1 adds a separate trusted local operator character registry, offline-verified with user-run acceptance pending. DiceGear supplies behavioral reference only; it is never imported. Discord character commands and character-aware rolls remain unimplemented. The production prefix remains undecided: **you must configure it**. `dg.` is rejected to prevent DiceGear collisions.

## Local setup

For a new checkout, from this directory in PowerShell (preserve any existing working `.venv`):

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e '.[dev]'
.\.venv\Scripts\python -m pytest -q
```

Dependency installation needs package-index access; tests need no credentials or external network. Phase 1A-C verified this installation in a separate `.venv-closeout` using Python 3.10.8 with `include-system-site-packages = false`, leaving the working `.venv` unchanged. `pip check`, all 114 tests and compileall passed. Runtime pins remain in `pyproject.toml`; resolved transitive versions are recorded in [closeout evidence](docs/PHASE_1A_C_CLOSEOUT.md), without a lockfile or bit-for-bit reproducibility claim.

Create a **separate** Discord application and bot manually in the [Discord developer portal](https://discord.com/developers/applications). Enable **Message Content Intent** on its Bot page. Invite it using the bot OAuth scope, with View Channels, Send Messages and Embed Links in intended channels (and Send Messages in Threads if used there). It does not need Administrator or Manage Messages. Configure your own separate token and optionally your own user ID; no IDs or secrets from DiceGear were copied.

Export environment variables in the launching shell (the `.env.example` file documents them; `.env` files are **not** automatically read). Keep credentials in your local configuration; never commit them. Only the placeholder `.env.example` belongs in the baseline:

```powershell
$env:DRAGONGEAR_TOKEN = '<your separate bot token>'
$env:DRAGONGEAR_PREFIX = 'dgb.' # LOCAL EXAMPLE ONLY; final prefix undecided
$env:DRAGONGEAR_DB_PATH = 'data/dragongear.sqlite3'
# Optional: use your own Discord user ID for explicit-seed authorization.
# $env:DRAGONGEAR_OWNER_ID = '<your user ID>'
.\.venv\Scripts\python -m dragongear
```

Token and prefix are required. Empty/whitespace prefixes, `dg.` (including case/outer-whitespace variants), and prefixes over 32 characters are rejected. Owner must be a positive integer if supplied. Default DB is `data/dragongear.sqlite3`; parents and schema are created explicitly at startup. Choose a new database path; never point this application at another bot's data. Startup creates rotating `logs/dragongear.log` (1 MB plus three backups). Application error logs contain exception types, not messages, expressions, seeds or tokens. No runtime database or log files are created on import.

## Commands

These examples use **local example prefix `dgb.` only**:

```text
dgb.help
dgb.roll adv + 5 # attack # second comment marker is retained
dgb.r 4/3
dgb.iterroll 3 "1d20 + 5" 15
dgb.rrr 3 std
dgb.batchroll "1d20 + 5" "Sword attack" 2d6 "Damage"
dgb.multiroll std "First" adv "Second"
dgb.randchar
dgb.rc DnD 5e Easy
dgb.rc DnD 5e Daring
dgb.rc DBU
dgb.rc All-Star
dgb.macro save attack 1d20 + 5
dgb.m save "damage roll" 2d6 + 3
dgb.macro roll attack
dgb.macro list
dgb.macro stats
dgb.macro delete attack
dgb.seed
dgb.seed 12345
```

`roll`/`r` consumes the remaining text and splits only at the first `#`; comment text is never expanded. `iterroll`/`rrr` takes count, one expression token (double-quote if it has spaces), then optional integer DC. Omitted DC or 0 disables comparisons; total equal to DC succeeds. Negative DC and nonpositive count fail. `batchroll` aliases are `multiroll`, `br`, `mr`, `batch`. **Multiroll means batch, not iterative**. Alternate expression and label tokens, quoting each token containing spaces; 1–25 pairs. Every label is required. Batch output has no implicit total or target comparison. All results are computed before any success response is sent; RNG is not rolled back on a later evaluation failure.

`randchar`/`rc` takes the remaining preset name without quotes. Presets: DnD 5e (default, 6 × `4d6K3`), DnD 5e Easy (6 × `2d20K1`), DnD 5e Daring (6 × `1d20`), DBU (7 × `1d8`), All-Star (9 × `2d4`). Names are exact and case-sensitive. Unknown names visibly fall back to DnD 5e.

`macro`/`m` names are exact and case-sensitive, private to each Discord user ID, and may be quoted if they contain spaces. Save consumes the remaining expression text; **do not add outer quotes to that remainder**. Saving defers syntax validation and consumes no RNG. Overwriting resets uses to zero. A successful roll increments once in the same SQLite write transaction; invalid rolls do not increment. Send failures after evaluation do not undo the count. List sorts by name; stats sorts by uses descending then name. Data persists across restart; the bot never reads or migrates DiceGear JSON.

`seed` is hidden from ordinary help. Without a number any user can reseed using system nanosecond time. An explicit integer requires the configured `DRAGONGEAR_OWNER_ID`; unauthorized explicit seeds produce an error. Seeds are never echoed publicly. RNG state is shared in the bot process; reseeding does not improve odds. Individual rolls, whole iterative/batch operations and reseeds share one process-wide lock. There is no automatic per-roll reseeding.

## Dice syntax and limits

`py-rolldice` is the only evaluator. Supported: literal arithmetic `+ - * / // %`, parentheses, unary signs, finite decimal values, standard `NdS`/`dS` dice, mixed dice, keep-highest `K` and keep-lowest `k` (optional count; must keep at least one and fewer than all dice), and finite **single** reroll `r`, `rN`, `r<N`, `r>N`. Fractional totals such as `4/3` remain fractional. Operator case is preserved. Library whitespace normalization is respected, including whitespace within a dice term. All input must pass a complete lexical safety gate; syntax/evaluation validity remains the library's responsibility.

Standalone lowercase aliases: `std=1d20`, `adv=2d20K1`, `dis=2d20k1`, `reg=1d10`, `best=2d10K1`, `worst=2d10k1`. Unrelated words and uppercase aliases are unchanged.

Disabled in Phase 1A: powers (`**`, `^`), explosions/penetration (`!`), repeated rerolls (`R`, including impossible predicates), function calls, percentile `d%`, inline success/failure comparisons, individual `a/s/m` modifiers and other unlisted syntax. `X/x` drop is also disabled: installed 0.4.0 sums the dropped slice rather than the retained slice, conflicting with its displayed explanation. Use `K/k` to express the desired retained dice. No replacement evaluator or dependency patch is introduced. Ordinary bounded lowercase rerolls remain supported; comparison bounds follow the installed library.

| Environment setting | Default | Allowed range / meaning |
|---|---:|---|
| `DRAGONGEAR_MAX_LENGTH` | 256 | 1–256 original and expanded expression characters |
| `DRAGONGEAR_MAX_DICE` | 1000 | 1–1000 total base dice across all terms per expression |
| `DRAGONGEAR_MAX_SIDES` | 1000 | 1–1000 sides per die |
| `DRAGONGEAR_MAX_ITERATIONS` | 25 | 1–25 |
| `DRAGONGEAR_MAX_WORK` | 2500 | 1–2500 aggregate worst-case random draws per command; single rerolls charged twice |
| `DRAGONGEAR_OUTPUT_SIZE` | 1800 | 512–1800 characters per plain message / rendering budget |
| `DRAGONGEAR_CONCURRENCY` | 2 | 1–8 admitted worker operations; excess requests fail as busy |

Limits can be lowered within these verified ceilings. Batch remains 1–25 entries; labels 1–256 characters. Macro names 1–128, stored expressions 1–256 characters; execution applies configured dice limits. Commands have a shared per-user rate limit of 5 per 10 seconds. Work runs in a bounded thread pool with admission before submission, including SQLite work; cancellation retains admission until actual worker completion. No thread timeout is used as a safety claim. The accepted language excludes looping dice forms, expensive functions and powers; fixed expression length bounds parsing, numeric literals and arithmetic size. SQLite lock timeout is 5 seconds; storage contention produces a concise retry error.

Plain output splits safely; embed results use one bounded field per embed. Totals precede explanations so truncation retains totals, and `[truncated]` identifies shortened detail. Mentions and reply pings are disabled globally and on command sends. Original explanations remain unchanged in result objects; presentation replaces multiplication with `×` and formats dropped dice with strikethrough. No critical-hit automation, message deletion or game-specific dedicated commands are present. DM and guild logic share the same commands. Very long batches can create up to 25 result messages and Discord transport failures can interrupt their delivery; completed dice evaluations cannot be undone.

## Attribution and verification

Behavioral reference: the user's read-only `RollBot/DiceGear.py`, specifically general rolls, macro commands, stat presets and explanation formatting. This is a separately installed application with its own startup, configuration and SQLite storage. No license for this repository is asserted or invented.

Verified installed dependency metadata: `discord.py 2.3.1` declares MIT; `regex 2023.3.23` declares Apache Software License; `pytest 9.0.2` declares MIT in `License-Expression`. `py-rolldice 0.4.0`, by Finian Blackett, has `License: UNKNOWN`, a GPLv3 classifier, and an included `dist-info/LICENSE` headed **GNU LESSER GENERAL PUBLIC LICENSE, Version 3**. This inconsistent upstream metadata is disclosed rather than assigned a new interpretation. Preserve the package's license files when distributing dependencies. See [py-rolldice package](https://pypi.org/project/py-rolldice/0.4.0/) and its [upstream source](https://github.com/ThePlasmaRailgun/py-rolldice).

Tests exercise both actual library behavior and deterministic injected results, temporary SQLite databases, concurrency, real discord.py parsing with fake messages/contexts, and startup with fake transport. Tests block external network connections and restore shared RNG state. See [Phase 1A completion evidence](docs/PHASE_1A_IMPLEMENTATION.md) for the acceptance matrix and exact environment.

The user reported **18/18 manual functional checks passing** after Phase 1A. See [acceptance provenance](docs/PHASE_1A_ACCEPTANCE.md) for the exact checklist, fresh offline regression evidence and live edge cases that were not separately reported. Phase 1A-C did not connect to Discord or deploy anything; Phase 1B was separately authorized afterward.

## Phase 1B: optional read-only Sheets diagnostic

Phase 1B and 1B-R are **accepted**. The user completed the actual service-account-backed **B12 checks, 8/8 passing**, and confirmed no spreadsheets were modified; see [sanitized acceptance evidence](docs/PHASE_1B_ACCEPTANCE.md). It does not add Discord commands, import characters or change a spreadsheet. No-argument `python -m dragongear` still starts the existing bot with its existing configuration. Help/diagnostics use a separate CLI path without Discord tokens, SQLite, bot workers or live bot logs:

```powershell
# Fresh checkout only: preserve all existing environments; do not recreate them.
python -m venv .venv-phase1b
.\.venv-phase1b\Scripts\python -m pip install -e '.[dev,sheets]'
.\.venv-phase1b\Scripts\python -m pip check
.\.venv-phase1b\Scripts\python -m pytest -q
.\.venv-phase1b\Scripts\python -m dragongear --help
.\.venv-phase1b\Scripts\python -m dragongear sheets inspect --help
```

Dice-only installs can omit the `sheets` extra. Direct optional pins are google-api-python-client 2.170.0, google-auth 2.32.0 and requests 2.32.3; original runtime/dev pins remain unchanged. Current package version is 0.2.0; earlier Phase 1B reports retain their historical version context. Python 3.10.8 installation/tests passed, but the resolved Google API-core dependency warns that Python 3.10 is no longer supported for its future updates. See the report for the full resolution and limitations.

**User-run setup only:** create a dedicated Google Cloud project/service account and enable the Sheets API. Create a service-account JSON key only if organization policy permits; if key creation is prohibited, stop live acceptance and report the restriction. Store the key **outside this repository** and restrict OS access to your own account (Windows Security permissions; no group/public access). Never paste credentials into chat or copy them into fixtures. Share each selected workbook with the service-account email as **Viewer**; public-link sharing is unnecessary. The diagnostic never prints the email, key or tokens. Windows ACL verification is a manual setup requirement; POSIX files with group/other permission bits are rejected.

```powershell
$env:DRAGONGEAR_GOOGLE_CREDENTIALS = '<absolute path outside repository>/service-account.json'
.\.venv-phase1b\Scripts\python -m dragongear sheets inspect '<spreadsheet ID or canonical URL>'
$LASTEXITCODE
```

This environment variable is a **file path**, not JSON or a token. `.env.example` remains documentation only; no dotenv loading, ADC fallback, browser consent or domain-wide delegation is added. Only `https://www.googleapis.com/auth/spreadsheets.readonly` is requested. The custom bounded HTTP adapter permits Sheets GET and the fixed OAuth token endpoint, disables automatic redirects/retries and does not inherit proxy/netrc credentials. Networks requiring an authenticated proxy are not supported by this adapter.

Bare IDs (1–256 ASCII letters/digits/underscore/hyphen) and exact `https://docs.google.com/spreadsheets/d/<id>` URLs with optional `/edit` or `/view` and query/fragment are supported. The fragment/gid is ignored: detection is workbook-level. Published links, arbitrary hosts, Drive links, credentials/ports, encoded/traversal/extra path segments and invalid references are rejected locally; the supplied URL is never fetched.

Diagnostics display only the sanitized workbook title, system/template/status, constant structural evidence, read-only access and `Character import: Not implemented`. Exit codes: **0** recognized; **2** invalid input/credentials configuration/missing optional dependencies; **3** authentication/access; **4** API configuration/transient/network/malformed response; **5** unsupported/ambiguous. Unknown CLI arguments produce safe usage rather than starting the bot. No raw grid, formulas, service-account email or full reference IDs are logged. Do not enable verbose third-party HTTP debug logging around credentials.

Phase 1B-R reconciles `dnd5e_v0_1`, `dnd5e_v0_2`, `sw5e_v0_1_1` and `dbznd5e_v0_1` against supplied structural evidence. Five independent sanitized reference analogs are tested offline; the user subsequently verified all five live reference roles and three negative cases with DragonGearBot's dedicated service account. The bounded plan is one metadata request and two seven-range batches, at most **226 cells/mode, 452 total**. Exact literal/checkbox/table predicates, named tokens, qualified/local A1 checks and conflicts are in [template detection](docs/SHEET_TEMPLATE_DETECTION.md); earlier provisional assumptions are retained there only as labeled history. Missing/edited/localized structures fail closed. Recognition is structural, not character validation/importing or proof of formula/named-range integrity. Service-account sharing is not per-Discord-user authorization.

The completed live evidence is user-run/reported, not agent-run; no live IDs or credential paths are repeated here and closeout did not repeat live access. See [Phase 1B closeout](docs/PHASE_1B_CLOSEOUT.md) for fresh offline verification, preservation and the exact baseline proposal. Project version remains **0.1.0**; **v0.2.0 is a recommendation requiring separate release approval**, not an already-created release. Phase 1C is not implemented or authorized.

The current correction-pass results are in [Phase 1B-R implementation evidence](docs/PHASE_1B_R_IMPLEMENTATION.md): 1,495 offline tests pass, including all 114 unchanged baseline tests. Authentication, transport, dependencies and exit classifications were not changed during reconciliation.

## Phase 1C-A: transient character preview

`sheets preview` is a separate read-only local operation. It detects the accepted template, extracts a bounded evaluated snapshot into immutable memory-only models and displays it to the invoking terminal. It does **not** register, select, persist, refresh, spend resources or add Discord character commands. `sheets inspect` retains its existing shape-only output, including `Character import: Not implemented`; no-argument startup remains the existing dice/macro bot.

```powershell
# The reviewed workspace has the corrected installed .venv-phase1car.
# For a fresh checkout only, create a NEW isolated environment and install
# python -m pip install -e '.[dev,sheets]' there. Preserve existing environments.
# Reuse the Phase 1B external-key/Viewer setup; never send key contents to chat.
.\.venv-phase1car\Scripts\python -m dragongear sheets preview --help
.\.venv-phase1car\Scripts\python -m dragongear sheets preview '<spreadsheet ID or canonical URL>'
$LASTEXITCODE
```

Help/invalid-reference parsing precede authentication. No Discord token, macro database, bot logger or workers are needed. The optional Sheets extra, credential path and readonly scope are unchanged; `.env.example` is still documentation rather than automatic dotenv loading. Preserve all eight existing workspace environments: closeout creates/reinstalls none. The commands above describe optional operator usage, not an instruction to repeat live acceptance during closeout.

**CA11 acceptance is complete after reconciliation:** initial user-run campaign seven full passes/one partial, corrected positive reruns five/five passed; the original three negative live passes were not repeated. The user confirmed the final blank-SW exit0 and no spreadsheet modifications in both campaigns. The agent performed no live preview or independent screenshot/Drive audit. See [acceptance provenance](docs/PHASE_1C_A_ACCEPTANCE.md) and [fresh closeout verification / exact proposal](docs/PHASE_1C_A_CLOSEOUT.md). These current records supersede then-pending statements in the preserved historical implementation reports.

Successful previews exit **0** and distinguish `ready` (future registration review only) from `incomplete_identity` (blank/unfilled name or required class identity). A recognized template with invalid/unavailable required extraction data exits **6**, `invalid_character_data`, with safe issue codes/field addresses. Existing 2/3/4/5 reference/config/dependency, auth/access, API/network/response and unsupported/ambiguous-template categories remain unchanged. Genuine programming errors are not disguised as data failures.

Base abilities are optional reported metadata; effective Combat scores/modifiers/saves and skill totals are authoritative. Adjustments are never added twice. HP and point pools are sheet-reported, with inconsistencies shown rather than clamped/recomputed. For D&D slots **checked = expended**; legacy capacity/remaining stay unknown. Upgraded regular/Pact pools use the first reported-capacity boxes only. SW tracks share one character level and have independent Force/Tech pools. DBZ current BP is D31 and maximum BP E31; Power Level is reported, Arts ranks are independent safe textual labels and Arts die text is inert. The nine exact instructional custom rows are quiet only with unused contextual values; real partial configurations remain diagnosable.

Output is sanitized/bounded, with no source reference, raw formulas/grids, player name, key path or diagnostic export/log. See [exact extraction mapping](docs/CHARACTER_EXTRACTION_MAPPING.md), [historical implementation evidence](docs/PHASE_1C_A_IMPLEMENTATION.md) and [historical reconciliation evidence](docs/PHASE_1C_A_R_IMPLEMENTATION.md). Only four fixed profiles are recognized; this is not rules/formula validation or a transactionally consistent snapshot. Populated upgraded-D&D/DBZ&D remain synthetic-only; their live references were blank. Conservative text/header checks, possible upstream IFERROR masking, unknown legacy capacity, optional unavailable metadata, retained source HP discrepancies and the Google Python3.10 warning remain. No Phase 1C-B/C storage, grants, active selection, synchronization or character-aware dice commands are implemented. A future v0.3.0 release is recommended subject to separate approval; no version bump or release action is part of closeout.


## Phase 1C-B1: trusted local character registry (offline review)

`characters` (plural) is a standalone trusted operator CLI, distinct from future Discord commands. It uses a **separate explicit SQLite file**, never the macro DB. Init alone creates a registry; no bot startup wiring or production character database is provided. Existing `sheets inspect` and transient `sheets preview` are unchanged. B11 operator-run acceptance is pending; do not interpret automated tests as live acceptance.

The reviewed workspace has new isolated `.venv-phase1cb1` and `.venv-phase1cb1-base` environments; all prior environments remain untouched. For a fresh checkout only, create a NEW environment and install the existing dev/sheets extras there; do not overwrite existing environments. Cached list/status/show/select/active/clear/revoke and help work without Google dependencies; real register/refresh need the accepted optional Sheets extra and existing external restricted credentials. No automatic dotenv loading or background refresh.

Operator usage after review, with a NEW disposable path in an existing private directory **outside the repository**, never any macro/production DB (synthetic owner/guild identifiers only):

```powershell
$python = '.\.venv-phase1cb1\Scripts\python.exe'
$db = '<new private disposable database path>'
& $python -m dragongear characters --help
& $python -m dragongear characters --db $db init
& $python -m dragongear characters --db $db register --owner 1001 --alias blue '<existing populated user-controlled reference>'
& $python -m dragongear characters --db $db select --owner 1001 --alias blue --guild 2001
& $python -m dragongear characters --db $db active --owner 1001 --guild 2001
& $python -m dragongear characters --db $db show --owner 1001 --alias blue
& $python -m dragongear characters --db $db refresh --owner 1001 --alias blue
# Check echo $LASTEXITCODE immediately after each command.
```

Aliases are stable owner-scoped ASCII lowercase keys; one canonical source has one owner globally. Operator revoke then re-register is the only transfer/retarget path and clears old selections. Independent owner/guild and owner/DM selection, no fallback or automatic selection. CLI --owner is a **trusted host parameter**, not Discord authentication; B2 must use actual event identities. No guild-admin or cross-owner browsing, arbitrary owner-supplied sources or shared grants.

Snapshots are ready normalized last-successful reads, read-only resources, never live synchronization. Blank templates remain preview-only. Explicit manual refresh uses stored source; confirmed workbook access failure suspends show/select across all contexts until committed ready same-profile refresh (or deliberate revoke/re-register). Other failures preserve last-known-good with explicit stale/failure status; pending/interrupted attempts are not success. Revoke deletes logical records/selections, not guaranteed forensic erasure from SQLite pages/journals/backups.

Registry and journal contain sensitive normalized character data: use restricted OS directory/file permissions, protect backups, never commit/upload/export them. POSIX modes enforced; Windows ACL restriction requires operator verification and is not claimed audited or encrypted. Portable path checks are not a general hostile-filesystem sandbox. No migration/repair of existing databases. No Discord character commands, bot registry wiring, automatic sync, character-aware rolls, resource mutation or sheet writeback. See [exact schema/codec/transactions](docs/CHARACTER_REGISTRY_SCHEMA.md) and [implementation evidence/B11 handoff](docs/PHASE_1C_B1_IMPLEMENTATION.md).
