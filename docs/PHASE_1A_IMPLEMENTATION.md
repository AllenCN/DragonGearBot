# Phase 1A implementation evidence

Completed locally on 2026-12-25. **Ready for manual Discord acceptance**, with the explicitly documented safe syntax subset below. No real Discord login, deployment or external application registration was performed. The production prefix remains undecided and required configuration.

## Work-package status

| Package | Status | Delivered |
|---|---|---|
| 1A.1 Configuration/foundation | Complete | Installable src package, explicit module startup, required prefix/token, separate DB, optional owner, bounded settings and rotating application logs |
| 1A.2 Expressions | Complete | Six standalone aliases, first-`#` splitting, untouched comment/raw explanation, fractional finite numeric results |
| 1A.3 Dice service | Complete | Roll, iterative/DC, ordered labeled batch, all five stat presets and disclosed fallback |
| 1A.4 Safety/RNG | Complete for safe subset | Source-inspected evaluator, lexical gate, work limits, serialized shared RNG, bounded worker admission and per-user rate limit; unsupported syntax below |
| 1A.5 Discord | Complete locally | Traditional commands/cogs, aliases, real parser tests using fake transport, DM/guild paths, mention suppression, bounded formatting and error handling; live acceptance pending |
| 1A.6 Macros | Complete | Explicit idempotent SQLite initialization, user isolation, exact names, atomic successful-use increments, overwrite reset and persistence |
| 1A.7 Tests/docs | Complete | 114 passing automated tests, README, example configuration and this report; manual checks pending |

No Phase 1B work was started.

## Inventory, files and architecture

Confirmed starting workspace: `C:\Users\ssj5g\Desktop\VSCodeWorkspace\PythonProjects`. The existing `DragonGearBot` directory was empty (including hidden-file inventory). It was the unambiguous named target. No applicable `AGENTS.md` was found in the target or workspace ancestry. All authored project files and environment changes are inside `DragonGearBot`; the contract and `RollBot/DiceGear.py` were read only.

Added authored files (none existed in target initially):

```text
.env.example
.gitignore
pyproject.toml
README.md
docs/PHASE_1A_IMPLEMENTATION.md
src/dragongear/__init__.py
src/dragongear/__main__.py
src/dragongear/config.py
src/dragongear/dice/__init__.py
src/dragongear/dice/models.py
src/dragongear/dice/expressions.py
src/dragongear/dice/service.py
src/dragongear/storage/__init__.py
src/dragongear/storage/macros.py
src/dragongear/discord/__init__.py
src/dragongear/discord/bot.py
src/dragongear/discord/formatting.py
src/dragongear/discord/cogs/__init__.py
src/dragongear/discord/cogs/dice.py
src/dragongear/discord/cogs/macros.py
tests/conftest.py
tests/test_core.py
tests/test_discord.py
```

Generated ignored artifacts: local `.venv`, pytest/Python caches and editable-install egg metadata. No live DB, token file or live bot log was created in the project; startup tests write only under pytest temporary directories. Package build temporaries and pip downloads use normal temporary/cache locations.

The proposed layout was retained. `expressions.py` is a complete lexical safety gate, not a second arithmetic/dice evaluator. `rolldice.roll_dice(..., functions=False)` alone evaluates. Dataclasses and the service have no Discord imports. Startup owns configuration, logging, thread-pool creation, schema initialization, cog registration and connection. Importing all package modules starts none of those operations. Bot construction alone does not open SQLite or create workers.

`MacroStore` uses short-lived explicitly closed connections and parameterized queries. `BEGIN IMMEDIATE` keeps expression lookup, evaluation and use increment consistent against concurrent save/delete; errors roll back. This intentionally serializes macro writers and can cause a friendly storage error if its 5-second lock wait expires. Service RNG operations have one process-wide reentrant lock. Discord work is admitted before executor submission, fails as busy at capacity and remains accounted for after coroutine cancellation until actual completion. Thread timeouts are not used as an execution-safety claim.

For predictable Discord limits, batch/macro/stat results use one field per embed, potentially one message per result, rather than packing every result into a single embed. All evaluation completes before batch output begins. No partial batch success response occurs on evaluation failure; transport failure partway through sending may leave already-delivered messages, and does not roll back RNG or macro counts.

## Verified environment and commands

