import asyncio
import importlib
import os
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
import pytest
import rolldice
from dragongear.config import Config, Limits
from dragongear.dice.expressions import ALIASES, expand, split_comment, validate
from dragongear.dice.models import RollRequest
from dragongear.dice.service import DiceService, PRESETS
from dragongear.storage.macros import MacroStore


@pytest.mark.parametrize('env', [{}, {'DRAGONGEAR_TOKEN':'x'}, {'DRAGONGEAR_TOKEN':'x','DRAGONGEAR_PREFIX':' '},
    {'DRAGONGEAR_TOKEN':'x','DRAGONGEAR_PREFIX':'dg.'}, {'DRAGONGEAR_TOKEN':'x','DRAGONGEAR_PREFIX':' DG. '},
    {'DRAGONGEAR_TOKEN':'x','DRAGONGEAR_PREFIX':'x','DRAGONGEAR_MAX_WORK':'0'},
    {'DRAGONGEAR_TOKEN':'x','DRAGONGEAR_PREFIX':'x','DRAGONGEAR_OWNER_ID':'bad'}])
def test_bad_config(env):
    with pytest.raises(ValueError): Config.from_env(env)


def test_config():
    cfg = Config.from_env({'DRAGONGEAR_TOKEN':'private','DRAGONGEAR_PREFIX':'custom!'})
    assert cfg.prefix == 'custom!'
    assert 'private' not in repr(cfg)
    assert cfg.db_path.name == 'dragongear.sqlite3'


