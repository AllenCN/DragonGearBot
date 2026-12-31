import builtins
import dataclasses
from datetime import datetime, timezone, timedelta
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import Mock
import pytest
from character_fixtures import character_fixture
from dragongear.characters.models import (Availability, CharacterDataError, DndResources,
    IssueCode, Progression, Readiness, Severity, SwResources, Template, Tier)
from dragongear.characters.service import preview_workbook
from dragongear.characters.formatting import render_preview, OUTPUT_LIMIT
from dragongear.characters.validation import Reader
from dragongear.sheets.client import SheetsClient
from dragongear.sheets.errors import SheetsError, Category
from dragongear.sheets.models import CellRange, RangeValues
from dragongear.sheets.reference import SpreadsheetReference
from dragongear.sheets.diagnostics import main

REFERENCE=SpreadsheetReference('CA_SYNTHETIC_REFERENCE')
TIME=datetime(2026,1,2,3,4,5,tzinfo=timezone.utc)
PROFILES=tuple(t.value for t in Template)


def preview(t):return preview_workbook(SheetsClient(t),REFERENCE,clock=lambda:TIME).character


@pytest.mark.parametrize('template',PROFILES)
@pytest.mark.parametrize('populated',[False,True])
def test_profiles_and_transient_readiness(template,populated):
    p=preview(character_fixture(template,populated))
    assert p.template.value==template and p.extracted_at==TIME
    assert p.readiness is (Readiness.READY if populated else Readiness.INCOMPLETE)
    assert len(p.abilities)==6 and len(p.skills)==(19 if populated else 18)
    assert p.name==('Mira "星" (Test)' if populated else None)
    assert 'PLAYER' not in repr(p) and 'CA_SYNTHETIC' not in repr(p)
    assert not hasattr(p,'ranges') and not hasattr(p,'formulas')
    with pytest.raises(dataclasses.FrozenInstanceError):p.name='changed'


@pytest.mark.parametrize('role,template,populated',[
    ('legacy-populated','dnd5e_v0_1',True),('upgraded-blank','dnd5e_v0_2',False),
    ('sw-populated','sw5e_v0_1_1',True),('sw-blank','sw5e_v0_1_1',False),('dbz-blank','dbznd5e_v0_1',False)])
def test_five_independent_analogs(role,template,populated):
    t=character_fixture(template,populated);t.data['properties']['title']='Invented '+role
    p=preview(t);assert p.template.value==template
    assert p.name is not None if populated else p.name is None


@pytest.mark.parametrize('template',PROFILES)
def test_effective_not_base_and_no_double_adjustment(template):
    p=preview(character_fixture(template))
    for i,ability in enumerate(p.abilities):
        assert (ability.base_score,ability.base_modifier)==(11+i,i-1)
        assert (ability.effective_score,ability.effective_modifier,ability.save_bonus)==(17+i,7+i,27+i)
        assert ability.save_proficient is bool(i%2)
    assert p.skills[0].total==35 and p.skills[0].tier is Tier.NONE
    assert p.skills[1].tier is Tier.HALF and p.skills[2].tier is Tier.PROFICIENT and p.skills[3].tier is Tier.EXPERT
    assert (p.combat.initiative,p.combat.armor_class,p.combat.walking_speed,p.combat.inspiration)==(6,18,35,False)
    assert (p.combat.health.temporary,p.combat.health.current,p.combat.health.maximum,p.combat.health.maximum_adjustment)==(2,23,31,9)
    assert p.passives[0].name=='Quiet Scan' and p.passives[1].value==0


def test_multiclass_and_shared_gestalt():
    p=preview(character_fixture(multiclass=True));assert p.progression is Progression.MULTI
    assert [c.level for c in p.classes]==[4,3] and p.level==7
    t=character_fixture(multiclass=True);t.cells['Creation',10,7]=2
    p=preview(t);assert p.level==7 and p.classes[1].level==2
    assert any(i.code is IssueCode.CLASS_SUM for i in p.issues) and p.readiness is Readiness.READY
    p=preview(character_fixture('sw5e_v0_1_1'));assert p.progression is Progression.GESTALT and p.level==7
    assert len(p.classes)==2 and all(c.level is None and c.shared_level for c in p.classes)
    assert {s.name for s in p.skills}>={'Technology','Lore','Piloting'}


