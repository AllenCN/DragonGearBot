import dataclasses
from datetime import timedelta
import json
import os
import sqlite3
import pytest
from registry_fixtures import setup, model, SOURCE, TIME
from dragongear.characters.registry_types import RegistryError, StorageError, Context, snowflake, alias
from dragongear.characters.registry_store import RegistryStore, APPLICATION_ID, MAX_GENERATION
from dragongear.characters.lifecycle import OwnerLifecycle, OperatorLifecycle
from dragongear.characters.models import CharacterDataError
from dragongear.sheets.errors import SheetsError, Category


@pytest.mark.parametrize('value',[True,1,0,'0','01','+1',' 1','1 ','١','<@1>',str(2**64),''])
def test_identity_rejects_noncanonical(value):
    with pytest.raises(RegistryError) as e:snowflake(value)
    assert e.value.exit_code==2


@pytest.mark.parametrize('value',['','-a','_a','a b','a.b','é','a'*33,'@name'])
def test_alias_rejects_unsafe(value):
    with pytest.raises(RegistryError):alias(value)


def test_init_readonly_and_marker_schema(tmp_path):
    store=RegistryStore(tmp_path/'new.db')
    with pytest.raises(StorageError):OwnerLifecycle(store).roster('1001')
    assert not (tmp_path/'new.db').exists()
    store.initialize();before=(tmp_path/'new.db').read_bytes();store.initialize()
    assert (tmp_path/'new.db').read_bytes()==before
    with store._session() as con:
        assert con.execute('PRAGMA application_id').fetchone()[0]==APPLICATION_ID
        assert con.execute('PRAGMA foreign_keys').fetchone()[0]==1
    assert OwnerLifecycle(store).roster(str(2**64-1)).total==0
    assert (tmp_path/'new.db').read_bytes()==before


@pytest.mark.parametrize('kind',['empty','text','macro','unknown','altered','orphan','wal','malformed_payload'])
def test_wrong_corrupt_or_unknown_db_no_repair(tmp_path,kind):
    p=tmp_path/'foreign.db'
    if kind=='empty':p.touch()
    elif kind=='text':p.write_text('not sqlite')
    elif kind=='macro':
        with sqlite3.connect(p) as c:c.execute('CREATE TABLE macros(name TEXT)')
    else:
        store,op,owners=setup(tmp_path);p=tmp_path/'registry.sqlite3';op.register('1001','blue',SOURCE)
        with sqlite3.connect(p) as c:
            if kind=='unknown':c.execute('PRAGMA user_version=2')
            elif kind=='wal':c.execute('PRAGMA journal_mode=WAL')
            elif kind=='altered':c.execute('CREATE TABLE unexpected(x)')
            elif kind=='orphan':c.execute("INSERT INTO selections VALUES('1002','dm','','missing')")
            else:c.execute("UPDATE registrations SET payload='{}'")
    before=p.read_bytes();store=RegistryStore(p)
    if kind=='malformed_payload':
        with pytest.raises(StorageError):OwnerLifecycle(store).show('1001','blue')
        OperatorLifecycle(store).revoke('1001','blue');assert OwnerLifecycle(store).roster('1001').total==0
    else:
        with pytest.raises(StorageError):store.initialize()
        assert p.read_bytes()==before


def test_unsafe_paths_and_hardlinks(tmp_path):
    with pytest.raises(StorageError):RegistryStore('file:synthetic.db')
    with pytest.raises(StorageError):RegistryStore(tmp_path/'absent'/'db')
    p=tmp_path/'original';p.write_text('keep')
    q=tmp_path/'alias';os.link(p,q)
    with pytest.raises(StorageError):RegistryStore(q)
    assert p.read_text()=='keep'


def test_register_conflict_before_read_and_owner_isolation(tmp_path):
    store,op,owners=setup(tmp_path);op.register('1001','BLUE',SOURCE)
    def forbidden(_):raise AssertionError('No read')
    other=OperatorLifecycle(store,reader=forbidden)
    for owner,name,ref in [('1001','blue','OTHER_SYNTHETIC_SOURCE'),('1002','other',f'https://docs.google.com/spreadsheets/d/{SOURCE}/edit?gid=5#gid=6')]:
        with pytest.raises(RegistryError) as e:other.register(owner,name,ref)
        assert e.value.category=='registration_conflict'
    for action in (owners.show,owners.status):
        with pytest.raises(RegistryError) as a:action('1002','blue')
        with pytest.raises(RegistryError) as b:action('1001','missing')
        assert str(a.value)==str(b.value)
    assert owners.roster('1002').total==0
    assert not hasattr(owners,'register') and not hasattr(owners,'revoke')
    op.register('1002','blue','OTHER_SYNTHETIC_SOURCE')
    assert owners.roster('1002').entries[0].alias=='blue'
    assert owners.show('1001','blue').character.source.spreadsheet_id=='REDACTED'
    assert SOURCE not in repr(owners.show('1001','blue'))


