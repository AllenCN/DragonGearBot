# Phase 1C-A character extraction mapping

Scope: **read-only transient preview**, version remains 0.2.0. Design input is the supplied Phase 1C-A contract, user's sanitized base-header clarification and bounded Phase 1C-A-R rank/placeholder corrections. These are supplied reconnaissance labels, not a new live read by the agent. No credentials, live IDs/character records/formulas or screenshots are included here. **Functional acceptance is complete after reconciliation:** initial CA11 seven full passes/one partial; corrected positive CA11-R five/five passed, original three negative live passes retained without rerun. See [accepted user-run evidence](PHASE_1C_A_ACCEPTANCE.md) and [fresh offline closeout / proposal](PHASE_1C_A_CLOSEOUT.md), which supersede pending statements in the unchanged historical [implementation](PHASE_1C_A_IMPLEMENTATION.md) and [reconciliation](PHASE_1C_A_R_IMPLEMENTATION.md) reports. Exact mappings and validation policies below are unchanged by closeout.

## Responsibilities and read plan

`characters.models` contains frozen typed dataclasses/enums only. `fields` declares addresses/headers. `validation` and `extractors` are pure bounded functions over validated read results. `service` injects client/clock, reuses detector evidence and requests the one extraction batch. `formatting` returns a local bounded string; the existing diagnostic CLI prints it and closes the client. No storage/auth/Discord/RNG dependency in the model/extractor; no user grants, registration, active selection or sync engine.

The existing `inspect_workbook(client, reference) -> (Workbook, Detection)` interface is preserved. Its implementation delegates to `_inspect_with_evidence`, which additionally returns **only the already-read unformatted marker ranges** internally. Public inspect output/exit codes/counts are unchanged; it does not become a character importer. Recognized preview reuses those ranges for resources, not another marker fetch or formula-mode extraction.

Detection remains metadata first plus the accepted seven disjoint marker probes in UNFORMATTED_VALUE and FORMULA, at most **226 cells/mode / 452 total**. Unsupported/ambiguous templates short-circuit without extraction. Successful detection permits exactly one additional UNFORMATTED_VALUE batch:

| Exact extraction range | Cells | Applicability |
|---|---:|---|
| `'Sheet'!B2:I5` | 32 | All |
| `'Sheet'!B9:I20` | 96 | All |
| `'Sheet'!H22:I26` | 10 | All |
| `'Creation'!A3:B4` | 4 | All |
| `'Creation'!A9:B10` | 4 | All |
| `'Creation'!D10:G10` | 4 | D&D/DBZ only |
| `'Combat'!F1:J9` | 45 | All |
| `'Combat'!F15:J51` | 185 | All |
| **Maximum** | **380** | **8 ranges; SW 376 / 7 ranges** |

Maximum **four logical Sheets requests / 832 requested cells across all representations**; lower when OtherReference is absent. Existing 16-range/512-cell batch, response, scope, timeout, redirect/retry policies are unchanged. Some new fixed Creation header rectangles include cells already observed during detection; these validate current class layout and are not repeated marker-range/resource requests. No dynamic cell-derived ranges, formulas, named-range discovery, compendia, full grids, URLs or writes.

Skip known-infeasible whole rectangles, never clip/pad/fetch outside known dimensions. All extraction rectangles carry structural/identity evidence: an unavailable planned rectangle yields typed error 6 before the extra batch, not fabricated blanks or a new template guess. Missing dimensions allow fixed bounded probes. Missing optional cells **inside valid returned ranges** can be unavailable with issues. A malformed/unreturned API rectangle is existing response error 4; trailing ragged cells are Missing, not false/zero. Extraction values take precedence for overlapping Creation anchors. No transactional isolation across requests; visible header/class-layout drift fails 6 and no automatic reread/reclassification is attempted.

## Identity, progression and timestamp

| Normalized field | Source | Structural label |
|---|---|---|
| Name | Sheet C2 | B2 Name |
| Race/species, optional | Sheet F2 | E2 Race |
| Size, optional | Sheet C4 | B4 Size |
| Character level, positive integral | Sheet C5 | B5 Level |
| XP, optional finite number | Sheet E5 | D5 EXP |
| To-next value, optional finite number | Sheet H5 | G5 To Next |
| Proficiency, integral | Sheet I2 | H2 Prof. Bonus |

No fallback from workbook title/player name/class concatenations. Player Sheet C3 and displayed Sheet F3/F4 are never imported. Names/classes retain meaningful punctuation, Unicode and whitespace within text bounds.

