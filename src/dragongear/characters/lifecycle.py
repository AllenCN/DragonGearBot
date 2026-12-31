"""Owner-scoped cached services and distinct trusted operator operations."""
from dataclasses import replace
from datetime import datetime, timezone
import uuid
from .codec import encode, decode
from .models import CharacterDataError, Readiness
from .registry_types import (RegistryError, StorageError, Status, Roster, StoredCharacter,
    alias, snowflake, context, utc)
from .registry_store import MAX_GENERATION, FAILURES
from dragongear.sheets.errors import SheetsError
from dragongear.sheets.reference import parse_reference, SpreadsheetReference


def read_sheet(reference):
    """Lazy real adapter, used only after DB/identity/conflict prechecks."""
    from dragongear.sheets.client import SheetsClient
    from .service import preview_workbook
    client=SheetsClient()
    try:
        outcome=preview_workbook(client,reference)
        if outcome.character is None:raise RegistryError('unsupported_template',5)
        return outcome.character
    finally:client.close()


def _find(con,owner,name):
    row=con.execute('SELECT * FROM registrations WHERE owner=? AND alias=?',(owner,name)).fetchone()
    if row is None:raise RegistryError('not_found')
    return row


def _decoded(row):return decode(row['payload'],row['source'],row['template'],row['success'])


def _status(row):
    p=_decoded(row) if row['availability']=='usable' else None
    return Status(row['alias'],row['availability'],row['success'],row['attempt'],row['started'],
        row['completed'],row['category'],row['last_completed'],row['last_category'],row['last_completed_at'],
        p.system.value if p else None,p.template.value if p else None)


def _usable(row):
    if row['availability']!='usable':raise RegistryError('access_suspended')
    p=_decoded(row)
    # The public owner projection never carries a real reference or DB handle.
    return StoredCharacter(_status(row),replace(p,source=SpreadsheetReference('REDACTED'),workbook_title='Stored character'))


class _Service:
    def __init__(self,store,*,reader=read_sheet,clock=None):
        self._store=store;self._reader=reader
        self._clock=clock or (lambda:datetime.now(timezone.utc))

    def _refresh(self,owner,name,registration=None):
        owner=snowflake(owner);name=alias(name);started=utc(self._clock())
        with self._store._session(True) as con:
            row=_find(con,owner,name)
            if registration is not None and row['id']!=registration:raise RegistryError('superseded',9)
            if row['generation']>=MAX_GENERATION:raise StorageError('generation_exhausted')
            generation=row['generation']+1;captured=dict(row)
            con.execute("UPDATE registrations SET generation=?, attempt='pending_or_interrupted', started=?, completed=NULL, category=NULL WHERE owner=? AND id=?",
                        (generation,started,owner,row['id']))
        candidate=None;failure=None
        try:
            candidate=self._reader(SpreadsheetReference(captured['source']))
            if candidate.template.value!=captured['template']:raise RegistryError('template_changed')
            if candidate.readiness is not Readiness.READY:raise RegistryError('registration_not_ready')
            if candidate.source.spreadsheet_id!=captured['source']:raise StorageError('invalid_snapshot')
            payload=encode(candidate)
        except (SheetsError,CharacterDataError,RegistryError) as error:
            if isinstance(error,StorageError):raise
            category=error.category.value if isinstance(error,SheetsError) else error.category
            if category not in FAILURES:raise
            failure=error
        completed=utc(self._clock())
        with self._store._session(True) as con:
            row=con.execute('SELECT * FROM registrations WHERE owner=? AND id=?',(owner,captured['id'])).fetchone()
            if row is None or row['generation']!=generation or row['source']!=captured['source'] or row['template']!=captured['template']:
                raise RegistryError('superseded',9)
            if failure is None:
                con.execute("UPDATE registrations SET payload=?, success=?, availability='usable', attempt='success', completed=?, category=NULL, last_completed='success', last_category=NULL, last_completed_at=? WHERE owner=? AND id=? AND generation=?",
                    (payload,utc(candidate.extracted_at),completed,completed,owner,captured['id'],generation))
            else:
                category=failure.category.value if isinstance(failure,SheetsError) else failure.category
                con.execute("UPDATE registrations SET availability=?, attempt='failure', completed=?, category=?, last_completed='failure', last_category=?, last_completed_at=? WHERE owner=? AND id=? AND generation=?",
                    ('access_suspended' if category=='inaccessible_or_not_found' else row['availability'],completed,category,category,completed,owner,captured['id'],generation))
        if failure is not None:raise failure
        # Do not re-resolve an alias/context after commit: a concurrent revoke
        # must not cause this operation to return a different registration.
        return Status(captured['alias'],'usable',utc(candidate.extracted_at),'success',started,completed,
                      None,'success',None,completed,candidate.system.value,candidate.template.value)