| Component | Tested version |
|---|---|
| Python | CPython 3.10.8, Windows 64-bit |
| SQLite runtime | 3.37.2 |
| DragonGearBot | 0.1.0 editable install |
| py-rolldice | 0.4.0 (same version found in reference interpreter) |
| discord.py | 2.3.1 (existing reference environment version) |
| regex | 2023.3.23 |
| aiohttp | 3.8.4 |
| pytest | 9.0.2 |
| setuptools | 65.5.1 (final local build backend) |
| wheel | 0.45.1 |
| pip | 22.2.2 |

Relevant runtime transitive versions: aiosignal 1.3.1, async-timeout 4.0.2, attrs 22.2.0, charset-normalizer 3.1.0, frozenlist 1.3.3, multidict 6.0.4, yarl 1.8.2, idna 3.4. Test dependencies: exceptiongroup 1.3.2, iniconfig 2.3.1, pluggy 1.7.0, tomli 2.5.0, colorama 0.4.6, packaging 25.0, Pygments 2.19.1, typing_extensions 4.13.2. Other packages are visible through system-site-packages but are not application dependencies or imports.

Commands executed from project directory unless otherwise specified:

```powershell
# Initial inventory and preservation (from workspace, before edits)
Get-ChildItem -Force DragonGearBot
git -C DragonGearBot status --short
git -C RollBot status --short
Get-FileHash RollBot/DiceGear.py -Algorithm SHA256
python --version
py -0p
# Read reference anchors and installed rolldice source/metadata; never import legacy script.

python -m venv .venv
# Initial sandbox install attempt (failed; installed nothing):
.\.venv\Scripts\python -m pip install py-rolldice==0.4.0 discord.py==2.7.1 pytest==9.0.2
python -m venv --system-site-packages .venv
# Explicit index still unavailable within sandbox (failed):
.\.venv\Scripts\python -m pip install --index-url https://pypi.org/simple pytest==9.0.2
# Network-enabled tool execution, project-local installations only (succeeded):
.\.venv\Scripts\python -m pip install --index-url https://pypi.org/simple pytest==9.0.2
.\.venv\Scripts\python -m pip install --index-url https://pypi.org/simple wheel==0.45.1
.\.venv\Scripts\python -m pip install --index-url https://pypi.org/simple setuptools==65.5.1
.\.venv\Scripts\python -m pip install --no-build-isolation -e .
.\.venv\Scripts\python -m pytest -q --tb=short
.\.venv\Scripts\python -m compileall -q src
.\.venv\Scripts\python -m pip freeze --local
.\.venv\Scripts\python -m pip list --format=freeze
.\.venv\Scripts\python -m dragongear
# Final preservation
Get-FileHash ..\RollBot\DiceGear.py -Algorithm SHA256
git -C . status --short
git -C ..\RollBot status --short
```

The initial Discord 2.7.1 install request did not succeed or install anything. Final runtime pin is the actually inspected existing 2.3.1, as preferred by the contract; dependency versions were not changed to fix test behavior. An initial editable installation failed because wheel was missing; installing the declared wheel build requirement and a setuptools version satisfying the declared minimum resolved it. Final editable wheel build/install succeeded with setuptools 65.5.1. Runtime packages were reused read-only through the local environment's `include-system-site-packages=true`; no global dependencies were installed or upgraded.

Final suite: **114 passed, 0 failed, 0 skipped**, in **2.33 seconds**. Compileall passed. Earlier intermediate runs caught test-harness issues: Windows asyncio's internal loopback socketpair was blocked by the offline guard, fake bot user lacked help display name, and AllowedMentions uses object identity rather than value equality. Those harness issues were fixed; the guard still blocks external connections. Rate limiting was verified once per actual top-level invocation and excluded help visibility probes. Tests restore shared RNG state after each case.

`python -m dragongear` with missing launch configuration exits clearly with `Invalid configuration: check required token, prefix, owner, database and safety settings.` and creates no DB/logs. A separate automated test supplies placeholder configuration and stubs `Bot.run`, proving entry-point wiring, rotating log bounds and token non-disclosure without connecting. Offline `setup_hook` tests initialize temporary SQLite and register all cogs. No claim of a successful live Discord login is made. A clean fresh-environment network install was not separately repeated; the documented editable src install was verified with reused runtime dependencies.

## Acceptance matrix

