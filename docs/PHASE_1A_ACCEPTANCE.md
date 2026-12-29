# DragonGearBot Phase 1A acceptance

Recorded during Phase 1A-C on 2026-12-26 for v0.1.0. The final production command prefix remains undecided and configurable through required `DRAGONGEAR_PREFIX`; no production default is selected.

## Provenance

The project owner stated that Phase 1A automated implementation and manual functional acceptance passed. The Phase 1A-C contract supplies the following user-reported checklist, transcribed verbatim. These are historical user-reported live results, not Discord tests newly executed by the closeout agent. Individual execution dates, server/channel identities and transcripts were not provided and are not inferred.

- [x] Bot connectivity and help
- [x] Standard dice rolling
- [x] Advantage and disadvantage
- [x] Mixed dice and fractional arithmetic
- [x] Roll comments
- [x] Iterative rolling without DC
- [x] Iterative rolling with DC
- [x] Batch rolling
- [x] All five character generation presets
- [x] Macro creation and execution
- [x] Macro persistence after restart
- [x] Macro overwrite and deletion
- [x] Deterministic RNG reseeding
- [x] Time-based RNG reseeding
- [x] Invalid input handling
- [x] Direct message functionality
- [x] DiceGearBot coexistence
- [x] Readable output and intact command messages

**User-reported manual functional acceptance: 18/18 passed.** No live Discord connection was made during Phase 1A-C.

## Automated evidence

| Evidence | Provenance and result |
|---|---|
| Phase 1A suite | Historical [implementation report](PHASE_1A_IMPLEMENTATION.md): 114 passed, zero failures/skips, 2.33 seconds, Python 3.10.8, py-rolldice 0.4.0, discord.py 2.3.1. The original implementation environment used system-site-packages. |
| Phase 1A-C isolated installation | Fresh project-local `.venv-closeout`, Python 3.10.8, system-site-packages false, user site disabled; declared editable package and dev dependencies installed successfully using normal build isolation. |
| Phase 1A-C dependency verification | Package version 0.1.0; py-rolldice 0.4.0 and discord.py 2.3.1 verified in the isolated environment; `pip check`: `No broken requirements found.` |
| Phase 1A-C complete suite | Existing unchanged suite: **114 passed, zero failed, zero skipped, 2.12 seconds**. No added/removed tests or unexplained count differences. |
| Phase 1A-C compilation | `python -m compileall -q src` exited 0. |
| Startup/import wiring | Existing tests cover all-module import without startup side effects, sanitized missing-config launch and placeholder-token startup with `Bot.run` stubbed. No real token or live transport is used. |

The suite exercises the actual installed dice library, deterministic injected results, temporary SQLite persistence/concurrency and real discord.py parsing with synthetic contexts and fake transport. It restores RNG state and blocks external sockets; Windows asyncio's local loopback socketpair remains permitted. The closeout runner removed all `DRAGONGEAR_*` variables from the test subprocess environment and disabled third-party pytest plugin autoload, without changing the launching environment. No live database, credential file or log was used for test data.

Exact clean-install commands, resolved dependency versions and preservation/Git evidence are in [Phase 1A-C closeout](PHASE_1A_C_CLOSEOUT.md).

## Accepted limitations and unverified live edges

The existing safe syntax subset and behavior are unchanged. Standard dice, mixed arithmetic, six aliases, keep-highest/lowest `K/k` and finite single rerolls `r` remain supported. Disabled syntax remains powers, explosions/penetration, repeated rerolls `R`, function calls, percentile shorthand, inline success/failure comparisons, individual modifiers and unlisted constructs. `X/x` drop remains disabled because py-rolldice 0.4.0 totals conflict with its retained-dice explanation; `K/k` alternatives remain available. No evaluator or dependency patch was made.

Safety ceilings, rate limits, aliases, macro schema, deferred save validation, case-sensitive per-user names, overwrite use-count reset, atomic successful-use increments and shared serialized RNG semantics are preserved. Reseeding does not improve odds. Batch results still use separate bounded embeds rather than grouped presentation. Transport failure does not undo completed evaluations/counts.

The licensing disclosure remains unresolved: py-rolldice 0.4.0 reports `License: UNKNOWN`, a GPLv3 classifier and an included LGPLv3 license document. This inconsistency was reconfirmed in the isolated installed package. No legal resolution or new project license is asserted.

The checklist does **not** separately establish these live checks:

| Live edge case | Available evidence / outstanding status |
|---|---|
| Non-owner explicit-seed rejection | Automated fake-context permission tests passed; separate live non-owner check unreported. |
| Cross-user macro isolation | Automated temporary SQLite user-isolation tests passed; separate live cross-user check unreported. |
| Missing permissions / failed sends | Automated fake send/permission error tests passed; separate live missing-permission check unreported. |
| Mention suppression | Automated allowed-mentions checks passed; separate live mention-suppression check unreported. |

These are unreported live edge cases, not failed tests and not inferred passes. Further live checks require separate authorization; closeout does not require a new live connection.

Grouped batch embeds and investigation of DiceGear/ASS Engine drop-operator usage remain backlog items. No other project was inspected for that investigation. Phase 1B is not started. This evidence supports review of the v0.1.0 baseline; staging, committing and tagging require subsequent explicit authorization.