@pytest.mark.parametrize('missing',[('Sheet',2,3),('Creation',3,2),('Creation',10,4)])
def test_incomplete_identity_no_fallback(missing):
    t=character_fixture();t.cells[missing]=None;p=preview(t)
    assert p.readiness is Readiness.INCOMPLETE
    if missing==('Creation',3,2):assert not p.classes
    assert 'PLAYER SENTINEL' not in render_preview(p) and 'DISPLAY CLASS' not in render_preview(p)


def test_additional_class_without_primary_is_incomplete():
    t=character_fixture(multiclass=True);t.cells['Creation',3,2]=None
    p=preview(t);assert p.readiness is Readiness.INCOMPLETE and len(p.classes)==1 and not p.classes[0].primary


@pytest.mark.parametrize('value',[0,-1,True,'7',1.5])
def test_named_class_malformed_level_fails(value):
    t=character_fixture();t.cells['Creation',10,4]=value
    with pytest.raises(CharacterDataError):preview(t)


COMMON_HEADERS=tuple(character_fixture().extraction_headers)


@pytest.mark.parametrize('address',COMMON_HEADERS)
def test_every_required_extraction_header(address):
    t=character_fixture();t.cells[address]='wrong header'
    # Some class-layout labels overlap detector probes; corrupt them only after
    # recognition, exercising nontransactional drift rather than reclassification.
    original=t.values
    def values(**kwargs):
        if len(t.calls)<3 and address[0]=='Creation':
            old=t.cells[address];t.cells[address]=t.formula_cells[address]
            result=original(**kwargs);t.cells[address]=old;return result
        return original(**kwargs)
    t.values=values
    with pytest.raises(CharacterDataError) as e:preview(t)
    assert e.value.category=='invalid_character_data'


CORE_INTEGERS=(('Sheet',5,3),('Sheet',2,9),('Combat',1,7),('Combat',1,10))+tuple(
    ('Combat',row,col) for row in range(17,23) for col in (7,9,10))+tuple(('Combat',row,10) for row in range(25,43))
CORE_FINITE=(('Combat',1,8),('Combat',6,6),('Combat',6,7),('Combat',6,9))


@pytest.mark.parametrize('address',CORE_INTEGERS+CORE_FINITE)
@pytest.mark.parametrize('value',[None,False,'3','#REF!'])
def test_required_numeric_data_never_fabricated(address,value):
    t=character_fixture();t.cells[address]=value
    with pytest.raises(CharacterDataError):preview(t)


@pytest.mark.parametrize('address',CORE_INTEGERS)
def test_fractional_integral_fields_fail(address):
    t=character_fixture();t.cells[address]=2.5
    with pytest.raises(CharacterDataError):preview(t)


@pytest.mark.parametrize('value',[float('nan'),float('inf'),True,'3'])
def test_pure_scalar_validation(value):
    r=Reader((RangeValues(CellRange.parse("'Sheet'!A1:A1"),((value,),)),))
    with pytest.raises(CharacterDataError):r.number(('Sheet',1,1),required=True)


def test_integer_float_and_reported_fractional_health():
    t=character_fixture();t.cells['Sheet',5,3]=7.0;t.cells['Combat',1,10]=18.0
    t.cells['Combat',6,7]=23.75;t.cells['Combat',1,8]=35.5
    p=preview(t);assert type(p.level) is int and p.combat.health.current==23.75 and p.combat.walking_speed==35.5


