"""Local lifecycle identities, safe errors and source-free owner projections."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
import re
from .models import CharacterPreview


class RegistryError(Exception):
    def __init__(self, category, exit_code=7):
        self.category=category;self.exit_code=exit_code
        super().__init__(category.replace('_',' ')+'.')


class StorageError(RegistryError):
    def __init__(self, category='storage_failure'):
        super().__init__(category,8)


def snowflake(value):
    if type(value) is not str or not re.fullmatch(r'[1-9][0-9]{0,19}',value,re.ASCII) or int(value)>2**64-1:
        raise RegistryError('invalid_identity',2)
    return value


def alias(value):
    if type(value) is not str or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,31}',value,re.ASCII):
        raise RegistryError('invalid_alias',2)
    return value.lower()


@dataclass(frozen=True)
class Context:
    kind: str
    key: str

    def __post_init__(self):
        if self.kind=='dm' and self.key=='':return
        if self.kind=='guild':snowflake(self.key);return
        raise RegistryError('invalid_context',2)

    @classmethod
    def dm(cls):return cls('dm','')

    @classmethod
    def guild(cls,key):return cls('guild',snowflake(key))


def context(value):
    if type(value) is not Context:raise RegistryError('invalid_context',2)
    value.__post_init__();return value


def utc(value):
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise StorageError('invalid_timestamp')
    return value.astimezone(timezone.utc).isoformat()


def timestamp(value):
    try:
        if type(value) is not str:raise ValueError()
        result=datetime.fromisoformat(value)
        if utc(result)!=value:raise ValueError()
        return result
    except (ValueError,OverflowError):raise StorageError('invalid_timestamp') from None


@dataclass(frozen=True)
class Status:
    alias: str
    availability: str
    last_success: str
    attempt: str
    started: str | None
    completed: str | None
    category: str | None
    last_completed: str | None
    last_category: str | None
    last_completed_at: str | None
    system: str | None
    template: str | None


@dataclass(frozen=True)
class Roster:
    entries: tuple[Status,...]
    total: int


@dataclass(frozen=True,repr=False)
class StoredCharacter:
    status: Status
    # Source-free copy: never contains private canonical ID. Not a raw row.
    character: CharacterPreview = field(repr=False)