def test_imports_no_side_effects(tmp_path):
    code = '''import socket, sqlite3, logging, pkgutil, importlib
def fail(*a, **kw): raise AssertionError('startup side effect')
socket.socket.connect = fail
sqlite3.connect = fail
logging.basicConfig = fail
import discord.ext.commands
discord.ext.commands.Bot.run = fail
import dragongear
for module in pkgutil.walk_packages(dragongear.__path__, dragongear.__name__ + '.'):
    importlib.import_module(module.name)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize('alias,target', ALIASES.items())
def test_aliases(alias, target):
    assert expand('  '+alias+' + 2 ') == target+' + 2'


def test_alias_boundaries_comments_case():
    assert expand('advantage standard my_std ADV 2d20K1 2d20k1 2d6X1 2d6x1 1d6R 1d6r') == 'advantage standard my_std ADV 2d20K1 2d20k1 2d6X1 2d6x1 1d6R 1d6r'
    assert split_comment(' adv # best # std ') == ('adv', ' best # std ')


@pytest.mark.parametrize('expression', ['1d6','2d6+1d8','(2+3)*4','adv','dis','4d6K3','4d6k3','1d6r','2d6r<3','2d6r>4','4/3','1 0 d 6 + 2','d20','2.5+1','7//2','7%2','-3+5'])
def test_actual_library(expression):
    result = DiceService().roll(expression)
    assert type(result.total) in (int,float)
    assert result.raw_explanation
    if expression == '4/3': assert result.total == 4/3


def stub_service(values):
    iterator = iter(values)
    return DiceService(evaluator=lambda *a, **kw: (next(iterator), 'raw*text'))


def test_iterative():
    r = stub_service([5,4,8]).iterroll('std', 3, 5)
    assert [x.total for x in r.results] == [5,4,8]
    assert (r.total,r.successes,r.difficulty) == (17,2,5)
    for dc in (None,0):
        r = stub_service([1,2]).iterroll('d6',2,dc)
        assert r.total == 3 and r.successes is None and r.difficulty is None


@pytest.mark.parametrize('count,dc', [(0,None),(-1,None),(26,None),(1,-1),(1,1.5)])
def test_iterative_invalid(count,dc):
    with pytest.raises(ValueError): DiceService().iterroll('d6',count,dc)


@pytest.mark.parametrize('count',[1,25])
def test_batch(count):
    requests = tuple(RollRequest('1',str(i)) for i in range(count))
    results = DiceService().batchroll(requests)
    assert [r.comment for r in results] == [str(i) for i in range(count)]


@pytest.mark.parametrize('requests',[(), (RollRequest('1','a'),)*26, (RollRequest('d6',''),), (RollRequest('d6','a'),RollRequest('9999d6','b'))])
def test_batch_validate_before_rng(requests):
    called=[]
    service = DiceService(evaluator=lambda *a,**kw: called.append(a))
    with pytest.raises(ValueError): service.batchroll(requests)
    assert not called


def test_batch_evaluation_failure():
    with pytest.raises(ValueError): DiceService().batchroll((RollRequest('1','ok'),RollRequest('1/0','bad')))


@pytest.mark.parametrize('expression', ['', ' '*3, '1'*257,'1001d6','1d1001','500d6+501d6','999d6+adv',
    '1d0','0d6','1d6!','1d1R','1d6R>0','2**999999','2^9','2d6X1','2d6x1',
    'prime(7)','__import__(1)','1;2','1d6garbage','2d6K2','2d6K<1','d6r>6','d6r<1','d6r7'])
def test_safety(expression):
    with pytest.raises(ValueError): DiceService().roll(expression)


def test_limits():
    assert validate('1000d1000', Limits())[1] == 1000
    assert validate('500d6+500d8', Limits())[1] == 1000
    with pytest.raises(ValueError): DiceService().iterroll('101d6',25)
    with pytest.raises(ValueError): DiceService().batchroll((RollRequest('101d6','x'),)*25)
    with pytest.raises(ValueError): DiceService().iterroll('100d6r',13)
    with pytest.raises(ValueError): DiceService(Limits(length=3)).roll('adv')


@pytest.mark.parametrize('value',[float('inf'),float('nan'),complex(1,2),True,'3'])
def test_result_rejection(value):
    with pytest.raises(ValueError): stub_service([value]).roll('1')


def test_seed(monkeypatch):
    service = DiceService()
    with pytest.raises(ValueError): service.reseed(42)
    service.reseed(42,authorized=True)
    sequence = [service.roll('2d20').total for _ in range(5)]
    service.reseed(42,authorized=True)
    assert sequence == [service.roll('2d20').total for _ in range(5)]
    seeds=[]
    monkeypatch.setattr(rolldice.random,'seed',lambda seed: seeds.append(seed))
    monkeypatch.setattr('dragongear.dice.service.time.time_ns',lambda:123456789)
    service.reseed()
    service.roll('d6')
    assert seeds == [123456789]


def test_rng_serialized():
    entered, release, reseeded = threading.Event(), threading.Event(), threading.Event()
    def evaluator(*args,**kwargs):
        entered.set()
        assert release.wait(3)
        assert not reseeded.is_set()
        return 1,'one'
    service = DiceService(evaluator=evaluator)
    def seed():
        service.reseed(1,authorized=True)
        reseeded.set()
    with ThreadPoolExecutor(2) as pool:
        roll = pool.submit(service.iterroll,'1',3)
        assert entered.wait(3)
        seeded = pool.submit(seed)
        assert not reseeded.wait(.05)
        release.set()
        assert roll.result().total == 3
        seeded.result()
    assert reseeded.is_set()


@pytest.mark.parametrize('name', list(PRESETS) + ['unknown',None])
def test_presets(name):
    selected,fallback,result = DiceService().randchar(name)
    expected = name if name in PRESETS else 'DnD 5e'
    count, expression = PRESETS[expected]
    assert selected == expected and len(result.results) == count
    assert all(r.expanded_expression == expression for r in result.results)
    assert fallback == (name == 'unknown')


def test_macro_lifecycle(tmp_path):
    path = tmp_path/'nested'/'macros.sqlite3'
    store = MacroStore(path)
    assert not path.exists()
    store.initialize(); store.initialize()
    store.save(1,'Case','1')
    store.save(1,'case','2')
    store.save(2,'Case','3')
    assert len(store.list(1)) == 2
    assert store.roll(1,'Case',DiceService())[1] == 1
    store = MacroStore(path)
    assert store.list(1,True)[0].name == 'Case'
    store.save(1,'Case','bad syntax')
    assert len(store.list(1)) == 2 and store.list(1)[0].uses == 0
    with pytest.raises(ValueError): store.roll(1,'Case',DiceService())
    assert store.list(1)[0].uses == 0
    assert store.delete(1,'Case') and not store.delete(1,'Case')
    assert store.list(2)[0].expression == '3'
    with pytest.raises(ValueError): store.roll(1,'Case',DiceService())


def test_macro_concurrency_and_sql(tmp_path):
    store = MacroStore(tmp_path/'m.db'); store.initialize()
    name = "'); DROP TABLE macros;--"
    store.save(2**100,name,'1')
    with ThreadPoolExecutor(8) as pool:
        uses = list(pool.map(lambda _: store.roll(2**100,name,DiceService())[1],range(32)))
    assert sorted(uses) == list(range(1,33))
    assert store.list(2**100)[0].uses == 32


@pytest.mark.parametrize('name,expression',[('','1'),('x',''),('a'*129,'1'),('x','1'*257)])
def test_macro_storage_limits(tmp_path,name,expression):
    store = MacroStore(tmp_path/'m.db'); store.initialize()
    with pytest.raises(ValueError): store.save(1,name,expression)


def test_library_drop_conflict(monkeypatch):
    # Verify the actual dependency defect without depending on chance.
    values = iter([6,4,2])
    monkeypatch.setattr(rolldice.random,'randint',lambda *args: next(values))
    total, raw = rolldice.roll_dice('3d6X1')
    assert total == 6 and raw == '[4,2 ~~ 6]'
    with pytest.raises(ValueError): DiceService().roll('3d6X1')


def test_main_missing_config(tmp_path):
    env = {k:v for k,v in os.environ.items() if not k.startswith('DRAGONGEAR_')}
    result = subprocess.run([sys.executable,'-m','dragongear'],cwd=tmp_path,env=env,capture_output=True,text=True)
    assert result.returncode != 0 and 'Invalid configuration' in result.stderr
    assert list(tmp_path.iterdir()) == []


def test_main_explicit_startup(tmp_path,monkeypatch):
    from dragongear.__main__ import main
    from dragongear.discord.bot import DragonGearBot
    import logging
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv('DRAGONGEAR_TOKEN','test-placeholder')
    monkeypatch.setenv('DRAGONGEAR_PREFIX','local!')
    calls=[]
    monkeypatch.setattr(DragonGearBot,'run',lambda self, token, **kw: calls.append((self.config.prefix,token,kw)))
    logger = logging.getLogger('dragongear')
    handlers,level = list(logger.handlers),logger.level
    try:
        main()
        assert calls == [('local!','test-placeholder',{'log_handler':None})]
        added = [h for h in logger.handlers if h not in handlers]
        assert len(added)==1 and added[0].maxBytes==1_000_000 and added[0].backupCount==3
        assert 'test-placeholder' not in (tmp_path/'logs'/'dragongear.log').read_text()
    finally:
        logger.handlers[:] = handlers
        logger.setLevel(level)