@pytest.mark.parametrize('address',[('Sheet',14,3),('Sheet',14,5),('Sheet',14,7),('Sheet',20,3),('Sheet',20,5),('Sheet',20,7),('Combat',1,9)])
def test_required_booleans_not_numeric(address):
    t=character_fixture();t.cells[address]=0
    with pytest.raises(CharacterDataError):preview(t)


def test_optional_metadata_unavailable_not_zero():
    t=character_fixture()
    for address in [('Sheet',11,2),('Sheet',11,3),('Sheet',5,5),('Sheet',5,8),('Sheet',4,3),('Creation',4,2)]:t.cells[address]=None
    p=preview(t);assert p.readiness is Readiness.READY and p.abilities[0].base_score is None and p.abilities[0].effective_score==17
    assert p.experience is None and p.size is None and p.classes[0].subclass is None


@pytest.mark.parametrize('row',range(25,43))
@pytest.mark.parametrize('column,value',[(6,''),(7,'INVALID'),(8,'Unknown')])
def test_every_standard_skill_identity_and_tier(row,column,value):
    t=character_fixture();t.cells['Combat',row,column]=value
    with pytest.raises(CharacterDataError):preview(t)


def test_nine_custom_rows_and_duplicate_ambiguity():
    t=character_fixture()
    for row in range(43,52):
        for col,value in [(6,'Custom '+str(row)),(7,'wis'),(8,'half'),(10,row)]:t.cells['Combat',row,col]=value
    p=preview(t);assert len(p.skills)==27 and p.skills[-1].total==51
    t.cells['Combat',51,6]='  CUSTOM 43 '
    with pytest.raises(CharacterDataError) as e:preview(t)
    assert e.value.issues[0].code is IssueCode.DUPLICATE


@pytest.mark.parametrize('duplicate_row',[26,43,44])
def test_standard_custom_duplicate_names(duplicate_row):
    t=character_fixture();t.cells['Combat',duplicate_row,6]=' acrobatics '
    if duplicate_row>42:
        t.cells['Combat',duplicate_row,7]='STR';t.cells['Combat',duplicate_row,8]='';t.cells['Combat',duplicate_row,10]=1
    with pytest.raises(CharacterDataError):preview(t)


def test_partial_custom_rows_omit_with_issue_not_fake_total():
    t=character_fixture();t.cells['Combat',44,6]='Unfinished skill';t.cells['Combat',44,10]=0
    p=preview(t);assert len(p.skills)==19 and any(i.code is IssueCode.CUSTOM for i in p.issues)
    assert all(s.name!='Unfinished skill' for s in p.skills)


def test_legacy_capacity_never_inferred_and_generic_other_not_pact():
    t=character_fixture();t.cells['Combat',23,12]=True;t.formula_cells['Combat',23,12]=True
    p=preview(t);s=p.resources.regular[0]
    assert s.capacity is None and s.remaining is None and s.expended is None and s.marked_expended==1
    assert s.availability is Availability.UNKNOWN and not p.resources.pact_supported and p.resources.pact is None


@pytest.mark.parametrize('capacity',range(5))
def test_regular_first_n_checked_is_expended(capacity):
    t=character_fixture('dnd5e_v0_2');t.cells['Combat',23,16]=capacity
    states=(True,False,True,True)
    for col,value in enumerate(states,12):t.cells['Combat',23,col]=value;t.formula_cells['Combat',23,col]=value
    s=preview(t).resources.regular[0]
    assert s.capacity==capacity and s.expended==sum(states[:capacity]) and s.remaining==capacity-s.expended


@pytest.mark.parametrize('capacity',range(6))
def test_pact_first_n_and_zero_pool(capacity):
    t=character_fixture('dnd5e_v0_2');t.cells['Combat',37,16]=capacity;t.cells['Creation',8,9]=3 if capacity else 'N/A'
    states=(True,False,True,False,True)
    for col,value in enumerate(states,11):t.cells['Combat',37,col]=value;t.formula_cells['Combat',37,col]=value
    s=preview(t).resources.pact
    assert s.capacity==capacity and s.expended==sum(states[:capacity]) and s.remaining==capacity-s.expended