class OwnerLifecycle(_Service):
    def roster(self,owner):
        owner=snowflake(owner)
        with self._store._session() as con:
            total=con.execute('SELECT count(*) FROM registrations WHERE owner=?',(owner,)).fetchone()[0]
            rows=con.execute('SELECT * FROM registrations WHERE owner=? ORDER BY alias LIMIT 50',(owner,)).fetchall()
            return Roster(tuple(_status(row) for row in rows),total)

    def status(self,owner,name):
        owner=snowflake(owner);name=alias(name)
        with self._store._session() as con:return _status(_find(con,owner,name))

    def show(self,owner,name):
        owner=snowflake(owner);name=alias(name)
        with self._store._session() as con:return _usable(_find(con,owner,name))

    def select(self,owner,name,where):
        owner=snowflake(owner);name=alias(name);where=context(where)
        with self._store._session(True) as con:
            row=_find(con,owner,name);_usable(row)
            con.execute('INSERT INTO selections(owner,kind,context,registration) VALUES(?,?,?,?) ON CONFLICT(owner,kind,context) DO UPDATE SET registration=excluded.registration WHERE selections.registration!=excluded.registration',
                        (owner,where.kind,where.key,row['id']))
            return _status(row)

    def clear(self,owner,where):
        owner=snowflake(owner);where=context(where)
        with self._store._session(True) as con:
            con.execute('DELETE FROM selections WHERE owner=? AND kind=? AND context=?',(owner,where.kind,where.key))

    def active(self,owner,where,*,body=False):
        owner=snowflake(owner);where=context(where)
        with self._store._session() as con:
            row=con.execute('SELECT r.* FROM registrations r JOIN selections s ON s.owner=r.owner AND s.registration=r.id WHERE s.owner=? AND s.kind=? AND s.context=?',(owner,where.kind,where.key)).fetchone()
            if row is None:
                if body:raise RegistryError('no_active')
                return None
            return _usable(row) if body else _status(row)

    def refresh_active(self,owner,where):
        owner=snowflake(owner);where=context(where)
        with self._store._session() as con:
            row=con.execute('SELECT r.id,r.alias FROM registrations r JOIN selections s ON s.owner=r.owner AND s.registration=r.id WHERE s.owner=? AND s.kind=? AND s.context=?',(owner,where.kind,where.key)).fetchone()
            if row is None:raise RegistryError('no_active')
            name,registration=row['alias'],row['id']
        return self._refresh(owner,name,registration)


class OperatorLifecycle(_Service):
    def register(self,owner,name,reference,*,id_factory=uuid.uuid4):
        owner=snowflake(owner);name=alias(name);reference=parse_reference(reference)
        def conflict(con):
            if con.execute('SELECT 1 FROM registrations WHERE (owner=? AND alias=?) OR source=?',(owner,name,reference.spreadsheet_id)).fetchone():
                raise RegistryError('registration_conflict')
        with self._store._session() as con:conflict(con)
        candidate=self._reader(reference)
        if candidate.source!=reference:raise StorageError('invalid_snapshot')
        if candidate.readiness is not Readiness.READY:raise RegistryError('registration_not_ready')
        payload=encode(candidate);created=utc(self._clock());identifier=str(id_factory())
        if str(uuid.UUID(identifier,version=4))!=identifier:raise ValueError('Invalid ID factory')
        with self._store._session(True) as con:
            conflict(con)
            con.execute("INSERT INTO registrations(id,owner,alias,source,template,created,payload,codec,success,availability,generation,attempt) VALUES(?,?,?,?,?,?,?,1,?,'usable',0,'never')",
                (identifier,owner,name,reference.spreadsheet_id,candidate.template.value,created,payload,utc(candidate.extracted_at)))
        return Status(name,'usable',utc(candidate.extracted_at),'never',None,None,None,None,None,None,candidate.system.value,candidate.template.value)

    def revoke(self,owner,name):
        owner=snowflake(owner);name=alias(name)
        with self._store._session(True) as con:
            row=_find(con,owner,name)
            con.execute('DELETE FROM registrations WHERE owner=? AND id=?',(owner,row['id']))

    def refresh(self,owner,name):return self._refresh(owner,name)