D&D/DBZ: Creation A3/A4/A9/A10 must be Class: / Subclass: / Additional Class: / Additional Subclass:. Primary name/subclass B3/B4, class level D10; additional name/subclass B9/B10, class level G10. A default numeric class level without a selected name creates **no class entry**. Named track with missing level is incomplete identity; malformed/nonpositive present level is error 6. Named additional track without primary is incomplete. Keep authoritative Sheet C5 and reported track levels; discrepancy of their sum is warning only, never an adjustment.

SW: Creation A3 Gestalt Classes:, A9 Gestalt Subclasses:; A5 Gestalt Hit Die: is already a detector anchor. Names B3/B4, subclasses B9/B10. Tracks store `shared_level=True` and no fictional per-track advanced level; the one character level remains Sheet C5. Do not request D10:G10, sum tracks or parse display text.

Successful snapshot time comes from an injected/default UTC-aware clock after reads, normalized to UTC. A naive/broken clock is a programming error. Timestamp is not persistence, caching or refresh. The validated opaque source reference exists in memory with hidden repr and is not emitted/logged/persisted. The result contains normalized fields/issues, no raw grids/formulas.

## Abilities, saves and exact supplied headers

| Code | Base score/mod | Save proficiency bool | Effective Combat score/mod/save |
|---|---|---|---|
| STR | Sheet B11/C11 | C14 | G17/I17/J17 |
| DEX | Sheet D11/E11 | E14 | G18/I18/J18 |
| CON | Sheet F11/G11 | G14 | G19/I19/J19 |
| INT | Sheet B17/C17 | C20 | G20/I20/J20 |
| WIS | Sheet D17/E17 | E20 | G21/I21/J21 |
| CHA | Sheet F17/G17 | G20 | G22/I22/J22 |

Base score/mod are optional metadata, never substitutes for effective values. No base save totals are retained; Sheet I10/I12/I14/I16/I18/I20 never replace effective Combat J17:J22. Combat H adjustments and skill I adjustments are already reflected in effective totals and are not added again. No level-derived proficiency/modifier formulas or homebrew caps.

User-confirmed headers within the existing Sheet B9:I20 rectangle:

- B9 Strength (STR), D9 Dexterity (DEX), F9 Constitution (CON), B15 Intelligence (INT), D15 Wisdom (WIS), F15 Charisma (CHA).
- B10/D10/F10 and B16/D16/F16: Score. C10/E10/G10 and C16/E16/G16: Mod.
- B14/D14/F14 and B20/D20/F20: **Save Prof.?** (period and question mark significant).
- H9 Saving Throws; H10/H12/H14/H16/H18/H20: STR/DEX/CON/INT/WIS/CHA.

Combat F15 Attributes and Saving Throws; F16:J16 Attribute / Score / Adjust Score / Mod / Save; F17:F22 Strength / Dexterity / Constitution / Intelligence / Wisdom / Charisma. All required evaluated header comparisons case-fold, trim and collapse whitespace at their fixed addresses; punctuation is preserved. No broad substring/whole-sheet searches or extra formula-mode reads to prove header literal origin. This clarification resolved the initial implementation stop; no guessed base anchors or extra probes were introduced.

## Skills, passives, combat and HP

Combat F23 Skills; F24:J24 Skill / Attribute / Prof? / Adjust Total / Total. Standard rows **25–42** must have valid F name, G known STR/DEX/CON/INT/WIS/CHA, H tier and integral J total. Names/order are sheet-defined, including SW Technology/Lore/Piloting; no hardcoded D&D skill alias/resolver. Tier tokens after normalization: blank→none, Half→half, Prof→proficient, Expert→expertise. Booleans/numeric/unknown tokens do not become none. Skill I is not imported or applied again.

Custom rows **43–51** import only complete meaningful rows. No ability means no skill, even with a displayed zero. Blank unused rows are quiet; name prefixes `add `, `enter `, `select `, `choose `, `custom skill` with no ability are treated as instructional placeholders. Other partial/configured rows are omitted with a typed warning; invalid custom tiers get an explicit tier issue. Different unrecognized instructional wording may produce a harmless partial-row warning. This is a documented placeholder policy, not a claim about all future custom layouts. Duplicate normalized names among otherwise importable standard/custom rows cause error 6; no overwriting/first-match selection.