@pytest.mark.parametrize('row,count',list(zip(range(23,32),(4,3,3,3,3,2,2,1,1)))+[(37,5)])
@pytest.mark.parametrize('bad',['missing','negative','too-big','fraction','boolean','numeric-text'])
def test_invalid_capacity_optional_not_core_failure(row,count,bad):
    t=character_fixture('dnd5e_v0_2');t.cells['Combat',row,16]={'missing':None,'negative':-1,'too-big':count+1,'fraction':.5,'boolean':False,'numeric-text':'2'}[bad]
    p=preview(t);s=p.resources.pact if row==37 else p.resources.regular[row-23]
    assert p.readiness is Readiness.READY and s.availability is Availability.UNAVAILABLE and s.remaining is None


@pytest.mark.parametrize('slot_level',[None,0,6,2.5,False,'3','#N/A'])
def test_invalid_positive_pact_level_unavailable(slot_level):
    t=character_fixture('dnd5e_v0_2');t.cells['Creation',8,9]=slot_level
    p=preview(t);assert p.resources.pact.availability is Availability.UNAVAILABLE


def test_resources_no_double_adjustment_and_bp_orientation():
    p=preview(character_fixture('sw5e_v0_1_1'))
    assert p.resources.force.current==5 and p.resources.force.maximum==13 and p.resources.force.maximum_adjustment==4
    assert p.resources.tech.current==6 and p.resources.tech.maximum==17
    p=preview(character_fixture('dbznd5e_v0_1'))
    assert (p.resources.battle_points.current,p.resources.battle_points.maximum)==(3,12)
    assert p.resources.spell_points.maximum==19 and p.resources.spell_points.maximum_adjustment==8
    assert p.resources.power_level==777 and p.resources.arts.die_text=='2d6'
    assert (p.resources.arts.energy,p.resources.arts.focus,p.resources.arts.soul,p.resources.arts.lookup_rank)==('C','D+','a-b','Lookup Z')


def test_hp_and_optional_pool_inconsistency_not_clamped():
    t=character_fixture('sw5e_v0_1_1');t.cells['Combat',6,7]=100;t.cells['Combat',6,12]=-2
    p=preview(t);assert p.readiness is Readiness.READY and p.combat.health.current==100
    assert p.resources.force.current==-2 and p.resources.force.availability is Availability.UNAVAILABLE


@pytest.mark.parametrize('template',PROFILES)
def test_exact_four_request_plan_and_budget(template):
    t=character_fixture(template);p=preview(t);assert p is not None and len(t.calls)==4
    ranges=t.calls[-1][1]['ranges']
    expected=["'Sheet'!B2:I5","'Sheet'!B9:I20","'Sheet'!H22:I26","'Creation'!A3:B4","'Creation'!A9:B10",
              "'Creation'!D10:G10","'Combat'!F1:J9","'Combat'!F15:J51"]
    if template=='sw5e_v0_1_1':expected.remove("'Creation'!D10:G10")
    assert ranges==expected and t.calls[-1][1]['valueRenderOption']=='UNFORMATTED_VALUE'
    assert sum(CellRange.parse(v).cells for v in ranges)==(376 if template=='sw5e_v0_1_1' else 380)
    assert sum(sum(CellRange.parse(v).cells for v in c[1]['ranges']) for c in t.calls[1:])<=832


def test_known_small_required_range_skipped_no_oob_extraction():
    t=character_fixture()
    for s in t.data['sheets']:
        if s['properties']['title']=='Sheet':s['properties']['gridProperties']['rowCount']=20
    with pytest.raises(CharacterDataError):preview(t)
    assert len(t.calls)==3


