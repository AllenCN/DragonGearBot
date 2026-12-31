"""Offline synthetic reconciliation cases; no source workbook records or IDs."""
import dataclasses
from unittest.mock import Mock

import pytest

from character_fixtures import character_fixture
from test_characters import preview
from dragongear.characters.formatting import render_preview
from dragongear.characters.models import CharacterDataError, IssueCode, Readiness
from dragongear.characters.validation import Reader
from dragongear.sheets.errors import SheetsError
from dragongear.sheets.models import CellRange, Missing, RangeValues


PHRASES=('Here is','where you','can enter','custom','skills','as','desired','or','needed')
RANKS=('energy','focus','soul','lookup_rank')


def instructional(template='dnd5e_v0_1',populated=True):
    t=character_fixture(template,populated)
    for row,name in enumerate(PHRASES,43):
        for col,value in ((6,name),(7,None),(8,None),(9,None),(10,0)):
            t.cells['Combat',row,col]=value
    return t


def test_blank_rank_analog_and_inert_display(monkeypatch):
    import rolldice
    trap=Mock(side_effect=AssertionError('No evaluation'))
    monkeypatch.setattr(rolldice,'roll_dice',trap)
    p=preview(character_fixture('dbznd5e_v0_1',False))
    assert tuple(getattr(p.resources.arts,f) for f in RANKS)==('C','C','C','B')
    assert all(type(getattr(p.resources.arts,f)) is str for f in RANKS)
    assert p.resources.arts.die_text=='+1d6'
    assert 'Arts ranks Energy/Focus/Soul: C/C/C; lookup rank B; die text +1d6 (inert)' in render_preview(p)
    assert not any(i.field in ('Combat!K28','Combat!L28','Combat!M28','Combat!N28') for i in p.issues)
    with pytest.raises(dataclasses.FrozenInstanceError):p.resources.arts.energy='Z'
    trap.assert_not_called()


def test_distinct_rank_mapping_and_numeric_resources():
    t=character_fixture('dbznd5e_v0_1')
    values=('energy-a!','Focus B+','Soul/c','independent Lookup')
    for col,value in enumerate(values,11):t.cells['Combat',28,col]=value
    p=preview(t);r=p.resources
    assert tuple(getattr(r.arts,f) for f in RANKS)==values
    assert (r.spell_points.temporary,r.spell_points.current,r.spell_points.maximum,r.spell_points.maximum_adjustment)==(2,4,19,8)
    assert (r.battle_points.current,r.battle_points.maximum,r.power_level)==(3,12,777)
    assert '/'.join(values[:3]) in render_preview(p)


@pytest.mark.parametrize('index',range(4))
@pytest.mark.parametrize('value',[None,'','  \t ',0,2.5,True,False,'42','1.5','!!!','A'*65,
    '=C',' \' =C','#REF!','#N/A','C\x00','C\u202e','https://example.invalid/rank','rank@example.invalid'])
def test_rank_optional_invalid_only_one_field(index,value):
    t=character_fixture('dbznd5e_v0_1');t.cells['Combat',28,11+index]=value
    p=preview(t);actual=tuple(getattr(p.resources.arts,f) for f in RANKS)
    expected=['C','D+','a-b','Lookup Z'];expected[index]=None
    assert actual==tuple(expected) and p.readiness is Readiness.READY
    issues=[i for i in p.issues if i.field==f'Combat!{chr(75+index)}28']
    assert len(issues)==1 and issues[0].code is (IssueCode.OPTIONAL if value is None or isinstance(value,str) and not value.strip() else IssueCode.TEXT)
    assert 'invalid_number' not in render_preview(p)
    if isinstance(value,str) and value.strip() and len(value)>8:assert value not in render_preview(p)


@pytest.mark.parametrize('index',range(4))
@pytest.mark.parametrize('value',['C','b+','AB / cd','λ-2','  Rank  x  ','A'*64])
def test_safe_rank_labels_preserved_without_vocabulary(index,value):
    t=character_fixture('dbznd5e_v0_1');t.cells['Combat',28,11+index]=value
    p=preview(t)
    assert getattr(p.resources.arts,RANKS[index])==value
    assert not any(i.field==f'Combat!{chr(75+index)}28' for i in p.issues)


@pytest.mark.parametrize('value',[[],{},float('nan'),float('inf')])
@pytest.mark.parametrize('index',range(4))
def test_transport_invalid_rank_values_stay_response_errors(index,value):
    t=character_fixture('dbznd5e_v0_1');t.cells['Combat',28,11+index]=value
    with pytest.raises(SheetsError) as e:preview(t)
    assert e.value.exit_code==4


@pytest.mark.parametrize('value',[[],{},12,False,'123',float('nan')])
def test_pure_rank_validation_composites_and_nontext(value):
    r=Reader((RangeValues(CellRange.parse("'Combat'!K28:K28"),((value,),)),))
    assert r.rank(('Combat',28,11)) is None
    assert r.issues[0].code is IssueCode.TEXT and r.issues[0].field=='Combat!K28'


@pytest.mark.parametrize('index',range(4))
def test_absent_rank_only_its_own_field_unavailable(index):
    t=character_fixture('dbznd5e_v0_1');t.cells.pop(('Combat',28,index+11),None)
    p=preview(t)
    assert getattr(p.resources.arts,RANKS[index]) is None
    assert any(i.code is IssueCode.OPTIONAL and i.field==f'Combat!{chr(75+index)}28' for i in p.issues)


@pytest.mark.parametrize('address',[('Combat',23,11),('Combat',23,12),('Combat',23,14),('Combat',23,15),
    ('Combat',31,4),('Combat',31,5),('Combat',32,4)])
