import builtins
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from sheets_fixtures import fixture, FakeTransport
from dragongear.sheets.client import SheetsClient, METADATA_FIELDS
from dragongear.sheets.config import SheetsConfig, load_credentials, SCOPE, TOKEN_URI
from dragongear.sheets.errors import SheetsError, Category
from dragongear.sheets.models import CellRange, Missing, RenderMode
from dragongear.sheets.reference import parse_reference, SpreadsheetReference
from dragongear.sheets.templates import inspect_workbook, TEMPLATES, classify
from dragongear.sheets.diagnostics import main, safe_title
from dragongear.sheets.transport import GoogleTransport, BoundedHttp, status_error, MAX_BYTES

REF=SpreadsheetReference('SYNTHETIC_ID')


@pytest.mark.parametrize('text',[' A-b_123 ', 'x', 'x'*256,
    'https://docs.google.com/spreadsheets/d/SYNTHETIC_ID',
    'https://docs.google.com/spreadsheets/d/SYNTHETIC_ID/view',
    'https://docs.google.com/spreadsheets/d/SYNTHETIC_ID/edit?usp=sharing#gid=42'])
def test_reference_positive(text):
    assert parse_reference(text).spreadsheet_id
    assert 'SYNTHETIC_ID' not in repr(REF)


@pytest.mark.parametrize('text',['',' ','x'*257,'http://docs.google.com/spreadsheets/d/id/edit',
    'https://docs.google.com.evil.test/spreadsheets/d/id/edit',
    'https://evil.test/spreadsheets/d/id/edit','https://u@docs.google.com/spreadsheets/d/id/edit',
    'https://docs.google.com:443/spreadsheets/d/id/edit','https://docs.google.com/spreadsheets/d/id/edit/extra',
    'https://docs.google.com/spreadsheets/d/e/published/edit',
    'https://docs.google.com/spreadsheets/d/id%2fextra/edit',
    'https://docs.google.com/spreadsheets/d/../edit','https://docs.google.com/document/d/id/edit',
    'https://drive.google.com/drive/folders/id','https://docs.google.com/spreadsheets/d/☃/edit',
    'https://docs.google.com/spreadsheets/d/id/','https://docs.google.com/\nspreadsheets/d/id/edit',
    '//docs.google.com/spreadsheets/d/id/edit',None])
def test_reference_negative(text):
    with pytest.raises(SheetsError) as e:parse_reference(text)
    assert e.value.category==Category.REFERENCE


@pytest.mark.parametrize('template',TEMPLATES)
@pytest.mark.parametrize('populated',[False,True])
def test_four_templates(template,populated):
    transport=fixture(template,populated)
    workbook,result=inspect_workbook(SheetsClient(transport),REF)
    assert result.status=='recognized' and result.template_id==template
    assert workbook.title=='Renamed synthetic workbook'
    assert len(transport.calls)==3
    assert transport.calls[0]==('metadata',dict(spreadsheetId='SYNTHETIC_ID',includeGridData=False,fields=METADATA_FIELDS))
    assert [c[1]['valueRenderOption'] for c in transport.calls[1:]]==['UNFORMATTED_VALUE','FORMULA']
    assert sum(sum(CellRange.parse(r).cells for r in c[1]['ranges']) for c in transport.calls[1:])<=512
    assert all(len(c[1].get('ranges',[]))<=16 for c in transport.calls)


def test_extra_hidden_tabs_title_ignored():
    t=fixture(); t.data['properties']['title']='SW5e DBZ title is irrelevant'
    t.data['sheets'].append({'properties':{'sheetId':100,'title':'Extra','hidden':True,'gridProperties':{'rowCount':1,'columnCount':1}}})
    assert inspect_workbook(SheetsClient(t),REF)[1].template_id=='dnd5e_v0_1'


def test_harmless_chart_tab_missing_grid_dimensions():
    t=fixture()
    t.data['sheets'].append({'properties':{'sheetId':300,'title':'Chart'}})
    assert inspect_workbook(SheetsClient(t),REF)[1].template_id=='dnd5e_v0_1'