def test_failed_detection_no_extraction_and_malformed_response_distinct():
    t=character_fixture();t.cells['Combat',22,11]='Unknown'
    assert preview_workbook(SheetsClient(t),REFERENCE).character is None and len(t.calls)==3
    t=character_fixture();original=t.values
    def values(**kw):return {} if len(t.calls)==3 else original(**kw)
    t.values=values
    with pytest.raises(SheetsError) as e:preview(t)
    assert e.value.category is Category.RESPONSE


@pytest.mark.parametrize('template',PROFILES)
def test_preview_cli_safe_output(template,capsys):
    t=character_fixture(template)
    assert main(['sheets','preview',REFERENCE.spreadsheet_id],client_factory=lambda:SheetsClient(t))==0
    output=capsys.readouterr().out
    assert 'Read-only' in output and 'no data saved' in output and 'effective save 27' in output
    assert 'PLAYER' not in output and 'DISPLAY CLASS' not in output and REFERENCE.spreadsheet_id not in output
    assert len(output)<=OUTPUT_LIMIT and t.closed


def test_preview_cli_invalid_character_exit_six_no_data_leak(capsys):
    t=character_fixture();t.cells['Combat',17,9]='PRIVATE INVALID VALUE'
    assert main(['sheets','preview',REFERENCE.spreadsheet_id],client_factory=lambda:SheetsClient(t))==6
    error=capsys.readouterr().err;assert 'invalid_character_data' in error and 'PRIVATE INVALID' not in error


@pytest.mark.parametrize('name',['=SUM(A1)',"'=SUM(A1)",'#REF!','\x1b[31msecret','x'*129,'https://example.invalid/private'])
def test_unsafe_identity_text_not_dumped(name):
    t=character_fixture();t.cells['Sheet',2,3]=name
    with pytest.raises(CharacterDataError):preview(t)


def test_timestamp_utc_injection_and_programming_errors():
    t=character_fixture()
    p=preview_workbook(SheetsClient(t),REFERENCE,clock=lambda:TIME.astimezone(timezone(timedelta(hours=2)))).character
    assert p.extracted_at==TIME and p.extracted_at.utcoffset()==timedelta(0)
    with pytest.raises(ValueError):preview_workbook(SheetsClient(character_fixture()),REFERENCE,clock=lambda:TIME.replace(tzinfo=None))


def test_fresh_process_preview_help_and_all_imports_no_io(tmp_path):
    code='''import builtins,socket,sqlite3,pkgutil,importlib
def fail(*a,**kw):raise AssertionError('Forbidden side effect')
socket.socket.connect=fail
sqlite3.connect=fail
original=builtins.__import__
def guarded(name,*a,**kw):
    if name.startswith(('discord','google','requests')):raise AssertionError('Forbidden optional import')
    return original(name,*a,**kw)
builtins.__import__=guarded
import dragongear.characters
for module in pkgutil.walk_packages(dragongear.characters.__path__,dragongear.characters.__name__+'.'):
    importlib.import_module(module.name)
from dragongear.__main__ import main
main(['sheets','preview','--help'])
'''
    env={k:v for k,v in os.environ.items() if not k.startswith('DRAGONGEAR_')}
    x=subprocess.run([sys.executable,'-B','-c',code],cwd=tmp_path,env=env,capture_output=True,text=True)
    assert x.returncode==0,x.stderr
    assert list(tmp_path.iterdir())==[]


@pytest.mark.parametrize('category',list(Category))
def test_preview_existing_safe_error_categories(category,capsys):
    t=character_fixture();t.metadata=Mock(side_effect=SheetsError(category))
    assert main(['sheets','preview',REFERENCE.spreadsheet_id],client_factory=lambda:SheetsClient(t,sleep=lambda _:None))==SheetsError(category).exit_code
    assert REFERENCE.spreadsheet_id not in capsys.readouterr().err