Phase 1C-A-R additionally recognizes these **row-specific exact** instructional labels using case-fold/trim/collapsed-whitespace normalization:

| Combat name cell | Exact label | Sheet provenance only (not read) |
|---|---|---|
| F43 | Here is | B42 |
| F44 | where you | B43 |
| F45 | can enter | B44 |
| F46 | custom | B45 |
| F47 | skills | B46 |
| F48 | as | B47 |
| F49 | desired | B48 |
| F50 | or | B49 |
| F51 | needed | B50 |

Omit a matching row quietly only when G ability/H tier/I adjustment are absent, None, empty or whitespace-only strings, and J is numeric zero (finite int/float, excluding bool), or genuinely absent/None/empty under the existing blank-total policy. Whitespace-only J, numeric text, bool, malformed or nonzero totals are not unused zeros. Blank adjustment differs from numeric zero or False, which are configured evidence. No need for all nine phrases to coexist. A complete valid skill with one of these names imports normally, keeping effective J and duplicate checks. A phrase in another row has no new exemption. Guard failure routes to normal validation: missing/whitespace ability yields `incomplete_custom_skill` at F, malformed tier with missing ability yields `invalid_proficiency_tier` at H; otherwise existing valid/invalid skill handling applies. This local branch precedes the old placeholder branch so configured exact instructions cannot disappear. The older prefix policy is unchanged; no fuzzy/substring or new prefix matching, no added Sheet probes, no adjustment calculation.

Sheet H22 Passives is required layout evidence; H23:I26 are optional name/value pairs, preserving reported labels/order and finite values. There is no hardcoded named/four-passive rule: only meaningful pairs in the four bounded source rows are included. Missing/invalid optional pairs are omitted with issues, never invented zeros.

Combat F4:J4: Prof. Bonus / Initiative / Walking Speed / Inspiration / AC. F5 Character Health; F9 Temp HP, G9 Current HP, I9 Max HP, J9 Max HP Adjust. Values: F1 optional proficiency consistency metadata, G1 initiative, H1 walking speed, I1 Boolean inspiration, J1 AC; F6 temporary HP, G6 current HP, I6 **adjusted maximum**, J6 optional separate max adjustment. The adjustment is not added to I6. Current over max or negative reported HP/speed gets a warning; values are preserved, not clamped, and blank defaults remain previewable. No hit dice, death saves or movement/health transactions.

## Typed read-only resources from marker values

**Checked = expended**, including Pact. Physical regular cells: level 1 L23:O23; levels 2–5 L:N of rows24–27; levels6–7 L:M of rows28–29; levels8–9 L of rows30–31.

- Legacy: capacity/usable expended/remaining are unknown. Preserve Boolean states and bounded count of marked physical boxes only, with neutral `legacy_capacity_unknown`. Do not infer from geometry, unchecked boxes or levels. K36 Other/K37:O37 is not a proven Pact pool and is not exposed as one (`pact_supported=False`, pact absent).
- Upgraded: P23:P31 integral capacities must be within 0..physical count. Count true only in first n left-to-right; expended=count true, remaining=n−expended. Marked boxes outside n generate `marked_outside_capacity`, not extra expended/available slots. Missing/invalid capacity makes that optional pool unavailable, not zero/full geometry.
- Pact upgraded: P37 capacity0..5, K37:O37 same first-n rule, separate from regular. Slot level is evaluated Creation I8: integral1..5 when positive capacity; zero or categorical N/A when no pool. Preserve N/A as typed `PactLevel.NOT_APPLICABLE`, not numeric coercion. Missing/inconsistent level makes the pool unavailable. Explicit supported zero pool differs from legacy absent capability. Do not parse the dynamic heading or derive progression.

SW pools: Force K6/L6/N6/O6 and Tech K28/L28/N28/O28 = temporary/current/reported max/separate max adjustment. Never add adjustment/temporary to maximum. DBZ: SP K23/L23/N23/O23 similarly; current BP **D31**, max BP **E31**; PL **D32 evaluated result**, not a recomputation. Arts Energy/Focus/Soul K28/L28/M28, lookup rank N28, die text O28 inert. No dice parser/evaluation for die text. BP has no invented temporary amount. Missing/malformed optional numeric resources are None/unavailable with issues; negative/over-cap reported point amounts are retained but marked inconsistent/unavailable, without invalidating healthy core. No costs, spending, rests or writes.

