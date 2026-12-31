# Character registry schema and trust boundary (Phase 1C-B1)

Version0.3.0; SQLite schema1 and JSON payload schema1 are independent markers. This is a trusted **local operator** facility, not Discord authentication or B2/C. Sheets stays read-only; stored data is last-known-good, not guaranteed synchronized. Historical transient `sheets preview` is unchanged and saves nothing.

## Trust, identities and storage path

`OperatorLifecycle` alone exposes register/revoke/refresh-by-alias. `OwnerLifecycle` exposes roster/status/show/select/clear/active/refresh-active; each operation validates explicit owner and exact context where needed. There is no public source-ID/record-ID lookup, retargeting, owner transfer or raw connection result. Missing and foreign aliases both return constant not_found. Operator CLI --owner is trusted host/OS-account input; future B2 must derive owner and guild/DM from the actual Discord event, never remote command parameters. B1 implements no Discord adapter/ACL/commands.

Owner/guild identities are canonical ASCII positive decimal TEXT strings1..18446744073709551615, no int/bool/float, whitespace/sign/leading zero/mentions/Unicode digits. Alias1..32 ASCII, initial alphanumeric then alphanumeric/underscore/hyphen, canonical lowercase; unique per owner and stable across refresh. Registration IDs are UUID4 from OS entropy, not dice RNG. Canonical source is the existing parser's exact case-sensitive ID, globally unique, stored once privately in registrations.source. URL/query/gid variants have the same identity. Duplicate alias/source is conflict even for identical repeat; no implicit overwrite. Revoke then re-register creates a new ID, re-reads ready data and leaves all contexts unselected.

Explicit --db, existing parent only, no default or dotenv fallback. `init` alone exclusively creates; other operations use mode=ro/rw existing-file SQLite URIs constructed from validated local paths, never caller URI text. Reject symlink/reparse components, hardlinked files, nonregular files, URI/UNC/alternate-stream-like paths, missing parent and known macro path (default or configured), including normalized/same-file aliases. No directory creation/macro DB opening. New file exclusive0600; on POSIX parent/file group-other exposure rejected. Windows requires **operator restricted directory/file ACL verification**; ACLs not independently audited or DB encrypted. Private local host boundary is not a general filesystem sandbox; hostile concurrent filesystem replacement cannot be completely excluded by portable SQLite/path checks. Identity is rechecked after connect; cleanup only for the exclusively created same-identity file.

Existing valid registry init acknowledges with no byte change and validates all payloads; foreign/empty/unsupported/corrupt DB is never migrated/repaired/reinitialized. Logical revoke is not forensic erasure from SQLite pages/journal/backups. Operator manages OS-private backups/disposable data themselves; no dump/export/backup/vacuum/telemetry API. Never point this at macro data or a production registry during acceptance.

## Exact DDL and opening checks

Application ID **1145520968** (`0x44474348`, DGCH); user_version1. Ordinary delete/rollback journal, foreign_keys=ON and trusted_schema=OFF on every connection, SQLite timeout5 seconds (tests may shorten it). Before SQLite opens an existing file, its100-byte header must identify DGCH/schema1 and rollback-journal read/write versions1/1; WAL/foreign/unsupported headers are rejected without SQLite auxiliary-file creation. Writes additionally prevalidate through a short-lived read-only connection and revalidate inside the write transaction. Required table SQL is compared exactly, unexpected user objects rejected; integrity_check and foreign_key_check run on open. Required identities/timestamps/category metadata are validated. Payload decoding is deliberately separate so operator revoke can remove a structurally valid registration with corrupt payload; init/cached usable reads fail closed on such payloads. No extensions, arbitrary SQL or migration. All data statements parameterized.

