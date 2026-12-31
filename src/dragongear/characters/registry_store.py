"""Dedicated schema-1 SQLite. Connections are private, short-lived and checked."""
from contextlib import contextmanager
from pathlib import Path
import os
import sqlite3
import stat
import uuid
from .registry_types import StorageError, alias, snowflake, timestamp, RegistryError
from .models import Template
from dragongear.sheets.reference import SpreadsheetReference
from dragongear.sheets.errors import SheetsError

APPLICATION_ID=0x44474348
MAX_GENERATION=2**63-1
BUSY_SECONDS=5.0
FAILURES=('authentication_failure','inaccessible_or_not_found','missing_invalid_credentials',
    'missing_dependency','invalid_reference','api_configuration','quota_transient','timeout_network',
    'malformed_response','unsupported_template','invalid_character_data','registration_not_ready','template_changed')
ID_CHECK="length({0}) BETWEEN 1 AND 20 AND {0} NOT GLOB '*[^0-9]*' AND substr({0},1,1) BETWEEN '1' AND '9' AND (length({0})<20 OR {0}<='18446744073709551615')"
DDL=(f'''CREATE TABLE registrations (
 id TEXT PRIMARY KEY NOT NULL,
 owner TEXT NOT NULL CHECK({ID_CHECK.format('owner')}),
 alias TEXT NOT NULL CHECK(length(alias) BETWEEN 1 AND 32 AND alias NOT GLOB '*[^a-z0-9_-]*' AND substr(alias,1,1) GLOB '[a-z0-9]'),
 source TEXT NOT NULL UNIQUE,
 template TEXT NOT NULL CHECK(template IN ('dnd5e_v0_1','dnd5e_v0_2','sw5e_v0_1_1','dbznd5e_v0_1')),
 created TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(length(CAST(payload AS BLOB))<=262144),
 codec INTEGER NOT NULL CHECK(codec=1),
 success TEXT NOT NULL,
 availability TEXT NOT NULL CHECK(availability IN ('usable','access_suspended')),
 generation INTEGER NOT NULL CHECK(generation BETWEEN 0 AND {MAX_GENERATION}),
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
)''',f'''CREATE TABLE selections (
 owner TEXT NOT NULL, kind TEXT NOT NULL, context TEXT NOT NULL, registration TEXT NOT NULL,
 PRIMARY KEY(owner,kind,context),
 CHECK((kind='dm' AND context='') OR (kind='guild' AND {ID_CHECK.format('context')})),
 FOREIGN KEY(owner,registration) REFERENCES registrations(owner,id) ON DELETE CASCADE
)''')


def translate(error):
    code=getattr(error,'sqlite_errorcode',0) or 0
    # Python3.10 lacks sqlite_errorcode and exported primary-result constants.
    busy=(code & 255 in (5,6) or (isinstance(error,sqlite3.OperationalError) and
          error.args in (('database is locked',),('database table is locked',),('database schema is locked',))))
    return StorageError('storage_busy' if busy else 'storage_failure')


def path_for(value):
    try:
        raw=os.fspath(value)
        if type(raw) is not str or not raw.strip() or '\x00' in raw or raw.startswith(('file:',':','\\\\','//')):raise ValueError()
        if ':' in raw[len(Path(raw).drive):]:raise ValueError()
        p=Path(raw).absolute()
        for part in (p,*p.parents):
            if part.exists() or part.is_symlink():
                s=part.lstat()
                if stat.S_ISLNK(s.st_mode) or getattr(s,'st_file_attributes',0)&0x400:raise ValueError()
        p=p.resolve(strict=False)
        banned=[Path.cwd()/'data/dragongear.sqlite3']
        configured=os.environ.get('DRAGONGEAR_DB_PATH')
        if configured:banned.append(Path(configured))
        for other in banned:
            if p==other.resolve(strict=False) or (p.exists() and other.exists() and os.path.samefile(p,other)):raise ValueError()
        if not p.parent.is_dir():raise ValueError()
        if os.name!='nt' and p.parent.stat().st_mode & 0o077:raise ValueError()
        if p.exists():
            s=p.stat()
            if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:raise ValueError()
            if os.name!='nt' and s.st_mode & 0o077:raise ValueError()
        return p
    except (OSError,ValueError,TypeError,RuntimeError):raise StorageError('invalid_database_path') from None


