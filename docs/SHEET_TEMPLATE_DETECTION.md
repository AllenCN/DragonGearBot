# Structural Sheets template detection

## Current normative predicates — Phase 1B-R reconciliation

The Phase 1B-R contract supplies reconciled read-only connector observations of five reference roles. That earlier connector evidence is distinct from the subsequently completed **B12 user-run service-account acceptance, 8/8 passing**, documented in [PHASE_1B_ACCEPTANCE.md](PHASE_1B_ACCEPTANCE.md). This agent did not perform live inspection or repeat those diagnostics during closeout. The current predicates below supersede the original provisional profile archived later in this file. Version stays 0.1.0; no formulas are evaluated, no characters imported, no spreadsheet mutation capability added.

### Exact read plan and availability

One metadata request retains the existing field mask `properties(title),sheets(properties(sheetId,title,hidden,gridProperties(rowCount,columnCount)))` and `includeGridData=false`. Common required tabs remain Portrait, Creation, Sheet, Features, Combat, Inventory. Missing common tabs short-circuit before value reads: unsupported unless both conflicting casting pairs are already evident from metadata, which yields ambiguous. Casting pairs remain Spell Book + SpellListReference (D&D family) and Force and Tech Powers + ForceAndTechPowerReference (SW). Extra tabs, hidden flags, tab order, workbook title, gid and sheet IDs are not identity predicates.

| Fixed range, in request order | Cells/mode |
|---|---:|
| `'Combat'!B31:E32` | 8 |
| `'Combat'!K5:O9` | 25 |
| `'Combat'!K22:P31` | 60 |
| `'Combat'!K36:P37` | 12 |
| `'Creation'!H5:J9` | 15 |
| `'Creation'!A3:A9` | 7 |
| `'OtherReference'!F1:H33` | 99 |
| **Total** | **226** |

Use existing tabs only. Skip a whole range if a supplied positive row/column dimension proves it out of bounds; do not clip it, manufacture blanks or request another range. Missing dimensions do not block bounded probes. After planning, one UNFORMATTED_VALUE batch and one FORMULA batch, same ordered disjoint ranges, at most **452 requested cells total**. With OtherReference absent, 127/mode. If no ranges are feasible, return unsupported after metadata only. Required evidence in skipped ranges is unavailable and cannot pass either blank or positive checks; unaffected profiles can still match. Existing client limits remain 16 ranges/512 cells per batch and unchanged response/retry/timeout policy. No named-range discovery, Drive call, third values batch or full grid.

### Shared marker semantics

- Case-fold, trim and collapse whitespace for literal label comparison; punctuation is significant. Require each label at its exact address in **both** valid representations. A formula evaluating to the expected structural label does not qualify. K36's upgraded dynamic heading is the explicit exception.
- A formula anchor is observed in both valid range reads, has a FORMULA-mode string starting `=`, and differs from its unformatted value. Formula-looking literal strings unchanged in both modes fail. Extract double-quoted string literals with escaped double quotes separately; unmatched double quotes fail reference checks. No parsing/evaluating formula math.
- Named references require complete case-insensitive identifiers outside quoted strings; functions, qualified names and A1-like addresses do not count as named ranges. Prefix/suffix/dotted/Unicode identifier spoofs and quoted-only tokens fail. Function checks require the complete unqualified function name and opening parenthesis. Warlock search text and INDIRECT selector strings are checked **inside** extracted string literals, independently of named-token checks.
- A1 references are case-insensitive, permit `$` absolute markers, quoted tab names and whitespace around `!`/`:`, and require token/cell/range boundaries. Local references must have no tab qualifier, including an explicit same-tab qualifier. Cross-tab checks require the specified tab. An exact A1 range must have the specified endpoints; a local single-cell requirement may be a single reference or a range endpoint (e.g. H6:I6 references both). An unrelated range's interior is not inferred. Quoted A1-looking strings are not references. Named-range definitions and formula mathematical equivalence are not certified.
- Blank requires both requested ranges to capture the address and both representations to contain an omitted trailing cell, explicit null or empty string. False and zero are nonblank. Entire missing ranges are malformed at the client; intentionally unrequested/skipped ranges are unavailable, not blank.
- Checkbox evidence is a Boolean in each representation, either state, not a capacity/usage calculation. Static table evidence requires integer unformatted values, excluding bool, float and numeric string. FORMULA mode may contain a qualifying integer or a genuine formula with that integer result; no specific static-level formula is required. Other structural labels remain literal-only.