```sql
CREATE TABLE registrations (
 id TEXT PRIMARY KEY NOT NULL,
 owner TEXT NOT NULL CHECK(length(owner) BETWEEN 1 AND 20 AND owner NOT GLOB '*[^0-9]*' AND substr(owner,1,1) BETWEEN '1' AND '9' AND (length(owner)<20 OR owner<='18446744073709551615')),
 alias TEXT NOT NULL CHECK(length(alias) BETWEEN 1 AND 32 AND alias NOT GLOB '*[^a-z0-9_-]*' AND substr(alias,1,1) GLOB '[a-z0-9]'),
 source TEXT NOT NULL UNIQUE,
 template TEXT NOT NULL CHECK(template IN ('dnd5e_v0_1','dnd5e_v0_2','sw5e_v0_1_1','dbznd5e_v0_1')),
 created TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(length(CAST(payload AS BLOB))<=262144),
 codec INTEGER NOT NULL CHECK(codec=1),
 success TEXT NOT NULL,
 availability TEXT NOT NULL CHECK(availability IN ('usable','access_suspended')),
 generation INTEGER NOT NULL CHECK(generation BETWEEN 0 AND 9223372036854775807),
 attempt TEXT NOT NULL CHECK(attempt IN ('never','pending_or_interrupted','success','failure')),
 started TEXT, completed TEXT, category TEXT,
 last_completed TEXT CHECK(last_completed IN ('success','failure')),
 last_category TEXT, last_completed_at TEXT,
 UNIQUE(owner,alias), UNIQUE(owner,id),
 CHECK((attempt='never' AND generation=0 AND started IS NULL AND completed IS NULL AND category IS NULL AND last_completed IS NULL AND last_category IS NULL AND last_completed_at IS NULL)
 OR (attempt='pending_or_interrupted' AND generation>0 AND started IS NOT NULL AND completed IS NULL AND category IS NULL)
 OR (attempt='success' AND generation>0 AND started IS NOT NULL AND completed IS NOT NULL AND category IS NULL AND last_completed='success' AND last_completed_at=completed AND last_category IS NULL)
 OR (attempt='failure' AND generation>0 AND started IS NOT NULL AND completed IS NOT NULL AND category IS NOT NULL AND last_completed='failure' AND last_completed_at=completed AND last_category=category)),
 CHECK((last_completed IS NULL AND last_completed_at IS NULL AND last_category IS NULL) OR (last_completed IS NOT NULL AND last_completed_at IS NOT NULL))
);

CREATE TABLE selections (
 owner TEXT NOT NULL, kind TEXT NOT NULL, context TEXT NOT NULL, registration TEXT NOT NULL,
 PRIMARY KEY(owner,kind,context),
 CHECK((kind='dm' AND context='') OR (kind='guild' AND length(context) BETWEEN 1 AND 20 AND context NOT GLOB '*[^0-9]*' AND substr(context,1,1) BETWEEN '1' AND '9' AND (length(context)<20 OR context<='18446744073709551615'))),
 FOREIGN KEY(owner,registration) REFERENCES registrations(owner,id) ON DELETE CASCADE
);
```

The inline NOT NULL payload/codec/success columns enforce one current snapshot per registration; no separate snapshot/history/grant table. Selections composite FK enforces owner and cascades revocation across every guild/DM. DM uses empty non-null sentinel, not nullable/magic guild ID. Timestamps canonical UTC ISO8601 with +00:00. Generation is bounded signed SQLite integer0..2^63-1; IDs remain unsigned-capable TEXT.

## Exact JSON schema1

Top object has exactly `schema` (integer1) and `character` (the fields below). Source reference and arbitrary workbook title are omitted; decode reconstructs private source from the registration and uses constant title `Stored character`. Public owner bodies replace source with opaque `REDACTED` before returning and never expose storage rows/handles. Character names/stats are sensitive normalized data intentionally stored privately; no raw grid/formula/player/sharing/credential metadata.

Explicit static field/type registry (colon pairs; ?=None allowed, []=ordered tuple encoded as JSON array):

### ClassTrack

```text
name:text128 subclass:text160? level:int? shared_level:bool primary:bool
```

### Ability

```text
code:ability base_score:int? base_modifier:int? effective_score:int effective_modifier:int save_bonus:int save_proficient:bool
```

### Skill

```text
name:text96 ability:ability tier:Tier total:int row:int custom:bool
```

### Passive

```text
name:text80 value:num
```

### Health

```text
temporary:num current:num maximum:num maximum_adjustment:num?
```

### Combat

```text
initiative:int armor_class:int walking_speed:num inspiration:bool reported_proficiency:int? health:Health
```

### PointPool

```text
temporary:num? current:num? maximum:num? maximum_adjustment:num? availability:Availability
```

### SlotPool

```text
spell_level:slotlevel? checkbox_states:bool[]? marked_expended:int? capacity:int? expended:int? remaining:int? availability:Availability
```

### DndResources

```text
regular:SlotPool[] pact_supported:bool pact:SlotPool?
```

### SwResources

```text
force:PointPool tech:PointPool
```

### Arts

```text
energy:rank? focus:rank? soul:rank? lookup_rank:rank? die_text:text64?
```

### DbzResources

```text
spell_points:PointPool battle_points:PointPool power_level:num? arts:Arts
```

### Issue

```text
code:IssueCode field:address severity:Severity
```

### CharacterPreview

```text
system:System template:Template readiness:Readiness progression:Progression name:text128 race:text128? size:text64? classes:ClassTrack[] level:int experience:num? experience_to_next:num? proficiency:int abilities:Ability[] skills:Skill[] passives:Passive[] combat:Combat resources:resources extracted_at:time issues:Issue[]
```

`resources` is exactly {kind,value}, with kind DndResources/SwResources/DbzResources and that exact nested schema. Enums use their accepted model values: system/template/readiness/progression/tier/availability/PactLevel/IssueCode/Severity; unknowns rejected. `slotlevel` is integral or categorical N/A (optional None), not coercion. Numbers are finite JSON int/float, excluding bool/text; integral fields require actual int, matching accepted normalized extractor output. False/zero/None, tuples, class/skill order, checkbox states and independent resource values preserved. Issues store code, fixed cell/range address and severity only, no raw message.

Decoder rejects unknown/missing members, duplicates, nonfinite constants/numbers, wrong types/enums, malformed/noncanonical/non-UTC timestamps, unsupported schema, UTF8 errors/recursion/oversize (>256KiB), incomplete ready identity, invalid structural cardinalities/skill duplicates, inconsistent slot count/capacity arithmetic and registration template/read-time mismatch. Six abilities in accepted order;18 standard ordered rows25..42 and up to9 ordered custom rows43..51;2 tracks max,4 passives,9 regular pools/Pact1,128 issues. SW two shared-level tracks; other ready tracks positive level, progression consistent; no tabletop cap or class-sum recalculation.