def validate_row(row):
    try:
        if str(uuid.UUID(row['id'],version=4))!=row['id']:raise ValueError()
        snowflake(row['owner'])
        if alias(row['alias'])!=row['alias']:raise ValueError()
        SpreadsheetReference(row['source']);Template(row['template'])
        for key in ('created','success','started','completed','last_completed_at'):
            if row[key] is not None:timestamp(row[key])
        if row['category'] is not None and row['category'] not in FAILURES:raise ValueError()
        if row['last_category'] is not None and row['last_category'] not in FAILURES:raise ValueError()
        if row['last_completed']=='success' and row['last_category'] is not None:raise ValueError()
        if row['last_completed']=='failure' and row['last_category'] not in FAILURES:raise ValueError()
    except (ValueError,TypeError,RegistryError,SheetsError):raise StorageError('invalid_registry') from None
    # Never decode here: operator revoke must be able to remove a bad payload.


class RegistryStore:
    def __init__(self,path,*,timeout=BUSY_SECONDS):
        self._path=path_for(path)
        if type(timeout) not in (int,float) or not 0<=timeout<=BUSY_SECONDS:raise ValueError('Invalid busy timeout')
        self._timeout=timeout

    def _connect(self,write=False,*,creating=False):
        p=path_for(self._path)
        if not p.exists():raise StorageError('registry_missing')
        before=p.stat()
        con=None
        try:
            if not creating:
                # Reject foreign/versioned/WAL files before SQLite can create
                # auxiliary files or attempt recovery. Only init's exclusive
                # empty file bypasses this header precheck.
                with p.open('rb') as file:header=file.read(100)
                if (len(header)!=100 or header[:16]!=b'SQLite format 3\x00' or header[18:20]!=b'\x01\x01'
                        or int.from_bytes(header[68:72],'big')!=APPLICATION_ID
                        or int.from_bytes(header[60:64],'big')!=1):
                    raise StorageError('invalid_registry')
                if write:
                    check=self._connect(False)
                    try:self._validate(check)
                    finally:check.close()
            con=sqlite3.connect(p.as_uri()+('?mode=rw' if write else '?mode=ro'),uri=True,
                                isolation_level=None,timeout=self._timeout)
            con.row_factory=sqlite3.Row
            con.execute('PRAGMA foreign_keys=ON');con.execute('PRAGMA trusted_schema=OFF')
            if (p.stat().st_dev,p.stat().st_ino)!=(before.st_dev,before.st_ino):
                con.close();raise StorageError('invalid_database_path')
            return con
        except (sqlite3.Error,OSError) as error:
            if con is not None:con.close()
            raise translate(error) from None

    def _validate(self,con):
        if con.execute('PRAGMA application_id').fetchone()[0]!=APPLICATION_ID or con.execute('PRAGMA user_version').fetchone()[0]!=1:
            raise StorageError('invalid_registry')
        objects=con.execute("SELECT type,name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
        if [(x['type'],x['name'],x['sql']) for x in objects]!=[('table','registrations',DDL[0]),('table','selections',DDL[1])]:
            raise StorageError('invalid_registry')
        if con.execute('PRAGMA journal_mode').fetchone()[0]!='delete':raise StorageError('invalid_registry')
        if con.execute('PRAGMA integrity_check').fetchall()[0][0]!='ok' or con.execute('PRAGMA foreign_key_check').fetchall():
            raise StorageError('invalid_registry')
        for row in con.execute('SELECT * FROM registrations'):validate_row(row)

    @contextmanager
    def _session(self,write=False):
        con=self._connect(write)
        try:
            con.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
            self._validate(con)
            yield con
            if write:self._commit(con)
            else:con.rollback()
        except (sqlite3.Error,OSError) as error:
            con.rollback();raise translate(error) from None
        except BaseException:
            con.rollback();raise
        finally:con.close()

    def _commit(self,con):con.commit()

    def initialize(self):
        p=path_for(self._path)
        if p.exists():
            from .codec import decode
            with self._session() as con:
                for row in con.execute('SELECT * FROM registrations'):
                    decode(row['payload'],row['source'],row['template'],row['success'])
            return
        identity=None
        try:
            fd=os.open(p,os.O_RDWR|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600)
            try:
                s=os.fstat(fd);identity=(s.st_dev,s.st_ino)
            finally:os.close(fd)
            con=self._connect(True,creating=True)
            try:
                con.execute('BEGIN IMMEDIATE')
                con.execute(f'PRAGMA application_id={APPLICATION_ID}');con.execute('PRAGMA user_version=1')
                for sql in DDL:con.execute(sql)
                self._commit(con)
            finally:con.close()
            with self._session():pass
        except (OSError,sqlite3.Error,StorageError) as error:
            if identity is not None and p.exists():
                s=p.stat()
                if (s.st_dev,s.st_ino)==identity:p.unlink()
            if isinstance(error,StorageError):raise
            raise translate(error) from None