def test_preview_invalid_reference_precedes_factory_and_optional_dependencies(capsys,monkeypatch):
    factory=Mock(side_effect=AssertionError('no factory on bad input'))
    assert main(['sheets','preview','https://invalid.invalid/private'],client_factory=factory)==2
    factory.assert_not_called();assert 'invalid.invalid' not in capsys.readouterr().err
    original=builtins.__import__
    def no_google(name,*args,**kwargs):
        if name.startswith('googleapiclient'):raise ImportError('synthetic missing extra')
        return original(name,*args,**kwargs)
    monkeypatch.setattr(builtins,'__import__',no_google)
    assert main(['sheets','preview',REFERENCE.spreadsheet_id])==2
    assert '[sheets]' in capsys.readouterr().err


@pytest.mark.parametrize('ambiguous',[False,True])
def test_preview_unsupported_ambiguous_exit_five_no_extraction(ambiguous,capsys):
    t=character_fixture()
    if ambiguous:
        from test_sheets import tab
        for name in ('Force and Tech Powers','ForceAndTechPowerReference'):tab(t,name)
    else:t.cells['Combat',22,11]='Unknown'
    assert main(['sheets','preview',REFERENCE.spreadsheet_id],client_factory=lambda:SheetsClient(t))==5
    assert len(t.calls)==3 and 'Persistence:' not in capsys.readouterr().out


def test_nontransactional_class_header_drift_exit_six():
    t=character_fixture('sw5e_v0_1_1');original=t.values
    def values(**kwargs):
        if len(t.calls)==3:t.cells['Creation',3,1]='Class:'
        return original(**kwargs)
    t.values=values
    with pytest.raises(CharacterDataError):preview(t)
    assert len(t.calls)==4


def test_programming_errors_propagate_not_data_failure():
    t=character_fixture();t.metadata=Mock(side_effect=RuntimeError('synthetic programming defect'))
    with pytest.raises(RuntimeError):main(['sheets','preview',REFERENCE.spreadsheet_id],client_factory=lambda:SheetsClient(t))
    assert t.closed


def test_header_normalization_preserves_required_punctuation():
    t=character_fixture()
    for address,label in t.extraction_headers.items():t.cells[address]='  '+label.upper().replace(' ','   ')+' '
    assert preview(t).readiness is Readiness.READY
    t.cells['Sheet',14,2]='Save Prof?'
    with pytest.raises(CharacterDataError):preview(t)


def test_optional_passives_are_sheet_defined_and_bounded():
    t=character_fixture()
    for row in range(23,27):t.cells['Sheet',row,8]='Invented '+str(row);t.cells['Sheet',row,9]=row+.5
    p=preview(t);assert len(p.passives)==4 and p.passives[-1].value==26.5
    t.cells['Sheet',25,9]='12'
    p=preview(t);assert len(p.passives)==3 and any(i.field=='Sheet!I25' for i in p.issues)


def test_optional_bad_resource_die_text_not_evaluated_and_no_rng(monkeypatch):
    import rolldice
    monkeypatch.setattr(rolldice,'roll_dice',Mock(side_effect=AssertionError('No dice evaluation')))
    t=character_fixture('dbznd5e_v0_1');t.cells['Combat',28,15]='=1d6'
    p=preview(t);assert p.resources.arts.die_text is None and p.readiness is Readiness.READY
    rolldice.roll_dice.assert_not_called()


def test_blank_named_custom_configuration_reports_issue():
    t=character_fixture();t.cells['Combat',44,6]=None;t.cells['Combat',44,8]='Prof';t.cells['Combat',44,10]=9
    p=preview(t);assert len(p.skills)==19 and any(i.code is IssueCode.CUSTOM and i.field=='Combat!F44' for i in p.issues)


def test_same_name_independent_source_and_title():
    a=preview_workbook(SheetsClient(character_fixture()),'SOURCE_A',clock=lambda:TIME).character
    t=character_fixture();t.data['properties']['title']='Another title'
    b=preview_workbook(SheetsClient(t),'SOURCE_B',clock=lambda:TIME).character
    assert a.name==b.name and a.source!=b.source and a.workbook_title!=b.workbook_title