### Shared D&D slot structure

Require the D&D casting pair and common tabs. Literal Combat K22 = **Spell Slots**; K23:K31 contain level labels 1–9. Preserve the existing level helper: numeric n, `n`, `level n`, `n level`, ordinal (`1st` … `9th`) or ordinal plus ` level`, in both modes. Require Boolean cells for L23:O23, L24:N27, L28:M29, L30:L31 and K37:O37. These are the observed physical checkboxes, **not** usable/spent slot counts.

### `dnd5e_v0_1` — legacy conjunction

Require all shared D&D structure plus literal **Other** at Combat K36; both-mode blanks at P23:P31 and P37; both-mode blanks throughout Creation H5:J9; no partial v0.2 evidence or family conflict. Missing/unavailable reserved ranges cannot establish legacy. Any zero, false, note, static replacement or formula in those reserved cells blocks fallback. This recognizes the observed legacy layout, not arbitrary D&D custom revisions.

### `dnd5e_v0_2` — upgraded conjunction

Require all shared D&D structure and every row below:

| Address | Required evidence |
|---|---|
| Combat P23:P31 | Nine genuine formulas, each with named token MulticlassSpellLvl |
| Combat K36 | Genuine formula with named IsWarlock and WarlockSlotLvl; normalized evaluated heading starts `pact magic spell slots - ` with a nonempty suffix |
| Combat P37 | Genuine formula with named WarlockSlots |
| Creation H5 / I5 / J5 | Literal Spells A / Spells B / Combined Lvl |
| Creation H6 | Genuine formula with named ClassA and ClassALvl |
| Creation I6 | Genuine formula with named ClassB and ClassBLvl |
| Creation J6 | Genuine formula with local H6 and I6 |
| Creation H7 / I7 / J7 | Literal Pact Magic Lvl / Slot Lvl / Slots |
| Creation H8 | Genuine formula using unqualified INDIRECT and local I9 |
| Creation I8 | Genuine formula with named IsWarlock and local I9 |
| Creation J8 | Genuine formula with named IsWarlock and local H8 |
| Creation H9 | Genuine formula with named ClassA/ClassB and quoted whole-word Warlock search text |
| Creation I9 | Genuine formula with named IsWarlock/ClassA and separate exact quoted selectors ClassALvl/ClassBLvl |

No direct Creation references from Combat, exact formula strings, selected classes, nonzero counts or rules calculations are required. Zero/false formula results are permitted.

### `sw5e_v0_1_1` — Gestalt conjunction

Require common tabs and SW pair; literal Forcecasting at Combat K5 and Techcasting at K27. K9/L9/N9/O9 must be **Temp Force Pt / Force Pts / Max Force Pts / Max FP Adjust**. K31/L31/N31/O31 must be **Temp Tech Pt / Tech Pts / Max Tech Pts / Max Tech Adj.**. N6 and N28 must be genuine formulas with named MaxForcePoints and MaxTechPoints respectively. Creation A3/A5/A9 must be literal **Gestalt Classes: / Gestalt Hit Die: / Gestalt Subclasses:**. Current/temporary pools, derived numeric results and separators M6/M28 are not identity evidence. Generic SW lookup formulas elsewhere do not indicate a D&D upgrade. No non-Gestalt/future SW support inferred.

### `dbznd5e_v0_1` — Stranger Worlds conjunction

Require common tabs, D&D pair and OtherReference, plus every item below:

| Address | Required evidence |
|---|---|
| Combat K22 / K27 | Literal Spell Points / Arts |
| Combat B31 / B32 | Literal **Battle Points:** / **Power Level:** (colons required) |
| Combat K26/L26/N26/O26 | Literal Temp SP / Current SP / Max SP / Max SP Adjust |
| Combat K31:O31 | Literal Energy / Focus / Soul / Lookup / Art Die |
| Combat D32 | Genuine formula with local G6, qualified Sheet!C5 and local E31 |
| Combat L22 | Genuine formula with exact qualified OtherReference!F2:G11 range |
| Combat N23 | Genuine formula with named SpellcasterLevel and exact qualified OtherReference!F14:H33 range |
| Combat O28 | Genuine formula with local N28 |
| OtherReference F1:G1 | Literal Level / Power Cost |
| OtherReference F2:F11 | Integer results 0–9 in ascending order |
| OtherReference G2:G11 | Nonnegative integer cost results |
| OtherReference F13:H13 | Literal Level / Spell Points / Max Spell Lvl |
| OtherReference F14:F33 | Integer results 1–20 in ascending order |
| OtherReference G14:G33 | Nonnegative integer spell-point maximum results |
| OtherReference H14:H33 | Integer maximum spell-level results 1–9 |

