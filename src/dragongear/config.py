from dataclasses import dataclass, field
from pathlib import Path
import os


@dataclass(frozen=True)
class Limits:
    length: int = 256
    dice: int = 1000
    sides: int = 1000
    iterations: int = 25
    work: int = 2500
    output: int = 1800
    concurrency: int = 2

    def __post_init__(self):
        ceilings = dict(length=256, dice=1000, sides=1000, iterations=25,
                        work=2500, output=1800, concurrency=8)
        for name, ceiling in ceilings.items():
            value = getattr(self, name)
            minimum = 512 if name == 'output' else 1
            if type(value) is not int or not minimum <= value <= ceiling:
                raise ValueError(f'Invalid safety limit: {name} ({minimum}–{ceiling}).')


@dataclass(frozen=True)
class Config:
    token: str = field(repr=False)
    prefix: str
    db_path: Path = Path('data/dragongear.sqlite3')
    owner_id: int | None = None
    limits: Limits = Limits()

    def __post_init__(self):
        if not self.token.strip():
            raise ValueError('DRAGONGEAR_TOKEN is required.')
        if not self.prefix.strip() or self.prefix.strip().lower() == 'dg.' or len(self.prefix) > 32:
            raise ValueError('DRAGONGEAR_PREFIX must be nonempty, at most 32 characters, and cannot be dg..')
        if self.owner_id is not None and self.owner_id <= 0:
            raise ValueError('Invalid DRAGONGEAR_OWNER_ID.')

    @classmethod
    def from_env(cls, env=None):
        env = os.environ if env is None else env
        try:
            limits = Limits(**{name: int(env.get('DRAGONGEAR_' + key, default))
                for name, key, default in [
                    ('length', 'MAX_LENGTH', 256), ('dice', 'MAX_DICE', 1000),
                    ('sides', 'MAX_SIDES', 1000), ('iterations', 'MAX_ITERATIONS', 25),
                    ('work', 'MAX_WORK', 2500), ('output', 'OUTPUT_SIZE', 1800),
                    ('concurrency', 'CONCURRENCY', 2)]})
            owner = env.get('DRAGONGEAR_OWNER_ID')
            path = env.get('DRAGONGEAR_DB_PATH', 'data/dragongear.sqlite3')
            if not path.strip():
                raise ValueError()
            return cls(env.get('DRAGONGEAR_TOKEN', ''), env.get('DRAGONGEAR_PREFIX', ''),
                       Path(path), int(owner) if owner else None, limits)
        except (TypeError, ValueError):
            raise ValueError('Invalid configuration: check required token, prefix, owner, database and safety settings.') from None
