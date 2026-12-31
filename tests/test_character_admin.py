import os
import subprocess
import sys
from pathlib import Path
import pytest
from registry_fixtures import model, setup, SOURCE
from dragongear.characters.admin import main, render_stored
from dragongear.characters.registry_types import RegistryError, Context
from dragongear.sheets.errors import SheetsError, Category
from dragongear.characters.models import CharacterDataError


@pytest.mark.parametrize('args',[
    [],['--db','SECRET_PATH','show','--owner','01','--alias','blue'],
    ['--db','SECRET_PATH','select','--owner','1001','--alias','blue'],
    ['--db','SECRET_PATH','select','--owner','1001','--alias','blue','--dm','--guild','2001'],
    ['--db','SECRET_PATH','list','--owner','1001','--guild','2001'],
    ['--db','SECRET_PATH','register','--owner','1001','--alias','blue','https://SECRET.invalid'],
    ['--db','SECRET_PATH','status','--owner','1001','--alias','BAD/SECRET'],
    ['list','--owner','1001'],['--db','SECRET_PATH','UNKNOWN_SECRET'],
])
def test_invalid_arguments_no_db_no_raw_echo(args,capsys):
    def forbidden(*_):raise AssertionError('No storage')
    try:code=main(args,store_factory=forbidden)
    except SystemExit as e:code=e.code
    assert code==2
    output=capsys.readouterr();assert 'SECRET' not in output.err+output.out


@pytest.mark.parametrize('args',[['--help'],['show','--help'],['register','--help']])
def test_help_no_storage(args,capsys):
    with pytest.raises(SystemExit) as e:main(args,store_factory=lambda *_:pytest.fail('No DB'))
    assert e.value.code==0 and 'usage:' in capsys.readouterr().out


def test_operator_cli_all_local_commands_and_reopen(tmp_path,capsys):
    db=tmp_path/'cli.db';base=['--db',str(db)]
    def run(args):
        code=main(base+args,reader=lambda ref:model(source=ref.spreadsheet_id))
        output=capsys.readouterr();assert SOURCE not in output.out+output.err;assert str(db) not in output.out+output.err
        return code,output.out
    assert run(['init'])[0]==0
    assert run(['list','--owner','1001'])[0]==0
    assert run(['active','--owner','1001','--dm'])==(0,'Active selection: none\n')
    assert run(['register','--owner','1001','--alias','Blue',SOURCE])[0]==0
    assert run(['status','--owner','1001','--alias','blue'])[0]==0
    code,text=run(['show','--owner','1001','--alias','blue']);assert code==0 and 'Stored snapshot' in text and 'Persistence: dedicated registry' in text
    assert 'no data saved' not in text and 'live sheet' not in text
    assert run(['select','--owner','1001','--alias','blue','--guild','2001'])[0]==0
    assert run(['active','--owner','1001','--guild','2001'])[0]==0
    assert run(['refresh','--owner','1001','--alias','blue'])[0]==0
    assert run(['clear','--owner','1001','--guild','2001'])[0]==0
    assert run(['revoke','--owner','1001','--alias','blue'])[0]==0
    assert run(['show','--owner','1001','--alias','blue'])[0]==7


@pytest.mark.parametrize('error,expected',[(SheetsError(c),SheetsError(c).exit_code) for c in Category]+
    [(RegistryError('unsupported_template',5),5),(CharacterDataError(()),6),(RegistryError('template_changed'),7),
     (RegistryError('superseded',9),9)])
def test_cli_read_errors_are_safe(error,expected,tmp_path,capsys):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE)
    def fail(_):raise error
    code=main(['--db',str(tmp_path/'registry.sqlite3'),'refresh','--owner','1001','--alias','blue'],reader=fail)
    assert code==expected
    output=capsys.readouterr().err;assert SOURCE not in output and str(tmp_path) not in output


def test_missing_db_code8_and_no_create(tmp_path,capsys):
    db=tmp_path/'missing.db'
    assert main(['--db',str(db),'list','--owner','1001'])==8
    assert not db.exists() and 'outcome not recorded' in capsys.readouterr().err