Costs/maximums are not hardcoded to exact progression values. Combat D31 is current BP, E31 maximum BP; neither numeric value is a detector predicate. The E31 reference is structural linkage, not a PL recalculation. The shared generic power-cost table alone does not identify DBZ, and OtherReference does not turn D&D/SW into DBZ.

### Fail-closed precedence

1. Missing common tabs → no value reads; unsupported unless both casting pairs positively establish a metadata-only conflict, then ambiguous. Malformed API data remains an error, not an unsupported classification.
2. Both casting pairs → ambiguous.
3. Positive signals: any exact DBZ anchor at K22/K27/B31/B32; the regular-slot heading plus nine levels; exact SW Forcecasting/Techcasting headings. DBZ mixed with regular slots/SW heading/SW pair → ambiguous. Regular slots mixed with SW heading/pair → ambiguous. SW heading mixed with D&D pair → ambiguous; D&D pair alone is normal for DBZ.
4. Positive v0.2 signals: named MulticlassSpellLvl in P23:P31; upgraded Pact prefix or IsWarlock/WarlockSlotLvl formula at K36; WarlockSlots formula at P37; any exact new metadata label at its address. Mixed with DBZ/SW signals/pair → ambiguous. Arbitrary formulas are **not** upgrade signals.
5. In regular-slot D&D, nonblank reserved capacities/metadata or non-Other K36 prevents legacy; incomplete upgraded predicates then yield unsupported unless a family conflict applies.
6. Evaluate all explicit candidates: exactly one recognized, multiple ambiguous, none unsupported. Constant concise evidence only; no data/formula dumps. Complete deletion/reversion of every distinguishing marker may be observationally indistinguishable from legacy.

### Verification and live handoff

The five independent invented analogs match the role matrix: populated legacy D&D, blank upgraded D&D, populated/blank SW Gestalt, blank Stranger Worlds. Fixtures contain fabricated values and original simplified formulas, never source-workbook records/IDs/credentials. Expanded tests corrupt every mandatory literal, checkbox, formula and table entry; cover partial upgrades, token/quoted/A1 spoofs, significant punctuation, integer types, titles, zero/populated pools, qualified/absolute references and exact probe availability/budgets. Transport/security/CLI tests remain in place. See [PHASE_1B_R_IMPLEMENTATION.md](PHASE_1B_R_IMPLEMENTATION.md) for counts and preservation.

B12 **user-run service-account acceptance is complete, 8/8**; connector reconnaissance and fixtures are separate evidence. Observed exits were five recognized profiles 0, unrelated shared workbook 5, user-controlled inaccessible workbook 3 and invalid reference 2. Blank SW5e exit 0 was separately user-confirmed; the user confirmed no sheets were modified. No repeat live campaign is authorized during closeout. Reproduction instructions remain in README for future separately authorized use; IDs stay only in the local input contract. API/config/quota/network/response mappings remain unchanged and are not all claimed induced live. No key contents, account emails, IDs, raw formulas or personal data belong in evidence. Future structural mismatches require review rather than automatic weakening or sheet edits. The offline transport/CLI tests, not screenshots alone, support scope/no-Discord/SQLite claims. No Phase 1C or release operation.

## Historical provisional Phase 1B specification — superseded

**Everything below is retained chronological evidence of the original synthetic assumptions. Its six-range budget, direct-Creation formula checks, generic labels and outstanding-marker statements are superseded by the normative Phase 1B-R specification above. They are not current detector requirements.**

Phase 1B, Python package version unchanged at 0.1.0. Implementation: `src/dragongear/sheets/templates.py`. **Synthetic verification only; user-run live acceptance pending.** Recognition means matching this structural profile, not a valid/imported character. Workbook names, character names/classes, pool amounts and nonzero stats are never predicates.

## Evidence provenance and outstanding anchors

The supplied Phase 1B contract contains Phase 0 audit guidance, tab names, several exact combat labels and probe regions. It does **not** supply complete cell-level label spellings or source formulas for every version. No additional Phase 0 audit/score, personal sheet contents or live references were read. The predicates below are explicit conservative profiles, not a claim that omitted audit detail was independently confirmed.