@pytest.mark.parametrize('change',['tabs','heading','levels','partial','partial_formula','contradiction','empty'])
def test_fail_closed(change):
    t=fixture()
    if change=='tabs':t.data['sheets']=[x for x in t.data['sheets'] if x['properties']['title']!='Spell Book']
    if change=='heading':t.cells['Combat',22,11]=''
    if change=='levels':t.cells['Combat',24,11]=''
    if change=='partial':t.cells['Combat',36,11]='Pact Magic'
    if change=='partial_formula':t.formula_cells['Combat',23,16]='=1'
    if change=='contradiction':
        t.data['sheets'] += [{'properties':{'sheetId':90+i,'title':n,'gridProperties':{'rowCount':100,'columnCount':30}}} for i,n in enumerate(('Force and Tech Powers','ForceAndTechPowerReference'))]
    if change=='empty':t.cells={};t.formula_cells={}
    result=inspect_workbook(SheetsClient(t),REF)[1]
    assert result.status in ('unsupported','ambiguous') and result.template_id is None


@pytest.mark.parametrize('template',list(TEMPLATES)[1:])
def test_each_nonlegacy_anchor_required(template):
    t=fixture(template)
    if template=='dnd5e_v0_2':t.formula_cells['Combat',29,16]='not a formula'
    if template=='sw5e_v0_1_1':t.formula_cells['Combat',28,14]=0
    if template=='dbznd5e_v0_1':t.cells['OtherReference',2,6]=''
    assert inspect_workbook(SheetsClient(t),REF)[1].status=='unsupported'


@pytest.mark.parametrize('bad', [None,{}, {'properties':{'title':'x'}}, {'properties':{'title':'x'},'sheets':[]}])
def test_malformed_metadata(bad):
    with pytest.raises(SheetsError) as e:SheetsClient(FakeTransport(bad)).metadata(REF)
    assert e.value.category==Category.RESPONSE


def test_unrelated_workbook_no_probes():
    t=fixture(); t.data['sheets']=t.data['sheets'][:1]
    assert inspect_workbook(SheetsClient(t),REF)[1].status=='unsupported'
    assert len(t.calls)==1


@pytest.mark.parametrize('range_text',["'Combat'!A:A","'Combat'!A1:Z100","'Combat'!A2:A1","'Combat'!AAA99999999:A1",'A1:B2'])
def test_invalid_range_local(range_text):
    t=fixture()
    with pytest.raises(SheetsError):SheetsClient(t).ranges(REF,[range_text])
    assert not t.calls


def test_range_bounds_and_missing_cells():
    t=fixture(); t.cells={('Combat',1,1):True,('Combat',1,2):1.25,('Combat',1,3):'',('Combat',2,1):'=not executed'}
    c=SheetsClient(t);v=c.ranges(REF,["'Combat'!A1:D3"])[0]
    assert v.at(1,1) is True and v.at(1,2)==1.25 and v.at(1,3)==''
    assert v.at(3,4) is Missing.CELL and v.at(2,1)=='=not executed'
    assert CellRange.parse('Combat!A1:D3')==CellRange.parse("'Combat'!A1:D3")
    with pytest.raises(IndexError):v.at(4,4)
    for ranges in (["'Combat'!A1:B2","'Combat'!B2:C3"],["'Combat'!A1:A1"]*17,[]):
        with pytest.raises(SheetsError):c.ranges(REF,ranges)


@pytest.mark.parametrize('response',[{},None,{'valueRanges':[]},{'valueRanges':[{}]},
    {'valueRanges':[{'range':'Combat!A1:A1','majorDimension':'ROWS','values':[['x'*4097]]}]},
    {'valueRanges':[{'range':'Combat!A1:A1','majorDimension':'ROWS','values':[[float('inf')]]}]},
    {'valueRanges':[{'range':'Combat!A1:A1','majorDimension':'ROWS','values':[[{}]]}]},
    {'valueRanges':[{'range':'Combat!A1:A1','majorDimension':'ROWS','values':[[1,2]]}]}])
def test_malformed_range_response(response):
    t=fixture(); t.values=lambda **kwargs:response
    with pytest.raises(SheetsError) as e:SheetsClient(t).ranges(REF,["'Combat'!A1:A1"])
    assert e.value.category==Category.RESPONSE


def test_no_values_is_documented_blank():
    t=fixture();t.values=lambda **kwargs:{'valueRanges':[{'range':'Combat!A1:A1','majorDimension':'ROWS'}]}
    assert SheetsClient(t).ranges(REF,["'Combat'!A1:A1"])[0].at(1,1) is Missing.CELL


