from dataclasses import dataclass
from pathlib import Path
import sqlite3
from contextlib import contextmanager


@dataclass(frozen=True)
class Macro:
    name: str
    expression: str
    uses: int


class MacroStore:
    def __init__(self, path):
        self.path = Path(path)

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS macros (user_id TEXT NOT NULL, name TEXT COLLATE BINARY NOT NULL, expression TEXT NOT NULL, uses INTEGER NOT NULL DEFAULT 0 CHECK(uses>=0), PRIMARY KEY(user_id,name))')
            db.execute('PRAGMA user_version=1')

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        try:
            with db:
                yield db
        finally:
            db.close()

    def save(self, user, name, expression):
        if not name.strip() or len(name) > 128 or not expression.strip() or len(expression) > 256:
            raise ValueError('Macro name/expression empty or too long (128/256 characters).')
        with self._connect() as db:
            db.execute('INSERT INTO macros VALUES (?,?,?,0) ON CONFLICT(user_id,name) DO UPDATE SET expression=excluded.expression,uses=0', (str(user), name, expression))

    def list(self, user, stats=False):
        with self._connect() as db:
            order = 'uses DESC, name' if stats else 'name'
            return tuple(Macro(*r) for r in db.execute('SELECT name,expression,uses FROM macros WHERE user_id=? ORDER BY ' + order, (str(user),)))

    def delete(self, user, name):
        with self._connect() as db:
            return bool(db.execute('DELETE FROM macros WHERE user_id=? AND name=?', (str(user), name)).rowcount)

    def roll(self, user, name, service):
        # A write transaction prevents save/delete from changing the expression
        # between its evaluation and its atomic increment.
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT expression,uses FROM macros WHERE user_id=? AND name=?', (str(user), name)).fetchone()
            if row is None:
                raise ValueError('Macro not found.')
            result = service.roll(row[0])
            db.execute('UPDATE macros SET uses=uses+1 WHERE user_id=? AND name=?', (str(user), name))
            return result, row[1] + 1