The exact regular-slot heading/level-column layout, SW pool label spelling/Creation references, v0.2 caster/pact metadata text and DBZ reference-marker spellings still require user review against the supplied live examples. Synthetic fixtures model these strict profiles only. If the live references differ, the safe result is unsupported/ambiguous; stop and record only sanitized structural differences for review. Do not weaken predicates or assert live support from synthetic results. The contract's uncertain-evidence handoff is retained here as an explicit live acceptance limitation.

## Read contract and bounds

Exactly one metadata call:

```text
spreadsheets.get(
  spreadsheetId=<validated opaque ID>,
  includeGridData=false,
  fields=properties(title),sheets(properties(sheetId,title,hidden,gridProperties(rowCount,columnCount)))
)
```

Required common tabs: **Portrait, Creation, Sheet, Features, Combat, Inventory**. Case/spaces of tab titles must match. Missing common tabs immediately return unsupported without cell reads. Hidden flags and dimensions are retained but are not signature matches; harmless extra/hidden tabs and chart tabs without dimensions are allowed. OtherReference visibility alone proves nothing.

The planner selects the following disjoint explicit ranges, only on existing tabs. It sends one values.batchGet with UNFORMATTED_VALUE and one with FORMULA. This intentional second representation distinguishes literal labels/results from formula text, not duplicate same-mode reads.

| Range | Cells/mode | Role |
|---|---:|---|
| `'Combat'!B31:E32` | 8 | DBZ labels and D32 formula |
| `'Combat'!K22:P31` | 60 | Slots/capacities, DBZ points/arts, SW Tech pool |
| `'Combat'!K36:P37` | 12 | Pact heading/capacity |
| `'Combat'!K6:O6` | 5 | SW Force pool |
| `'Creation'!H5:J9` | 15 | Caster/pact metadata |
| `'OtherReference'!F1:H15` | 45 | DBZ costs/progression, only if tab exists |

At most **145 cells per mode / 290 total**, six ranges per batch and three logical requests total. Typical D&D/SW workbooks lacking OtherReference use 100 cells/mode. Retries add attempts, not new probes. No full column, entire grid, compendium or Drive discovery read exists. Values request fields: `valueRanges(range,majorDimension,values)`; `majorDimension=ROWS`. Only the validated ID is passed to the API.

The reusable range client caps each batch at 16 disjoint ranges / 512 requested cells, validates quoted or simple unquoted explicit A1 rectangles, and rejects duplicates/overlaps locally. Probe inputs are fixed by the planner, never extracted as URLs/formulas from cell contents. Raw response body cap: 2 MiB/request; metadata cap 256 tabs, 1024 title characters, 256 tab-title characters, positive supplied grid dimensions no greater than 10 million. Cells are limited to scalar string/int/finite float/bool/null, 4096 characters per string, and requested rectangle size. Invalid envelopes/range identifiers/oversized data are malformed-response errors, not unsupported templates. A documented absent `values` key means an empty range. Ragged missing cells return a distinct Missing sentinel on indexing; explicit null, empty string, false and zero are preserved.

## Shared marker helpers

- Label comparison case-folds text, trims it and collapses whitespace. Numeric cells are not cast into labels except the level helper below.
- A formula anchor must be a string starting `=` in FORMULA mode and differ from the corresponding UNFORMATTED_VALUE value. This rejects literal formula-looking strings unchanged in both modes.
- A Creation-linked formula additionally contains a `Creation!A1` or `'Creation'!$A$1`-style cell reference (case-insensitive), after double-quoted formula string literals are removed. Mere `="Creation!H5"` is not reference evidence. Full formula equality/localized function names are not required. This is conservative reference evidence, not a formula evaluator/proof of its complete semantic correctness.
- Level label for n accepts numeric n or normalized strings `n`, `level n`, `n level`, ordinal `1st`/`2nd`/`3rd`/`4th`…`9th`, or ordinal followed by ` level`.
- Positive regular-slot layout: Combat **K22 = Spell Slots**, and K23:K31 contain level labels 1 through 9 respectively. This explicit positive legacy evidence is necessary; absence of v0.2 evidence alone is insufficient.
- DBZ label booleans: K22 = Spell Points; K27 = Arts; B31 = Battle Points; B32 = Power Level.
- A partial-v0.2 signal is any formula-looking P23:P31 string, Pact Magic at K36, an evaluated formula at K36/P37, or normalized `pact` text anywhere in Creation H5:J9.