@pytest.mark.parametrize('category',list(Category))
def test_retry_bounds(category):
    t=fixture();t.metadata=Mock(side_effect=SheetsError(category));sleeps=[]
    with pytest.raises(SheetsError):SheetsClient(t,sleep=sleeps.append).metadata(REF)
    retry=category in (Category.TRANSIENT,Category.NETWORK)
    assert t.metadata.call_count==(3 if retry else 1)
    assert sleeps==([.25,.5] if retry else [])


@pytest.mark.parametrize('status,category',[(401,Category.AUTH),(403,Category.ACCESS),(404,Category.ACCESS),(429,Category.TRANSIENT),(503,Category.TRANSIENT),(400,Category.API)])
def test_status_mapping(status,category):assert status_error(status).category==category


def test_config_missing_unreadable_bad_type(tmp_path):
    with pytest.raises(SheetsError):SheetsConfig.from_env({})
    for content in ('not json','[]','{"type":"authorized_user"}','{"type":"service_account"}'):
        path=tmp_path/'fake.json';path.write_text(content);path.chmod(0o600)
        with pytest.raises(SheetsError):SheetsConfig(path).load_info()
    with pytest.raises(SheetsError):SheetsConfig(tmp_path/'missing').load_info()


def fake_info():
    return dict(type='service_account',client_email='synthetic@example.invalid',private_key='NOT A REAL KEY',token_uri=TOKEN_URI)


def test_credentials_exact_scope_and_lazy(tmp_path,monkeypatch):
    path=tmp_path/'fake.json';path.write_text(json.dumps(fake_info()));path.chmod(0o600)
    config=SheetsConfig(path)
    from google.oauth2.service_account import Credentials
    build=Mock(return_value='stub credentials')
    monkeypatch.setattr(Credentials,'from_service_account_info',build)
    assert load_credentials(config)=='stub credentials'
    assert build.call_args.kwargs=={'scopes':[SCOPE]}
    assert str(path) not in repr(config)
    with pytest.raises(SheetsError):
        path.write_text(json.dumps({**fake_info(),'token_uri':'https://evil.invalid'}));config.load_info()
    transport=GoogleTransport(config)
    assert transport._service is None


def test_wrong_key_rejected_without_network(tmp_path):
    path=tmp_path/'fake.json';path.write_text(json.dumps(fake_info()));path.chmod(0o600)
    with pytest.raises(SheetsError) as e:load_credentials(SheetsConfig(path))
    assert e.value.category==Category.CREDENTIALS
    assert 'NOT A REAL KEY' not in str(e.value)


def test_optional_dependency_error(monkeypatch):
    original=builtins.__import__
    def no_google(name,*args,**kwargs):
        if name.startswith('googleapiclient'):raise ImportError('synthetic dependency absence')
        return original(name,*args,**kwargs)
    monkeypatch.setattr(builtins,'__import__',no_google)
    with pytest.raises(SheetsError) as e:GoogleTransport().metadata()
    assert e.value.category==Category.DEPENDENCY and '[sheets]' in str(e.value)


@pytest.mark.parametrize('template',TEMPLATES)
def test_cli_recognized(template,capsys):
    t=fixture(template);t.data['properties']['title']='\x1b[31mSynthetic\nTitle\u202e'
    assert main(['sheets','inspect','SYNTHETIC_ID'],client_factory=lambda:SheetsClient(t))==0
    output=capsys.readouterr().out
    assert template in output and 'Read-only' in output and 'Character import: Not implemented' in output
    assert '\x1b' not in output and '\u202e' not in output and 'SYNTHETIC_ID' not in output
    assert t.closed


@pytest.mark.parametrize('category',list(Category))
def test_cli_errors(category,capsys):
    t=fixture();t.metadata=Mock(side_effect=SheetsError(category))
    assert main(['sheets','inspect','SYNTHETIC_ID'],client_factory=lambda:SheetsClient(t,sleep=lambda _:None))==SheetsError(category).exit_code
    assert 'SYNTHETIC_ID' not in capsys.readouterr().err