def test_suspended_status_no_snapshot_and_show_blocked(tmp_path,capsys):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE)
    def fail(_):raise SheetsError(Category.ACCESS)
    with pytest.raises(SheetsError):type(op)(store,reader=fail).refresh('1001','blue')
    base=['--db',str(tmp_path/'registry.sqlite3')]
    assert main(base+['status','--owner','1001','--alias','blue'])==0
    text=capsys.readouterr().out
    assert 'access_suspended' in text and 'System:' not in text and 'Mira' not in text
    assert main(base+['show','--owner','1001','--alias','blue'])==7


def test_list_bounded_and_alias_addressable(tmp_path,capsys):
    store,op,owners=setup(tmp_path)
    for i in range(52):op.register('1001',f'char{i:02}',f'B1_SYNTHETIC_SOURCE_{i:02}')
    assert main(['--db',str(tmp_path/'registry.sqlite3'),'list','--owner','1001'])==0
    output=capsys.readouterr().out;assert 'showing first 50 of 52' in output and 'char51:' not in output and len(output)<65536
    assert owners.show('1001','char51').status.alias=='char51'


@pytest.mark.parametrize('args',[['characters','--help'],['characters','register','--help'],
    ['characters','--db','SYNTHETIC_SECRET','show','--owner','01','--alias','blue']])
def test_fresh_process_no_optional_import_auth_rng_or_logs(args,tmp_path):
    script=r'''
import builtins,sys,socket
original=builtins.__import__
def guarded(name,*a,**k):
    if name.startswith(('discord','google','requests','rolldice','dragongear.storage','dragongear.discord')):
        raise AssertionError('Forbidden optional/runtime import')
    return original(name,*a,**k)
builtins.__import__=guarded
socket.create_connection=lambda *a,**k: (_ for _ in ()).throw(AssertionError('No network'))
from dragongear.__main__ import main
main(sys.argv[1:])
'''
    env={k:v for k,v in os.environ.items() if not k.startswith('DRAGONGEAR_')};env.pop('PYTHONPATH',None)
    env.update(PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1')
    result=subprocess.run([sys.executable,'-B','-c',script,*args],cwd=tmp_path,env=env,capture_output=True,text=True)
    assert result.returncode==(2 if 'SYNTHETIC_SECRET' in args else 0),result.stderr
    assert list(tmp_path.iterdir())==[] and 'SYNTHETIC_SECRET' not in result.stdout+result.stderr


def test_dispatch_route_does_not_change_existing_preview(monkeypatch):
    from dragongear.__main__ import main as dispatch
    from dragongear.characters import admin
    monkeypatch.setattr(admin,'main',lambda argv:0 if argv==['--help'] else 99)
    with pytest.raises(SystemExit) as e:dispatch(['characters','--help'])
    assert e.value.code==0


def test_fresh_process_cached_registry_selection_and_body(tmp_path):
    store,op,owners=setup(tmp_path);op.register('1001','blue',SOURCE);owners.select('1001','blue',Context.dm())
    db=tmp_path/'registry.sqlite3';before=db.read_bytes()
    env={k:v for k,v in os.environ.items() if not k.startswith('DRAGONGEAR_')};env.pop('PYTHONPATH',None)
    env.update(PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1')
    for args in [('list',),('status','--alias','blue'),('show','--alias','blue'),('active','--dm')]:
        result=subprocess.run([sys.executable,'-B','-m','dragongear','characters','--db',str(db),*args,'--owner','1001'],
            cwd=tmp_path,env=env,capture_output=True,text=True)
        assert result.returncode==0,result.stderr
        assert 'blue' in result.stdout and SOURCE not in result.stdout+result.stderr
        assert str(db) not in result.stdout+result.stderr and db.read_bytes()==before


def test_legacy_terminal_unicode_escape_and_final_budget(monkeypatch):
    import dragongear.characters.admin as admin
    class Stream:encoding='ascii'
    monkeypatch.setattr(admin.sys,'stdout',Stream())
    assert admin.terminal_text('Test 星')=='Test \\u661f'
    rendered=admin.terminal_text('星'*20000)
    assert len(rendered)<=65536 and '[Terminal display truncated]' in rendered