def test_blank_and_failed_registration_no_partial_write(tmp_path):
    store,op,owners=setup(tmp_path)
    for value in [model(populated=False),SheetsError(Category.ACCESS)]:
        def read(_):
            if isinstance(value,Exception):raise value
            return value
        with pytest.raises((RegistryError,SheetsError)):OperatorLifecycle(store,reader=read).register('1001','blue',SOURCE)
        assert owners.roster('1001').total==0


def test_contexts_durability_clear_revoke_and_no_fallback(tmp_path):
    store,op,owners=setup(tmp_path)
    contexts=(Context.guild('2001'),Context.guild('2002'),Context.dm())
    for owner,source in [('1001',SOURCE),('1002','SECOND_SYNTHETIC_SOURCE')]:
        op.register(owner,'blue',source)
        assert all(owners.active(owner,c) is None for c in contexts)
        for c in contexts:owners.select(owner,'blue',c);owners.select(owner,'blue',c)
    reopened=OwnerLifecycle(RegistryStore(tmp_path/'registry.sqlite3'))
    assert all(reopened.active(o,c).alias=='blue' for o in ('1001','1002') for c in contexts)
    reopened.clear('1001',contexts[0]);reopened.clear('1001',contexts[0]);assert reopened.active('1001',contexts[0]) is None
    assert reopened.active('1001',contexts[1]) is not None
    op.revoke('1001','blue');assert all(reopened.active('1001',c) is None for c in contexts)
    assert all(reopened.active('1002',c) is not None for c in contexts)


@pytest.mark.parametrize('category',list(Category))
def test_refresh_failure_policy_every_sheets_category(tmp_path,category):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE);owners.select('1001','blue',Context.dm())
    with store._session() as con:before=dict(con.execute('SELECT * FROM registrations').fetchone())
    def fail(_):raise SheetsError(category)
    with pytest.raises(SheetsError):OperatorLifecycle(store,reader=fail,clock=lambda:TIME).refresh('1001','blue')
    status=owners.status('1001','blue');assert status.attempt=='failure' and status.category==category.value
    assert status.last_success==before['success']
    with store._session() as con:assert con.execute('SELECT payload FROM registrations').fetchone()[0]==before['payload']
    if category is Category.ACCESS:
        assert status.availability=='access_suspended' and status.system is None
        for call in (lambda:owners.show('1001','blue'),lambda:owners.select('1001','blue',Context.dm())):
            with pytest.raises(RegistryError) as e:call()
            assert e.value.category=='access_suspended'
    else:assert owners.show('1001','blue').status.attempt=='failure'


def test_suspension_sticky_and_recovery_same_context(tmp_path):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE);owners.select('1001','blue',Context.dm())
    for cat in (Category.ACCESS,Category.AUTH,Category.NETWORK):
        def fail(_):raise SheetsError(cat)
        with pytest.raises(SheetsError):OperatorLifecycle(store,reader=fail).refresh('1001','blue')
        assert owners.active('1001',Context.dm()).availability=='access_suspended'
    op.refresh('1001','blue');assert owners.active('1001',Context.dm(),body=True).status.availability=='usable'


@pytest.mark.parametrize('kind',['blank','drift','unsupported','invalid','bug'])
def test_nontransport_failures_keep_snapshot(tmp_path,kind):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE)
    def read(_):
        if kind=='blank':return model(populated=False)
        if kind=='drift':return model('sw5e_v0_1_1')
        if kind=='unsupported':raise RegistryError('unsupported_template',5)
        if kind=='invalid':raise CharacterDataError(())
        raise RuntimeError('synthetic bug')
    with pytest.raises((RegistryError,CharacterDataError,RuntimeError)):OperatorLifecycle(store,reader=read).refresh('1001','blue')
    assert owners.show('1001','blue').character.level==7
    assert owners.status('1001','blue').attempt==('pending_or_interrupted' if kind=='bug' else 'failure')


def test_success_replacement_and_selection_change_captures_original(tmp_path):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE);op.register('1001','indigo','SECOND_SYNTHETIC_SOURCE')
    for c in (Context.dm(),Context.guild('2001')):owners.select('1001','blue',c)
    def read(ref):
        owners.select('1001','indigo',Context.dm())
        return dataclasses.replace(model(source=ref.spreadsheet_id),name='Invented changed name',extracted_at=TIME+timedelta(seconds=10))
    OwnerLifecycle(store,reader=read).refresh_active('1001',Context.dm())
    assert owners.active('1001',Context.dm()).alias=='indigo'
    assert owners.active('1001',Context.guild('2001'),body=True).character.name=='Invented changed name'
    assert owners.show('1001','indigo').character.name!='Invented changed name'