| ID | Status and evidence |
|---|---|
| A01 | Automated pass: `test_imports_no_side_effects` imports every module in a fresh subprocess with network/DB/logging/startup traps; configuration parametrizations reject missing/invalid settings; custom prefix and secret-free repr checked. Startup subprocess rejects missing config without artifacts. |
| A02 | Automated pass: all six alias parametrizations, unrelated-word and operator-case preservation, first-marker comment preservation. |
| A03 | **Actual installed library** pass: dice, mixed dice, arithmetic, decimal/fractional arithmetic including exact `4/3`, advantage/disadvantage, parentheses, keep high/low, single rerolls, floor division, modulo, signs and internal whitespace. Totals are never cast to int. |
| A04 | Injected deterministic totals verify ordering, sum, equality success, below-DC failure and no-DC/0 semantics; invalid counts/DC rejected. Actual library iteration exercised through stat presets and fake Discord commands. |
| A05 | Actual library tests for ordered labeled batches of 1/25; rejected 0/26/empty label and invalid expression. Stub ensures full prevalidation before RNG on safety failures. Actual evaluation failure (`1/0`) sends no batch success. Real Discord parser rejects odd tokens; 25 long output fields retain totals. |
| A06 | Actual seeded-library sequence reproducibility; stubbed nanosecond time and seed spy; unauthorized explicit rejection; no implicit reseeding. Thread/event test holds a complete iterative operation while a reseed waits. Fake owner/nonowner command checks ensure no seed is echoed. Batch uses the same lock. |
| A07 | Actual library runs all five presets plus unknown/default cases; count/expression/fallback assertions. Real command parser handles multiword preset remainder. |
| A08 | Temporary actual SQLite: save/overwrite/deferred validation/roll/list/stats/delete, case-sensitive duplicate protection, user isolation, new store reopening same DB, failed roll unchanged, 32 concurrent increments with ordered unique use numbers, large text IDs and SQL-like names. Fake Discord send failure retains successful use count. |
| A09 | Parametrized bounded rejections for excessive length/dice/sides/iterations, multiple dice terms and expanded aliases, aggregate batch/iter work, nonfinite/unsupported results, invalid syntax, powers, explosions, impossible/repeated rerolls, invalid keep/reroll bounds. Tests accept limit-edge dice counts without probabilistic assertions. No dangerous construct is sent to the evaluator. |
| A10 | **Real discord.py, fake transport**: command/alias registry, actual parsing including quotes/DM/guild, hidden seed, help, ignored bot messages, owner permissions, friendly argument/permission/send errors, output lengths/truncation/totals/mention suppression, rate limit and cancellation-aware worker admission. Live developer-portal intents and permissions remain manual. |
| A11 | Source inspection/search: no legacy/ASS/Google imports or dependencies in src/pyproject. No character integration. Reference SHA-256 unchanged, git unavailable at both ends. All writes scoped to empty DragonGearBot target or normal tool temporary/cache artifacts. |
| A12 | **114/114 pytest pass**, no skips, compileall pass; editable package build/install and missing-config launch verified. Placeholder transport startup test verifies configured launch wiring. Live token/Discord acceptance pending. |

## Supported syntax, policies and residual limits

Supported: `NdS` and `dS` (including `D`), mixed dice, `+ - * / // %`, parentheses, unary signs, finite literals, `K/k` keep operators, lowercase one-time reroll `r`, `rN`, `r<N`, `r>N`, and six standalone lowercase aliases. Original/expanded expression, numeric result, raw explanation and optional comment are retained. Only formatting copies receive multiplication/strikethrough changes.

Disabled: `**`/`^` powers, all `!` explosions/penetration, uppercase repeated `R`, function calls, percentile shorthand `d%`, inline success/failure syntax, individual `a/s/m` modifiers and unlisted constructs. Full lexical coverage prevents trailing or nested unsafe constructs bypassing limits. Unsupported syntax produces a concise error; syntax is not silently rewritten to a substitute evaluator.

**Library conflict/deviation:** installed 0.4.0's `X/x` branch returns `sum(group_result[:num_to_drop])` while explaining the other slice as retained. `test_library_drop_conflict` forces rolls `[6,4,2]`; actual `3d6X1` returns 6 while explanation is `[4,2 ~~ 6]`. Drop operators are therefore disabled rather than reproducing incorrect totals or patching the dependency. Equivalent retained-dice `K/k` forms are available. This and unbounded-operator rejection are documented safe-subset restrictions under the contract stop conditions; no alternate evaluator or speculative worker architecture was introduced.