Text uses accepted safe-text policy and bounds (name/race/class128, subclass160, size64, skills96, passive80, Arts64). Optional normalized absent fields are None, not blank strings. Four ranks require at least one Unicode letter, no invented vocabulary/order; die text remains bounded and inert. Stored text cannot duplicate the canonical source ID (strict substring policy, even if coincidental); metadata title discarded. Formula/error-looking strings, URI/contact patterns and non-whitespace controls/format characters fail closed. Legitimate discrepancies/optional warnings/unusual finite numeric values persist; availability meanings remain those in [extraction mapping](CHARACTER_EXTRACTION_MAPPING.md). No pickle/eval/dynamic import/dice call or data repair. Encode validates by decoding the complete deterministic sorted-key JSON before storage.

## Transactions, refresh ordering and failures

Register: validate owner/alias/ref and existing schema, conflict precheck in read transaction, finish transaction, exactly one accepted preview read, require ready/source-corresponding model, encode, short BEGIN IMMEDIATE conflict recheck/insert/commit. No network under lock, no partial record/auto selection. Revoke uses one owner-qualified delete and FK cascade; malformed payload can be revoked without decoding. Reads mode=ro; select validates usable decode and owner then upserts exact context, clear idempotently deletes only that context. No fallback/default selection. Suspended active selections remain but body/select blocked.

Refresh captures immutable registration at invocation (active context changes cannot redirect it). Short write transaction increments generation, stores started and pending_or_interrupted; retains payload/success/availability/last completed result. Network outside transaction. Final short write transaction checks owner/ID/source/template/current generation; revoked/replaced/superseded =>9, no late result/state write or retries/resurrection. Ready same-template commits whole payload/time and usable state atomically; selections unchanged. Newer interrupted attempt supersedes older completion. Genuine programming error leaves pending/interrupted, propagates; explicit retry advances generation. No background lease/TTL/retry.

Failure retains exact old payload and last-success; only typed inaccessible_or_not_found suspends. Authentication failure, missing/invalid credentials/dependency/ref, API config/quota/network/malformed response, unsupported/ambiguous, invalid required data, incomplete identity and recognized template drift record current failure/stale, preserving prior suspension. Only committed ready same-profile refresh or revoke/re-register restores use. Last completed outcome/time retained separately from pending latest attempt. If storage/codec/commit/busy fails, no candidate returned or claim of recorded result; CLI explicitly says outcome not recorded. Observed access failure cannot guarantee durable suspension when persistence fails; operator investigation/retry required. No raw exception text. Python3.10 busy classification uses SQLite primary codes5/6 where available and exact engine lock-message constants otherwise; no Sheet classification by text.

## CLI and projections

`python -m dragongear characters --db <private-path> <operation>`; `--db` precedes subcommand, init only creates. Commands init/register/revoke/list/status/show/select/active/clear/refresh. Every non-init needs --owner; alias on register/revoke/status/show/select/refresh. Register alone accepts sheet reference. Context commands select/active/clear require exactly one --guild or --dm; other commands reject them. Help/invalid args before DB/auth. Credentials/client lazy only after register/refresh prechecks. All local cached commands work without Google dependencies. No bot logger/worker/macro/Discord/RNG startup.

List first50 aliases deterministically, total/truncation notice, no hard registry cap. Status/active safe alias/availability/last-read/latest-attempt/last-completed metadata; usable adds system/template only after decode, suspended reveals no snapshot-derived values. No active is explicit success-none. Show usable owner body only, labeled stored last-known-good/manual refresh/read-only, timestamp and status; no false live/transient/no-data-saved claim. Existing pure formatter reused with removed transient labels, safe redaction/bounds; total65536 characters with explicit clipping. Unencodable Unicode on legacy redirected terminals is displayed using codepoint escapes (normalized model unchanged); the final output budget is enforced after escaping. No file export or public share. Future B2 must use these source-free projections and trusted identities, not expose internal raw model/row or invoke trusted CLI for remote requests.

Lifecycle CLI codes:0 success/none/idempotent;2 sanitized args/ref/identity/alias/context/config/dependency; existing3 auth/access,4 API/network/response,5 unsupported,6 required character data;7 constant not_found/registration_conflict/registration_not_ready/template_changed/access_suspended/no_active;8 invalid_database_path/registry_missing/invalid_registry/invalid_snapshot/invalid_timestamp/storage_busy/storage_failure/generation_exhausted;9 superseded (explicit retry). Existing Sheets diagnostics unchanged. No raw argparse/exception/owner/path/payload echo. Storage/codec errors never masquerade as empty registry or usable data.

[Implementation evidence and B11 pending handoff](PHASE_1C_B1_IMPLEMENTATION.md). No schema migration, Discord integration, source writeback, resource transaction, automatic refresh, Phase1C-B2/C or live bot database is implemented.