@pytest.mark.parametrize('newer',['success','access','auth','pending'])
@pytest.mark.parametrize('older',['success','access'])
def test_latest_started_wins_across_connections(tmp_path,newer,older):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE)
    other=RegistryStore(tmp_path/'registry.sqlite3')
    def later(ref):
        if newer=='pending':raise RuntimeError('Interrupted newer read')
        if newer!='success':raise SheetsError(Category.ACCESS if newer=='access' else Category.AUTH)
        return dataclasses.replace(model(),name='Later authoritative')
    def first(ref):
        try:OperatorLifecycle(other,reader=later).refresh('1001','blue')
        except (SheetsError,RuntimeError):pass
        if older=='access':raise SheetsError(Category.ACCESS)
        return dataclasses.replace(model(),name='Older discarded')
    with pytest.raises(RegistryError) as e:OperatorLifecycle(store,reader=first).refresh('1001','blue')
    assert e.value.exit_code==9
    s=owners.status('1001','blue');assert s.attempt==('success' if newer=='success' else 'pending_or_interrupted' if newer=='pending' else 'failure')
    assert s.availability==('access_suspended' if newer=='access' else 'usable')
    if newer=='success':assert owners.show('1001','blue').character.name=='Later authoritative'


@pytest.mark.parametrize('reregister',[False,True])
def test_revoke_during_refresh_never_resurrects(tmp_path,reregister):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE);owners.select('1001','blue',Context.dm())
    with store._session() as con:old=con.execute('SELECT id FROM registrations').fetchone()[0]
    def read(ref):
        op.revoke('1001','blue')
        if reregister:op.register('1001','blue',SOURCE)
        return model()
    with pytest.raises(RegistryError) as e:OperatorLifecycle(store,reader=read).refresh('1001','blue')
    assert e.value.exit_code==9 and owners.active('1001',Context.dm()) is None
    with store._session() as con:
        row=con.execute('SELECT id FROM registrations').fetchone()
        assert row is None if not reregister else row[0]!=old


def test_pending_interrupted_retry_and_generation_overflow(tmp_path):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE)
    def bug(_):raise RuntimeError('synthetic')
    with pytest.raises(RuntimeError):OperatorLifecycle(store,reader=bug).refresh('1001','blue')
    assert OwnerLifecycle(RegistryStore(tmp_path/'registry.sqlite3')).status('1001','blue').attempt=='pending_or_interrupted'
    op.refresh('1001','blue');assert owners.status('1001','blue').attempt=='success'
    with store._session(True) as con:con.execute('UPDATE registrations SET generation=?',(MAX_GENERATION,))
    with pytest.raises(StorageError):op.refresh('1001','blue')


def test_commit_failure_rolls_back_and_no_network_under_lock(tmp_path,monkeypatch):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE)
    commits=[];original=store._commit
    def commit(con):
        commits.append(1)
        if len(commits)==2:raise sqlite3.OperationalError('synthetic commit failure')
        original(con)
    monkeypatch.setattr(store,'_commit',commit)
    with pytest.raises(StorageError):op.refresh('1001','blue')
    assert owners.status('1001','blue').attempt=='pending_or_interrupted'
    assert owners.show('1001','blue').character.name==model().name


def test_busy_and_selection_foreign_key(tmp_path):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE)
    with store._session() as c:identifier=c.execute('SELECT id FROM registrations').fetchone()[0]
    with pytest.raises(StorageError):
        with store._session(True) as c:c.execute("INSERT INTO selections VALUES('1002','dm','',?)",(identifier,))
    other=RegistryStore(tmp_path/'registry.sqlite3',timeout=.01)
    with store._session(True):
        with pytest.raises(StorageError):OwnerLifecycle(other).clear('1001',Context.dm())


def test_cached_operations_no_read_no_file_changes_and_fake_extractor_budget(tmp_path):
    from character_fixtures import character_fixture
    from dragongear.characters.service import preview_workbook
    from dragongear.sheets.client import SheetsClient
    transports=[]
    def read(ref):
        t=character_fixture();transports.append(t)
        return preview_workbook(SheetsClient(t),ref,clock=lambda:TIME).character
    store,_,_=setup(tmp_path);op=OperatorLifecycle(store,reader=read);op.register('1001','blue',SOURCE)
    op.refresh('1001','blue');assert len(transports)==2 and all(len(t.calls)==4 for t in transports)
    owners=OwnerLifecycle(store,reader=lambda _:pytest.fail('No network for cached operation'))
    owners.select('1001','blue',Context.dm());p=tmp_path/'registry.sqlite3';before=p.read_bytes()
    owners.roster('1001');owners.status('1001','blue');owners.show('1001','blue');owners.active('1001',Context.dm(),body=True)
    assert p.read_bytes()==before and not list(tmp_path.glob('*-journal'))