def test_rank_text_not_accepted_as_numeric_resource(address):
    t=character_fixture('dbznd5e_v0_1');t.cells[address]='C'
    p=preview(t)
    assert any(i.code is IssueCode.NUMBER for i in p.issues)
    assert p.readiness is Readiness.READY


@pytest.mark.parametrize('template,populated',[
    ('dnd5e_v0_1',True),('dnd5e_v0_2',False),('sw5e_v0_1_1',True),
    ('sw5e_v0_1_1',False),('dbznd5e_v0_1',False)])
def test_five_pristine_instructional_blocks(template,populated):
    t=instructional(template,populated);p=preview(t)
    assert len(p.skills)==18 and not any(s.custom for s in p.skills)
    assert not any(i.code is IssueCode.CUSTOM for i in p.issues)
    assert len(t.calls)==4
    if not populated:assert any(i.code is IssueCode.IDENTITY for i in p.issues)
    if template=='dnd5e_v0_1':assert any(i.code is IssueCode.LEGACY_CAPACITY for i in p.issues)


@pytest.mark.parametrize('row',range(43,52))
@pytest.mark.parametrize('blank_value',[None,'',' \t ',Missing.CELL])
def test_exact_instruction_normalization_and_blank_guards(row,blank_value):
    t=instructional();t.cells['Combat',row,6]='  '+PHRASES[row-43].upper().replace(' ','  ')+'  '
    for col in (7,8,9):
        if blank_value is Missing.CELL:t.cells.pop(('Combat',row,col),None)
        else:t.cells['Combat',row,col]=blank_value
    p=preview(t)
    assert len(p.skills)==18 and not any(i.code is IssueCode.CUSTOM for i in p.issues)


@pytest.mark.parametrize('row',range(43,52))
@pytest.mark.parametrize('column,value',[(7,False),(7,'UNKNOWN'),(8,False),(8,'Invalid'),
    (9,False),(9,0),(9,'0'),(9,'adjust'),(10,False),(10,'0'),(10,1),(10,'bad'),(10,'  ')])
def test_instruction_context_guards_never_hide_partial_configuration(row,column,value):
    t=instructional();t.cells['Combat',row,column]=value;p=preview(t)
    assert len(p.skills)==18
    assert any(i.code in (IssueCode.CUSTOM,IssueCode.TIER) and i.field in (f'Combat!F{row}',f'Combat!H{row}') for i in p.issues)


@pytest.mark.parametrize('value',[float('nan'),float('inf'),[],{}])
def test_malformed_instructional_total_retains_response_error(value):
    t=instructional();t.cells['Combat',43,10]=value
    with pytest.raises(SheetsError) as e:preview(t)
    assert e.value.exit_code==4


@pytest.mark.parametrize('row',range(43,52))
@pytest.mark.parametrize('total',[0,0.0,None,'',Missing.CELL])
def test_unused_total_defaults_and_absence(row,total):
    t=instructional()
    if total is Missing.CELL:t.cells.pop(('Combat',row,10),None)
    else:t.cells['Combat',row,10]=total
    p=preview(t);assert len(p.skills)==18 and not any(i.code is IssueCode.CUSTOM for i in p.issues)


@pytest.mark.parametrize('row',range(43,52))
@pytest.mark.parametrize('keep_instruction_name',[True,False])
def test_individual_replacement_and_valid_instructional_name(row,keep_instruction_name):
    t=instructional()
    if not keep_instruction_name:t.cells['Combat',row,6]='Invented Skill '+str(row)
    for col,value in ((7,'INT'),(8,'Prof'),(9,17),(10,29)):t.cells['Combat',row,col]=value
    p=preview(t);assert len(p.skills)==19
    s=p.skills[-1];assert s.row==row and s.name==t.cells['Combat',row,6] and s.total==29
    assert not any(i.code is IssueCode.CUSTOM for i in p.issues)


@pytest.mark.parametrize('row',range(43,52))
def test_instruction_in_wrong_row_stays_meaningful(row):
    t=instructional();t.cells['Combat',row,6]=PHRASES[(row-42)%9]
    p=preview(t);assert any(i.code is IssueCode.CUSTOM and i.field==f'Combat!F{row}' for i in p.issues)


@pytest.mark.parametrize('name',PHRASES)
def test_instruction_word_in_standard_section_not_suppressed(name):
    t=instructional();t.cells['Combat',25,6]=name
    assert preview(t).skills[0].name==name
    t.cells['Combat',25,7]=None
    with pytest.raises(CharacterDataError):preview(t)


def test_instruction_name_duplicate_and_hp_warning_preserved():
    t=instructional('sw5e_v0_1_1',False);t.cells['Combat',6,7]=10;t.cells['Combat',6,9]=6
    p=preview(t);assert p.combat.health.current==10 and p.combat.health.maximum==6
    assert any(i.code is IssueCode.INCONSISTENT and i.field=='Combat!G6' for i in p.issues)
    t.cells['Combat',25,6]='HERE IS'
    for col,value in ((7,'INT'),(8,'Expert'),(10,3)):t.cells['Combat',43,col]=value
    with pytest.raises(CharacterDataError) as e:preview(t)
    assert e.value.issues[0].code is IssueCode.DUPLICATE


@pytest.mark.parametrize('name',['Add a skill','Enter a skill','Select a skill','Choose a skill','Custom skill name'])
def test_preexisting_prefix_policy_retained(name):
    t=instructional();t.cells['Combat',43,6]=name
    assert not any(i.code is IssueCode.CUSTOM for i in preview(t).issues)


def test_rank_display_uses_reference_redaction():
    t=character_fixture('dbznd5e_v0_1');t.cells['Combat',28,11]='CA_SYNTHETIC_REFERENCE'
    output=render_preview(preview(t))
    assert 'CA_SYNTHETIC_REFERENCE' not in output and '[reference redacted]' in output