def test_display_controls_ids_links_and_title_truncation():
    t=character_fixture();t.data['properties']['title']='\x1b[31m'+REFERENCE.spreadsheet_id+' https://example.invalid/private '+('x'*500)+'\u202e'
    output=render_preview(preview(t))
    assert '\x1b' not in output and '\u202e' not in output and REFERENCE.spreadsheet_id not in output
    assert 'https://' not in output and '[display truncated]' in output and 'effective save 27' in output


def test_large_finite_numbers_do_not_omit_core_totals():
    t=character_fixture()
    for address in CORE_INTEGERS:t.cells[address]=10**100
    for row in range(43,52):
        t.cells['Combat',row,6]='Extra '+str(row);t.cells['Combat',row,7]='INT';t.cells['Combat',row,8]='';t.cells['Combat',row,10]=10**100
    p=preview(t);output=render_preview(p)
    assert len(output)<=OUTPUT_LIMIT and all(f'Skill {s.name}' in output for s in p.skills)
    assert str(10**100) in output


@pytest.mark.parametrize('level,count,capacity',[(level,count,capacity)
    for level,count in enumerate((4,3,3,3,3,2,2,1,1),1) for capacity in range(count+1)])
def test_each_regular_level_zero_partial_full(level,count,capacity):
    t=character_fixture('dnd5e_v0_2');row=22+level;t.cells['Combat',row,16]=capacity
    states=tuple(i%2==0 for i in range(count))
    for col,value in enumerate(states,12):t.cells['Combat',row,col]=value;t.formula_cells['Combat',row,col]=value
    p=preview(t);s=p.resources.regular[level-1]
    assert s.capacity==capacity and s.expended==sum(states[:capacity]) and s.remaining==capacity-s.expended
    if any(states[capacity:]):assert any(i.code is IssueCode.OUTSIDE and i.field==f'Combat!P{row}' for i in p.issues)


@pytest.mark.parametrize('slot_level,valid',[(0,True),('N/A',True),(None,False),(3,False),('0',False),(False,False)])
def test_supported_zero_pact_not_legacy_absence(slot_level,valid):
    t=character_fixture('dnd5e_v0_2',populated=False);t.cells['Creation',8,9]=slot_level
    p=preview(t);assert p.resources.pact_supported and p.resources.pact.capacity==0
    assert (p.resources.pact.availability is Availability.REPORTED) is valid


@pytest.mark.parametrize('value',[None,False,'13','#VALUE!'])
def test_optional_force_maximum_unavailable_not_zero(value):
    t=character_fixture('sw5e_v0_1_1');t.cells['Combat',6,14]=value
    p=preview(t);assert p.readiness is Readiness.READY and p.resources.force.maximum is None
    assert p.resources.force.availability is Availability.UNAVAILABLE


def test_unknown_grid_dimensions_and_nontransactional_snapshot_are_explicit():
    t=character_fixture()
    for s in t.data['sheets']:s['properties'].pop('gridProperties')
    assert preview(t).readiness is Readiness.READY and len(t.calls)==4


def test_optional_subclass_text_and_base_numeric_text_do_not_replace_core():
    t=character_fixture();t.cells['Creation',4,2]='=not safe';t.cells['Sheet',11,2]='11'
    p=preview(t);assert p.readiness is Readiness.READY and p.classes[0].subclass is None
    assert p.abilities[0].base_score is None and p.abilities[0].effective_score==17


def test_no_pool_na_level_preserved_as_typed_not_applicable():
    from dragongear.characters.models import PactLevel
    t=character_fixture('dnd5e_v0_2',populated=False);t.cells['Creation',8,9]='N/A'
    p=preview(t);assert p.resources.pact.spell_level is PactLevel.NOT_APPLICABLE
    assert 'Pact slot level (reported): N/A' in render_preview(p)


def test_repeated_escaped_formula_prefix_is_rejected():
    t=character_fixture();t.cells['Sheet',2,3]=" '  ' =SUM(A1)"
    with pytest.raises(CharacterDataError):preview(t)