Defaults/maximum ceilings: 256 original and expanded expression characters; 1000 base dice summed over all terms per expression; 1000 sides; 25 iterations; 25 batch pairs; 2500 worst-case random draws across a command, with each single-reroll die charged twice. Configurable settings can lower these ceilings. Output setting is 512–1800 characters (default 1800); minimum preserves space for all bounded numeric totals. Embed fields capped at 1024, names/titles 256, one field per embed; plain output splits. Macro names 128, stored expressions/labels 256. Per-user rate: five top-level commands per ten seconds. Default workers: two, configurable 1–8; excess work is rejected before submission. Smaller custom limits can intentionally reject preset operations that exceed them.

Safety relies on bounded accepted input, fixed-size dice groups, finite single rerolls, no powers/functions and the inspected dependency; it is not a hard sandbox for arbitrary future evaluator versions. Runtime version pins must remain reviewed. SQLite can wait up to five seconds for a writer. Multiple independent bot processes would not share the in-memory RNG lock or RNG state; use a single process for this configuration. Large result sets require multiple Discord sends; transport failures cannot undo already completed rolls. Prefix selection, real Discord connectivity and operational behavior in the intended server remain manual.

Macros overwrite by resetting uses to zero. Syntax validation remains deferred until execution. Usage increments only after successful evaluation; send failures do not undo it. Random ordinary reseed uses current nanosecond system time; explicit integer seeds are owner-only, hidden from output. Shared RNG is never seeded before each roll. Reseeding does not improve odds. No macro migration is performed.

## Preservation, blockers and manual handoff

Both initial and final `git status --short` checks for DragonGearBot and RollBot returned **not a git repository**. No `.git` was created; a meaningful Git diff/status is unavailable. Preservation evidence is the initial empty-target inventory, scoped authored file list, read-only reference access and matching SHA-256:

```text
Reference: C:\Users\ssj5g\Desktop\VSCodeWorkspace\PythonProjects\RollBot\DiceGear.py
Before: DBC5E89D407D47E076E15E101A4E8B839CB8394AF8748597568CA38493BD6524
After:  DBC5E89D407D47E076E15E101A4E8B839CB8394AF8748597568CA38493BD6524
```

No original DiceGearBot files, macros.json, ASS Engine, existing games, Google Sheets, live user data or external applications were modified. No real secrets, administrator IDs, server emoji IDs or live user data were copied. Local test IDs and placeholder tokens are synthetic. No global package installation, repository initialization, commit, push, remote creation or deployment occurred. Initial sandbox package-index access failed; network-enabled project-local installs resolved that blocker. There are **no remaining automated implementation blockers**. Remaining limitations are the disclosed safe syntax subset and manual acceptance.

Installed metadata attribution: `py-rolldice 0.4.0` by Finian Blackett has License UNKNOWN, GPLv3 classifier, and bundled LGPLv3 LICENSE text (inconsistent metadata, disclosed in README). discord.py 2.3.1: MIT; regex 2023.3.23: Apache Software License; pytest 9.0.2: MIT License-Expression. No license for the new repository was invented.

Exact fresh local setup and launch, from `DragonGearBot` in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e '.[dev]'
.\.venv\Scripts\python -m pytest -q
$env:DRAGONGEAR_TOKEN = '<your separate bot token>'
$env:DRAGONGEAR_PREFIX = 'dgb.' # LOCAL EXAMPLE ONLY, not a final prefix decision
$env:DRAGONGEAR_DB_PATH = 'data/dragongear.sqlite3'
# Optional: $env:DRAGONGEAR_OWNER_ID = '<your own user ID>'
.\.venv\Scripts\python -m dragongear
```

`.env.example` is documentation, not an automatically loaded file. The existing local environment already has the editable install; tests can be rerun directly with its Python. For a fresh machine dependency installation needs network access; the suite itself is offline and credential-free. Manual portal/app setup and all command/permission examples are in README.

Pending manual acceptance (neither passed nor failed):

1. User creates separate Discord application/token, enables Message Content Intent and invites with minimal channel permissions.
2. Confirm chosen configurable prefix and DiceGear coexistence; verify bots are ignored.
3. Run single roll, iterative/DC, labeled batch and all desired stat presets in guild/DM.
4. Save/roll/list/stats/delete a private macro; restart process and verify persistence and count.
5. Check ordinary time reseed, authorized explicit seed and unauthorized explicit rejection.
6. Confirm readable embeds, mention suppression, intact command messages and graceful missing-permission/send behavior in the target server.

**Phase 1B was not started. No unauthorized commit, push or deployment occurred.**