def test_cli_unsupported_and_invalid(capsys):
    t=fixture();t.cells={};t.formula_cells={}
    assert main(['sheets','inspect','SYNTHETIC_ID'],client_factory=lambda:SheetsClient(t))==5
    assert main(['sheets','inspect','https://evil.invalid/secret'])==2
    assert 'evil' not in capsys.readouterr().err
    with pytest.raises(SystemExit) as e:main(['unknown-secret-value'])
    assert e.value.code==2 and 'unknown-secret' not in capsys.readouterr().err


def test_programming_error_not_template_failure():
    t=fixture();t.metadata=Mock(side_effect=RuntimeError('synthetic bug'))
    with pytest.raises(RuntimeError):main(['sheets','inspect','SYNTHETIC_ID'],client_factory=lambda:SheetsClient(t))


def test_cli_fresh_process_no_discord_sqlite_or_auth(tmp_path):
    code='''import sys,socket,sqlite3,builtins
def fail(*a,**kw):raise AssertionError('Forbidden side effect')
socket.socket.connect=fail
sqlite3.connect=fail
original=builtins.__import__
def guarded(name,*a,**kw):
    if name.startswith(('discord','google','requests')):raise AssertionError('Forbidden import')
    return original(name,*a,**kw)
builtins.__import__=guarded
from dragongear.__main__ import main
main(['sheets','--help'])
'''
    env={k:v for k,v in os.environ.items() if not k.startswith('DRAGONGEAR_')}
    result=subprocess.run([sys.executable,'-c',code],cwd=tmp_path,env=env,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    assert list(tmp_path.iterdir())==[]


# Phase 1B-R: expected structures below originate in sanitized fixture data,
# independently of the detector's label maps and predicate implementations.
PROFILES=tuple(TEMPLATES)


def outcome(transport):
    return inspect_workbook(SheetsClient(transport),REF)[1]


def put(transport,address,value,raw=None):
    transport.cells[address]=value
    transport.formula_cells[address]=value if raw is None else raw


def tab(transport,name):
    if not any(s['properties']['title']==name for s in transport.data['sheets']):
        transport.data['sheets'].append({'properties':{'sheetId':100+len(transport.data['sheets']),
            'title':name,'gridProperties':{'rowCount':100,'columnCount':30}}})


LITERAL_GATES=tuple((name,address,value) for name in PROFILES
    for address,value in fixture(name).cells.items()
    if isinstance(value,str) and fixture(name).formula_cells[address]==value
    and not (name=='sw5e_v0_1_1' and address in (('Combat',6,13),('Combat',28,13))))
FORMULA_GATES=tuple((name,address) for name in PROFILES
    for address,raw in fixture(name).formula_cells.items()
    if isinstance(raw,str) and raw.startswith('=') and fixture(name).cells[address]!=raw
    and not (name=='sw5e_v0_1_1' and address==('Combat',23,16)))
CHECKBOX_GATES=tuple((name,address) for name in PROFILES if name.startswith('dnd5e')
    for address,value in fixture(name).cells.items() if type(value) is bool
    and fixture(name).formula_cells[address] is value)
STATIC_GATES=tuple(address for address,value in fixture('dbznd5e_v0_1').cells.items()
                   if address[0]=='OtherReference' and type(value) is int)


@pytest.mark.parametrize('role,name,populated',[
    ('legacy-populated','dnd5e_v0_1',True),('upgraded-blank','dnd5e_v0_2',False),
    ('sw-populated','sw5e_v0_1_1',True),('sw-blank','sw5e_v0_1_1',False),
    ('stranger-worlds-blank','dbznd5e_v0_1',False)])
def test_five_reconciled_reference_analogs(role,name,populated):
    t=fixture(name,populated);t.data['properties']['title']='Invented '+role
    assert outcome(t).template_id==name


@pytest.mark.parametrize('name,address,text',LITERAL_GATES)
@pytest.mark.parametrize('corruption',['missing','wrong-address','formula-result'])
def test_every_literal_gate(name,address,text,corruption):
    t=fixture(name)
    if corruption=='formula-result':put(t,address,text,'="'+text+'"')
    else:
        put(t,address,'')
        if corruption=='wrong-address':put(t,(address[0],address[1],address[2]+1),text)
    assert outcome(t).status in ('unsupported','ambiguous')


@pytest.mark.parametrize('name,address',CHECKBOX_GATES)
@pytest.mark.parametrize('replacement',[None,0,'FALSE'])
def test_every_physical_checkbox_gate(name,address,replacement):
    t=fixture(name);put(t,address,replacement)
    assert outcome(t).status=='unsupported'


@pytest.mark.parametrize('name',['dnd5e_v0_1','dnd5e_v0_2'])
@pytest.mark.parametrize('state',[False,True])
def test_checkbox_state_not_capacity_or_usage(name,state):
    t=fixture(name)
    for profile,address in CHECKBOX_GATES:
        if profile==name:put(t,address,state)
    assert outcome(t).template_id==name


@pytest.mark.parametrize('name,address',FORMULA_GATES)
@pytest.mark.parametrize('corruption',['missing','static','wrong-token','quoted-token','literal'])
def test_every_formula_anchor(name,address,corruption):
    import re
    t=fixture(name);raw=t.formula_cells[address]
    if corruption=='missing':t.formula_cells[address]=''
    if corruption=='static':put(t,address,0)
    if corruption=='wrong-token':t.formula_cells[address]=re.sub(r'\b[A-Za-z_][A-Za-z0-9_]*\b',lambda m:'Fake'+m[0],raw)
    if corruption=='quoted-token':t.formula_cells[address]='="'+raw[1:].replace('"','""')+'"'
    if corruption=='literal':put(t,address,raw)
    assert outcome(t).status in ('unsupported','ambiguous')


@pytest.mark.parametrize('address',STATIC_GATES)
@pytest.mark.parametrize('corruption',['missing','bool','numeric-string','float','out-of-range'])
def test_every_dbz_integer_table_gate(address,corruption):
    t=fixture('dbznd5e_v0_1');v=t.cells[address]
    replacement={'missing':None,'bool':False,'numeric-string':str(v),'float':float(v),'out-of-range':-1}[corruption]
    put(t,address,replacement)
    assert outcome(t).status=='unsupported'


@pytest.mark.parametrize('address',STATIC_GATES)
def test_static_table_integer_results_do_not_require_particular_formula(address):
    t=fixture('dbznd5e_v0_1');t.formula_cells[address]='=SYNTHETIC_STATIC_INTEGER()'
    assert outcome(t).template_id=='dbznd5e_v0_1'


@pytest.mark.parametrize('name',PROFILES)
@pytest.mark.parametrize('missing',['Portrait','Creation','Sheet','Features','Combat','Inventory'])
def test_each_common_tab_required_before_probes(name,missing):
    t=fixture(name);t.data['sheets']=[s for s in t.data['sheets'] if s['properties']['title']!=missing]
    assert outcome(t).status=='unsupported' and len(t.calls)==1


@pytest.mark.parametrize('name,missing',[(name,tab_name) for name in PROFILES
    for tab_name in (('Force and Tech Powers','ForceAndTechPowerReference') if name=='sw5e_v0_1_1'
                     else ('Spell Book','SpellListReference'))]+[('dbznd5e_v0_1','OtherReference')])
def test_each_casting_reference_tab_gate(name,missing):
    t=fixture(name);t.data['sheets']=[s for s in t.data['sheets'] if s['properties']['title']!=missing]
    assert outcome(t).status=='unsupported'


LEGACY_RESERVED=tuple(('Combat',row,16) for row in (*range(23,32),37))+tuple(
    ('Creation',r,c) for r in range(5,10) for c in range(8,11))


@pytest.mark.parametrize('address',LEGACY_RESERVED)
@pytest.mark.parametrize('value',[False,0,'unrelated note'])
def test_nonblank_reserved_cells_block_legacy(address,value):
    t=fixture();put(t,address,value)
    assert outcome(t).status=='unsupported'


@pytest.mark.parametrize('address',LEGACY_RESERVED)
@pytest.mark.parametrize('value',[None,''])
def test_explicit_blank_and_ragged_legacy_cells(address,value):
    t=fixture();put(t,address,value)
    assert outcome(t).template_id=='dnd5e_v0_1'


UPGRADE_SINGLE_GROUPS=tuple(address for profile,address in FORMULA_GATES if profile=='dnd5e_v0_2')+tuple(
    address for name,address,text in LITERAL_GATES if name=='dnd5e_v0_2' and address[0]=='Creation')


@pytest.mark.parametrize('address',UPGRADE_SINGLE_GROUPS)
def test_partial_upgrade_one_group_at_a_time_never_legacy(address):
    t=fixture();new=fixture('dnd5e_v0_2')
    put(t,address,new.cells[address],new.formula_cells[address])
    assert outcome(t).status=='unsupported'


@pytest.mark.parametrize('family',['sw5e_v0_1_1','dbznd5e_v0_1'])
@pytest.mark.parametrize('address',[('Combat',23,16),('Combat',36,11),('Combat',37,16),
    ('Creation',5,8),('Creation',5,9),('Creation',5,10),('Creation',7,8),('Creation',7,9),('Creation',7,10)])
def test_v02_specific_markers_conflict_with_other_families(family,address):
    t=fixture(family);new=fixture('dnd5e_v0_2')
    put(t,address,new.cells[address],new.formula_cells[address])
    assert outcome(t).status=='ambiguous'


@pytest.mark.parametrize('heading_address,heading',[(('Combat',5,11),'Forcecasting'),(('Combat',27,11),'Techcasting')])
@pytest.mark.parametrize('name',['dnd5e_v0_1','dnd5e_v0_2','dbznd5e_v0_1'])
def test_sw_headings_conflict_with_dnd_family(name,heading_address,heading):
    t=fixture(name);put(t,heading_address,heading)
    assert outcome(t).status=='ambiguous'


@pytest.mark.parametrize('address,label',[(('Combat',22,11),'Spell Points'),(('Combat',27,11),'Arts'),
                                        (('Combat',31,2),'Battle Points:'),(('Combat',32,2),'Power Level:')])
def test_dbz_exact_signals_conflict_with_sw(address,label):
    t=fixture('sw5e_v0_1_1');put(t,address,label)
    assert outcome(t).status=='ambiguous'


@pytest.mark.parametrize('name',['dnd5e_v0_1','dnd5e_v0_2','sw5e_v0_1_1'])
def test_common_reference_cost_table_not_a_dbz_signature(name):
    t=fixture(name);tab(t,'OtherReference');dbz=fixture('dbznd5e_v0_1')
    for address,value in dbz.cells.items():
        if address[0]=='OtherReference':put(t,address,value,dbz.formula_cells[address])
    assert outcome(t).template_id==name


@pytest.mark.parametrize('current,maximum',[(0,0),(3,8),(999,1),(-1,100)])
def test_dbz_current_max_bp_values_not_identity(current,maximum):
    t=fixture('dbznd5e_v0_1');put(t,('Combat',31,4),current);put(t,('Combat',31,5),maximum)
    assert outcome(t).template_id=='dbznd5e_v0_1'


@pytest.mark.parametrize('force,tech,current',[(0,0,0),(0,0,23),(13,19,7)])
def test_sw_zero_and_populated_pools_not_identity(force,tech,current):
    t=fixture('sw5e_v0_1_1');t.cells['Combat',6,14]=force;t.cells['Combat',28,14]=tech
    put(t,('Combat',6,12),current);put(t,('Combat',28,12),current)
    assert outcome(t).template_id=='sw5e_v0_1_1'


@pytest.mark.parametrize('separator',[None,'','/',':'])
def test_sw_pool_separator_not_an_identity_gate(separator):
    t=fixture('sw5e_v0_1_1');put(t,('Combat',6,13),separator);put(t,('Combat',28,13),separator)
    assert outcome(t).template_id=='sw5e_v0_1_1'


@pytest.mark.parametrize('formula',['=FakeMulticlassSpellLvl+0','=MulticlassSpellLvlSuffix+0',
    '=Other.MulticlassSpellLvl+0','=Other!MulticlassSpellLvl+0',
    '="MulticlassSpellLvl"','=IF("escaped ""MulticlassSpellLvl""",0,0)',
    '=MulticlassSpellLvl()+0','=MulticlassSpellLvlé+0','=éMulticlassSpellLvl+0'])
def test_complete_unquoted_named_tokens_required(formula):
    t=fixture('dnd5e_v0_2');t.formula_cells['Combat',23,16]=formula
    assert outcome(t).status=='unsupported'


@pytest.mark.parametrize('address,formula',[
    (('Creation',6,10),'=Other!H6+I6'),(('Creation',6,10),"='Other' ! $H$6+I6"),
    (('Creation',6,10),'=H60+I6'),(('Creation',6,10),'=SomeH6+I6'),
    (('Creation',6,10),'=H6é+I6'),(('Creation',6,10),'=éH6+I6'),
    (('Creation',8,8),'=Other! INDIRECT(I9)'),
    (('Creation',8,8),'=INDIRECT(Other!I9)'),(('Creation',8,9),'=IF(IsWarlock,I90,0)'),
    (('Creation',8,10),'=IF(IsWarlock,Other!H8,0)'),
    (('Creation',9,9),'=IF(IsWarlock,ClassA&"FakeClassALvl"&"ClassBLvl",0)'),
    (('Creation',9,8),'=ClassA&ClassB&"Other"')])
def test_local_and_quoted_selector_anchor_boundaries(address,formula):
    t=fixture('dnd5e_v0_2');t.formula_cells[address]=formula
    assert outcome(t).status=='unsupported'


@pytest.mark.parametrize('address,formula',[
    (('Combat',32,4),'=Other!G6+Sheet!C5+E31'),
    (('Combat',32,4),'=G6+Other!C5+E31'),(('Combat',32,4),'=G6+Sheet!C50+E31'),
    (('Combat',32,4),'=G6+Sheet!C5+Other!E31'),
    (('Combat',22,12),'=SUM(F2:G11)'),
    (('Combat',22,12),'=SUM(OtherReference!F2:G110)'),
    (('Combat',23,14),'=SpellcasterLevel+SUM(OtherReference!F14:H330)'),
    (('Combat',23,14),'=FakeSpellcasterLevel+SUM(OtherReference!F14:H33)'),
    (('Combat',28,15),'=Other!N28')])
def test_dbz_local_and_qualified_range_boundaries(address,formula):
    t=fixture('dbznd5e_v0_1');t.formula_cells[address]=formula
    assert outcome(t).status=='unsupported'


@pytest.mark.parametrize('name',PROFILES)
def test_case_spacing_absolute_and_quoted_sheet_references(name):
    import re
    t=fixture(name)
    for address,raw in list(t.formula_cells.items()):
        if isinstance(raw,str) and raw.startswith('='):
            raw=re.sub(r'\b(Sheet|OtherReference)!',lambda m:"'"+m[1]+"' ! ",raw)
            raw=re.sub(r'\b([A-Z]{1,3})([1-9][0-9]*)\b',r'$\1$\2',raw)
            t.formula_cells[address]=raw.lower()
    assert outcome(t).template_id==name


def test_exact_reconciled_probe_plan_and_budget():
    t=fixture('dbznd5e_v0_1');assert outcome(t).template_id=='dbznd5e_v0_1'
    expected=["'Combat'!B31:E32","'Combat'!K5:O9","'Combat'!K22:P31","'Combat'!K36:P37",
              "'Creation'!H5:J9","'Creation'!A3:A9","'OtherReference'!F1:H33"]
    assert len(t.calls)==3
    assert [c[1]['ranges'] for c in t.calls[1:]]==[expected,expected]
    assert sum(CellRange.parse(r).cells for r in expected)==226
    assert sum(sum(CellRange.parse(r).cells for r in c[1]['ranges']) for c in t.calls[1:])==452


def test_no_otherreference_plan_127_cells_per_mode():
    t=fixture();assert outcome(t).template_id=='dnd5e_v0_1'
    assert all(len(c[1]['ranges'])==6 for c in t.calls[1:])
    assert sum(CellRange.parse(r).cells for r in t.calls[1][1]['ranges'])==127


@pytest.mark.parametrize('name',PROFILES)
@pytest.mark.parametrize('sheet,rows,cols,affected',[
    ('Combat',31,30,('dnd5e_v0_1','dnd5e_v0_2','dbznd5e_v0_1')),
    ('Creation',9,7,('dnd5e_v0_1','dnd5e_v0_2')),
    ('OtherReference',20,8,('dbznd5e_v0_1',))])
def test_small_known_grids_skip_probes_and_fail_only_affected_profiles(name,sheet,rows,cols,affected):
    t=fixture(name)
    for s in t.data['sheets']:
        if s['properties']['title']==sheet:s['properties']['gridProperties']={'rowCount':rows,'columnCount':cols}
    result=outcome(t)
    assert result.status==('unsupported' if name in affected else 'recognized')
    for _,kwargs in t.calls[1:]:
        for text in kwargs['ranges']:
            b=CellRange.parse(text)
            if b.sheet==sheet:assert b.end_row<=rows and b.end_column<=cols


def test_unknown_dimensions_allow_probes_and_no_probe_range_is_not_blank():
    t=fixture()
    for s in t.data['sheets']:s['properties'].pop('gridProperties')
    assert outcome(t).template_id=='dnd5e_v0_1'
    t=fixture()
    for s in t.data['sheets']:s['properties']['gridProperties']={'rowCount':1,'columnCount':1}
    assert outcome(t).status=='unsupported' and len(t.calls)==1


NAMED_ANCHORS=tuple((('Combat',r,16),'MulticlassSpellLvl') for r in range(23,32))+(
    (('Combat',36,11),'IsWarlock'),(('Combat',36,11),'WarlockSlotLvl'),(('Combat',37,16),'WarlockSlots'),
    (('Creation',6,8),'ClassA'),(('Creation',6,8),'ClassALvl'),
    (('Creation',6,9),'ClassB'),(('Creation',6,9),'ClassBLvl'),
    (('Creation',8,9),'IsWarlock'),(('Creation',8,10),'IsWarlock'),
    (('Creation',9,8),'ClassA'),(('Creation',9,8),'ClassB'),
    (('Creation',9,9),'IsWarlock'),(('Creation',9,9),'ClassA'))


@pytest.mark.parametrize('address,token',NAMED_ANCHORS)
def test_each_required_named_reference_individually(address,token):
    import re
    t=fixture('dnd5e_v0_2')
    t.formula_cells[address]=re.sub(r'\b'+token+r'\b','WrongNamedReference',t.formula_cells[address])
    assert outcome(t).status=='unsupported'


@pytest.mark.parametrize('address,label',[(('Combat',31,2),'Battle Points'),(('Combat',32,2),'Power Level'),
                                        (('Combat',31,15),'Art Die.'), (('Combat',26,15),'Max SP Adjust.')])
def test_dbz_label_punctuation_is_significant(address,label):
    t=fixture('dbznd5e_v0_1');put(t,address,label)
    assert outcome(t).status=='unsupported'


@pytest.mark.parametrize('heading,recognized',[('Pact Magic Spell Slots - N/A',True),
    ('  PACT   MAGIC SPELL SLOTS - Slot Level: synthetic ',True),('Pact Magic Spell Slots - ',False),
    ('Pact Magic',False)])
def test_dynamic_pact_heading_prefix_and_suffix(heading,recognized):
    t=fixture('dnd5e_v0_2');t.cells['Combat',36,11]=heading
    assert (outcome(t).status=='recognized') is recognized


def test_table_costs_and_maximums_not_exact_version_fingerprint():
    t=fixture('dbznd5e_v0_1')
    for row in range(2,12):put(t,('OtherReference',row,7),101)
    for row in range(14,34):
        put(t,('OtherReference',row,7),202);put(t,('OtherReference',row,8),9)
    assert outcome(t).template_id=='dbznd5e_v0_1'


def test_sw_generic_lookup_formulas_do_not_signal_partial_dnd_upgrade():
    t=fixture('sw5e_v0_1_1')
    put(t,('Combat',36,11),'Synthetic result','=INDEX(AnotherPowerLookup,A1)')
    put(t,('Combat',37,16),0,'=COUNTIF(PowerNames,"Synthetic")')
    assert outcome(t).template_id=='sw5e_v0_1_1'


def test_escaped_quoted_warlock_search_is_separate_from_named_tokens():
    t=fixture('dnd5e_v0_2')
    t.formula_cells['Creation',9,8]='=ClassA&ClassB&"escaped ""Warlock"" search"'
    assert outcome(t).template_id=='dnd5e_v0_2'


def test_metadata_only_positive_family_conflict_still_skips_probes():
    t=fixture()
    for name in ('Force and Tech Powers','ForceAndTechPowerReference'):tab(t,name)
    t.data['sheets']=[s for s in t.data['sheets'] if s['properties']['title']!='Portrait']
    assert outcome(t).status=='ambiguous' and len(t.calls)==1