def test_known_synthetic_macro_path_rejected_before_open(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path);(tmp_path/'data').mkdir();p=tmp_path/'data/dragongear.sqlite3';p.write_bytes(b'synthetic keep')
    monkeypatch.setattr(sqlite3,'connect',lambda *a,**k:pytest.fail('Must not open macro path'))
    with pytest.raises(StorageError):RegistryStore(p)
    with pytest.raises(StorageError):RegistryStore(tmp_path/'data/../data/dragongear.sqlite3')
    assert p.read_bytes()==b'synthetic keep'


def test_registration_transaction_rollback_and_precheck_invalid_owner(tmp_path,monkeypatch):
    store,op,owners=setup(tmp_path)
    monkeypatch.setattr(store,'_commit',lambda _:(_ for _ in ()).throw(sqlite3.OperationalError('synthetic')))
    with pytest.raises(StorageError):op.register('1001','blue',SOURCE)
    assert owners.roster('1001').total==0
    def fail(*_):pytest.fail('No DB after invalid identity')
    monkeypatch.setattr(store,'_session',fail)
    with pytest.raises(RegistryError):op.register('01','blue',SOURCE)


def test_select_after_revoke_cannot_leave_orphan(tmp_path):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE);op.revoke('1001','blue')
    with pytest.raises(RegistryError):owners.select('1001','blue',Context.guild('2001'))
    assert owners.active('1001',Context.guild('2001')) is None


def test_no_active_refresh_and_foreign_refresh_do_not_read(tmp_path):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE)
    other=OwnerLifecycle(store,reader=lambda _:pytest.fail('No foreign read'))
    with pytest.raises(RegistryError) as e:other.refresh_active('1002',Context.dm())
    assert e.value.category=='no_active'
    with pytest.raises(RegistryError) as e:OperatorLifecycle(store,reader=lambda _:pytest.fail('No foreign read')).refresh('1002','blue')
    assert e.value.category=='not_found'


def test_unsigned_owner_guild_and_text_storage(tmp_path):
    store,op,owners=setup(tmp_path);identity=str(2**64-1)
    op.register(identity,'blue',SOURCE);owners.select(identity,'blue',Context.guild(identity))
    assert owners.active(identity,Context.guild(identity)).alias=='blue'
    with store._session() as con:
        assert con.execute('SELECT typeof(owner) FROM registrations').fetchone()[0]=='text'
        assert con.execute('SELECT typeof(context) FROM selections').fetchone()[0]=='text'


@pytest.mark.parametrize('collision',['alias','source'])
def test_registration_race_rechecked_transactionally(tmp_path,collision):
    store,op,owners=setup(tmp_path)
    def read(ref):
        op.register('1001' if collision=='alias' else '1002','blue' if collision=='alias' else 'other',
                    'SECOND_SYNTHETIC_SOURCE' if collision=='alias' else SOURCE)
        return model()
    with pytest.raises(RegistryError) as e:OperatorLifecycle(store,reader=read).register('1001','blue',SOURCE)
    assert e.value.category=='registration_conflict'
    with store._session() as con:assert con.execute('SELECT count(*) FROM registrations').fetchone()[0]==1


def test_access_failure_final_commit_failure_reports_no_recorded_suspension(tmp_path,monkeypatch):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE);original=store._commit;commits=[]
    def commit(con):
        commits.append(1)
        if len(commits)==2:raise sqlite3.OperationalError('synthetic finalization failure')
        original(con)
    def fail(_):raise SheetsError(Category.ACCESS)
    monkeypatch.setattr(store,'_commit',commit)
    with pytest.raises(StorageError):OperatorLifecycle(store,reader=fail).refresh('1001','blue')
    state=owners.status('1001','blue')
    assert state.attempt=='pending_or_interrupted' and state.availability=='usable' and state.completed is None


def test_failed_exclusive_init_cleans_only_new_file(tmp_path,monkeypatch):
    p=tmp_path/'new.db';other=tmp_path/'keep';other.write_bytes(b'preserve')
    store=RegistryStore(p);monkeypatch.setattr(store,'_commit',lambda _:(_ for _ in ()).throw(sqlite3.OperationalError('synthetic')))
    with pytest.raises(StorageError):store.initialize()
    assert not p.exists() and other.read_bytes()==b'preserve'


def test_corrupt_source_metadata_is_not_an_input_error(tmp_path):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE)
    with sqlite3.connect(tmp_path/'registry.sqlite3') as con:con.execute("UPDATE registrations SET source='invalid source'")
    with pytest.raises(StorageError) as e:owners.status('1001','blue')
    assert e.value.exit_code==8