## Exact per-version conjunctions

All conjunctions require the common tabs above.

| Template | Additional required predicates |
|---|---|
| `dnd5e_v0_1` / D&D 5e | Tabs **Spell Book** and **SpellListReference**; positive regular-slot layout; no partial-v0.2 signal; none of the four DBZ label booleans. |
| `dnd5e_v0_2` / D&D 5e | Same two D&D tabs and positive regular-slot layout; **all nine P23:P31 cells** are Creation-linked formula anchors; K36's unformatted label is **Pact Magic** and its formula is Creation-linked; P37 is a Creation-linked formula; normalized Creation H5:J9 text contains **caster** and **pact**. |
| `sw5e_v0_1_1` / SW5e | Tabs **Force and Tech Powers** and **ForceAndTechPowerReference**; normalized K6:O6 contains **force points** and at least one Creation-linked formula; normalized K28:O28 contains **tech points** and at least one Creation-linked formula. |
| `dbznd5e_v0_1` / Stranger Worlds DBZ&D | D&D tabs **Spell Book**, **SpellListReference**, plus **OtherReference**; all four exact DBZ labels; evaluated formula anchor D32; normalized OtherReference F1:H15 text contains **spell point cost** and **spell point progression**. |

The headings/reference substrings listed here are part of the chosen conservative implementation profile. Except for the explicitly supplied combat labels/tab names, their exact placement/spelling/formula linkage is outstanding live evidence, not a fabricated completed Phase 0 verification.

## Fail-closed precedence

1. Missing common tabs: unsupported, no cell probes.
2. Both D&D and SW casting/reference tab pairs: ambiguous, even if one candidate is incomplete.
3. Any DBZ label plus SW tabs, a positive regular-slot layout, or partial-v0.2 signal: ambiguous.
4. Otherwise evaluate all four conjunctions. Multiple matches are ambiguous; exactly one is recognized; zero is unsupported with constant incomplete-evidence text.
5. A partial upgrade cannot fall back to v0.1. Missing capacities/markers do not automatically prove an older version. Deleting every distinguishing marker can become observationally indistinguishable from another structure; no bounded detector can identify an invisible edit history.

All evidence strings emitted to the terminal are constant marker summaries. No cell values, raw formulas, class/character names or live IDs appear in diagnostic evidence/logs. Only the sanitized workbook title is intentionally displayed to the invoking user.

## Synthetic fixture rationale and limitations

`tests/sheets_fixtures.py` creates blank/populated-like variants using invented zero/small pools and simple invented `Creation!H5` references. It contains no workbook IDs, copied character records, real keys or source-workbook formulas. All four profiles recognize independently of workbook title and pool values. Tests remove anchors, mix tab families, partially add v0.2 markers, use misleading names, add harmless tabs, supply malformed responses and distinguish missing/literal/formula values. Formula text is data; nothing evaluates a sheet formula locally.

English labels and exact tab names are required. Renamed/localized structural tabs/labels or revisions outside the bounded probes can be unsupported or observationally indistinguishable. Formula linkage is checked structurally, not mathematically certified. This is not future-version compatibility, character importing or character validation. No live Sheets access was performed; B12 remains pending.

## User-run acceptance

After the external key/Viewer setup documented in README, run `python -m dragongear sheets inspect '<reference>'` with the Phase 1B environment for all **five references supplied in the local contract** (IDs intentionally not repeated here). Expected outcomes: populated legacy D&D → dnd5e_v0_1; populated and blank SW5e → sw5e_v0_1_1; current blank D&D → dnd5e_v0_2; blank Stranger Worlds → dbznd5e_v0_1. Verify title/system/status, exit 0, read-only access and no sheet changes. The supplied expectations may have changed upstream; do not edit the sheet to satisfy a signature.

Also test an unrelated shared workbook (5), a user-controlled unshared/inaccessible workbook (3), and invalid input (2). An API-disabled setup is category api_configuration/4; quota/service/network/malformed response failures use 4; invalid credentials configuration uses 2, authentication uses 3. Do not revoke sharing on an existing workbook merely to create a negative test. If a real marker differs, record only cell address plus presence/category/expected-vs-observed label classification, without private formulas/values/IDs/emails, and request predicate review. Keep live results separate from synthetic test evidence. No formal Phase 1B closeout until B12 is reviewed; no Phase 1C work is included.