Arts fields `energy`, `focus`, `soul`, `lookup_rank` are independently optional **str | None**, not numeric. Each is a nonempty safe textual label of at most64 characters containing at least one Unicode letter (`str.isalpha`); retain case, punctuation and meaningful whitespace exactly. No vocabulary/order/enum/legality check, rank conversion or lookup computation. Numeric scalars, booleans, numeric-only or letterless strings, composites and unsafe/overlength labels become None with `invalid_text` at their precise K28/L28/M28/N28 address; absent/whitespace-only labels use `optional_unavailable`. Healthy core remains previewable; no rank-only error6 and no `invalid_number` for valid labels. Transport-invalid composites/nonfinite values remain response error4 before extraction. Existing optional safe-text checks apply, including formula/error prefixes, links/contact patterns and non-whitespace control/format characters. O28 remains separate bounded inert text; e.g. `C/C/C`, independently reported lookup `B`, die `+1d6` is displayed, never evaluated. Rank display uses the same reference redaction and text sanitation as other text fields.

## Validation, readiness and output bounds

JSON int/float scalars only for numeric fields, finite and excluding bool/numeric strings. Integral-valued finite floats are accepted for integral fields without truncation; level/class level must be positive. Effective scores/mods/saves, standard skill totals, proficiency, AC and initiative must be integral. HP/points/speed/XP/PL may be finite reported numbers; no rounding/RAW cap/independent rules engine. Arts ranks are optional text as specified above. Existing API client rejects NaN/inf/malformed envelopes as response error4; pure required-field validation also rejects them as character data error6 if injected directly.

Required layout/core missing, bad effective data/save flags/standard skills, duplicate importable skill names or malformed selected-class level → `invalid_character_data`/6 with typed constant issue code/address. No partially successful usable model is returned. Missing name/required class identity or named class with absent level → successful preview/0 with `incomplete_identity`; no title/player/default-level fallback. Healthy core plus populated identity → `ready`, meaning future registration review only. Optional race/size/subclass/base metadata/passives/resource defects do not become fabricated core values or identity failures.

Text bounds: name/race/class128, subclass160, size64, skill96, passive80, each Arts rank/die64 characters; title remains metadata-bounded and display-capped. Preserve meaningful Unicode/punctuation/whitespace in the model; reject leading formula/error strings (including apostrophe/whitespace escapes), URI/contact patterns and non-whitespace control/format characters. Optional invalid text becomes unavailable/issue; required/identity unsafe text fails6. This conservative policy may reject unusual format-marked identifiers; do not silently truncate or infer replacements. Collections: 2 tracks, 6 abilities, 27 skills, 4 passive pairs, 9 regular pools/1 Pact, 128 issues maximum.

Issue severities: error / warning / identity / limitation. Codes cover invalid_structure, required_unavailable, invalid_number/text/boolean/proficiency_tier, duplicate_skill_name, incomplete_identity, optional_unavailable, class_level_discrepancy, reported_inconsistency, incomplete_custom_skill, legacy_capacity_unknown, invalid_capacity, marked_outside_capacity, invalid_pact_level. Issue fields are fixed addresses/ranges, never raw values/names/exception bodies. Expected errors display at most eight fields with an explicit truncation/count notice; the full typed issues remain in the exception. Programming errors propagate, not masquerade as data/template failures.

Preview output is local-only, sanitized and bounded to **65,536 characters**; field clipping is explicitly labeled `[display truncated]`, issue display capped at20 with an explicit remaining-count notice. Normalized issues stay in memory. All core numeric totals are kept before verbose issues; bounded finite numbers/collections keep them within budget. ANSI/control/bidi, links/contact text and the source ID in display text are suppressed/redacted. No default ID/URL, player name, raw formulas/grids, credentials/key path or unrelated field display. No export/log/database. UTC successful timestamp, `Access: Read-only` and `Persistence: Not implemented / no data saved` are explicit.

Existing inspect exits2/3/4/5 and no-argument bot startup are unchanged. Preview success ready/incomplete→0; input/config/dependency2; auth/access3; existing API/network/response4; unsupported/ambiguous template5; recognized-invalid required character data6. Help/invalid-reference checks precede auth and failed detection cannot add extraction reads. CA11/CAR06 is accepted through the separate user-run campaigns documented above; no live access occurred during closeout. Upstream IFERROR zeros/nontransactional changes and named-range/formula correctness cannot be certified by these bounded structural/typed checks. Populated upgraded-D&D/DBZ&D remain synthetic-only. No Phase 1C-B/C.
