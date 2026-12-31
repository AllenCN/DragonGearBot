"""Immutable normalized data. No I/O, authentication, Discord or database imports."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from dragongear.sheets.reference import SpreadsheetReference

Number = int | float


class System(str, Enum):
    DND = 'D&D 5e'
    SW = 'SW5e'
    DBZ = 'Stranger Worlds DBZ&D'


class Template(str, Enum):
    LEGACY = 'dnd5e_v0_1'
    UPGRADED = 'dnd5e_v0_2'
    SW = 'sw5e_v0_1_1'
    DBZ = 'dbznd5e_v0_1'


class Progression(str, Enum):
    SINGLE = 'single_class'
    MULTI = 'multiclass'
    GESTALT = 'gestalt'
    INCOMPLETE = 'incomplete'


class Readiness(str, Enum):
    READY = 'ready'
    INCOMPLETE = 'incomplete_identity'


class Severity(str, Enum):
    ERROR = 'error'
    WARNING = 'warning'
    IDENTITY = 'identity'
    LIMITATION = 'limitation'


class IssueCode(str, Enum):
    STRUCTURE = 'invalid_structure'
    REQUIRED = 'required_unavailable'
    NUMBER = 'invalid_number'
    TEXT = 'invalid_text'
    BOOLEAN = 'invalid_boolean'
    TIER = 'invalid_proficiency_tier'
    DUPLICATE = 'duplicate_skill_name'
    IDENTITY = 'incomplete_identity'
    OPTIONAL = 'optional_unavailable'
    CLASS_SUM = 'class_level_discrepancy'
    INCONSISTENT = 'reported_inconsistency'
    CUSTOM = 'incomplete_custom_skill'
    LEGACY_CAPACITY = 'legacy_capacity_unknown'
    CAPACITY = 'invalid_capacity'
    OUTSIDE = 'marked_outside_capacity'
    PACT_LEVEL = 'invalid_pact_level'


@dataclass(frozen=True)
class Issue:
    code: IssueCode
    field: str
    severity: Severity


class CharacterDataError(Exception):
    category = 'invalid_character_data'
    exit_code = 6

    def __init__(self, issues):
        self.issues = tuple(issues)
        # Field addresses/codes only, never raw data or a library exception.
        fields = '; '.join(f'{i.field} ({i.code.value})' for i in self.issues[:8])
        if len(self.issues)>8:
            fields += f'; [issue display truncated: {len(self.issues)-8} more fields]'
        super().__init__('Required character data is invalid or unavailable. ' + fields)


@dataclass(frozen=True, repr=False)
class ClassTrack:
    name: str
    subclass: str | None
    level: int | None
    shared_level: bool = False
    primary: bool = True


@dataclass(frozen=True)
class Ability:
    code: str
    base_score: int | None
    base_modifier: int | None
    effective_score: int
    effective_modifier: int
    save_bonus: int
    save_proficient: bool


class Tier(str, Enum):
    NONE = 'none'
    HALF = 'half'
    PROFICIENT = 'proficient'
    EXPERT = 'expertise'


@dataclass(frozen=True, repr=False)
class Skill:
    name: str
    ability: str
    tier: Tier
    total: int
    row: int
    custom: bool


@dataclass(frozen=True, repr=False)
class Passive:
    name: str
    value: Number


@dataclass(frozen=True)
class Health:
    temporary: Number
    current: Number
    maximum: Number
    maximum_adjustment: Number | None


@dataclass(frozen=True)
class Combat:
    initiative: int
    armor_class: int
    walking_speed: Number
    inspiration: bool
    reported_proficiency: int | None
    health: Health


class Availability(str, Enum):
    REPORTED = 'reported'
    UNKNOWN = 'unknown'
    UNAVAILABLE = 'unavailable'


class PactLevel(str, Enum):
    NOT_APPLICABLE = 'N/A'


@dataclass(frozen=True)
class PointPool:
    temporary: Number | None
    current: Number | None
    maximum: Number | None
    maximum_adjustment: Number | None
    availability: Availability


@dataclass(frozen=True)
class SlotPool:
    spell_level: int | PactLevel | None
    checkbox_states: tuple[bool, ...] | None
    marked_expended: int | None
    capacity: int | None
    expended: int | None
    remaining: int | None
    availability: Availability


@dataclass(frozen=True)
class DndResources:
    regular: tuple[SlotPool, ...]
    pact_supported: bool
    pact: SlotPool | None


@dataclass(frozen=True)
class SwResources:
    force: PointPool
    tech: PointPool


@dataclass(frozen=True, repr=False)
class Arts:
    energy: str | None
    focus: str | None
    soul: str | None
    lookup_rank: str | None
    die_text: str | None


@dataclass(frozen=True)
class DbzResources:
    spell_points: PointPool
    battle_points: PointPool
    power_level: Number | None
    arts: Arts


@dataclass(frozen=True, repr=False)
class CharacterPreview:
    source: SpreadsheetReference = field(repr=False)
    workbook_title: str = field(repr=False)
    system: System
    template: Template
    readiness: Readiness
    progression: Progression
    name: str | None
    race: str | None
    size: str | None
    classes: tuple[ClassTrack, ...]
    level: int
    experience: Number | None
    experience_to_next: Number | None
    proficiency: int
    abilities: tuple[Ability, ...]
    skills: tuple[Skill, ...]
    passives: tuple[Passive, ...]
    combat: Combat
    resources: DndResources | SwResources | DbzResources
    extracted_at: datetime
    issues: tuple[Issue, ...]
