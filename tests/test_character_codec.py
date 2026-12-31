import dataclasses
import json
import pytest
from registry_fixtures import model, SOURCE
from dragongear.characters.codec import encode, decode, LIMIT
from dragongear.characters.registry_types import StorageError, utc
from dragongear.characters.models import Template, PactLevel


def load(payload,p):return decode(payload,SOURCE,p.template.value,utc(p.extracted_at))


@pytest.mark.parametrize('template',[t.value for t in Template])
def test_normalized_roundtrip(template):
    p=model(template);wire=encode(p);q=load(wire,p)
    assert q==dataclasses.replace(p,workbook_title='Stored character')
    assert wire==encode(q) and SOURCE not in wire and 'PLAYER' not in wire
    assert 'workbook_title' not in wire and 'spreadsheet_id' not in wire


@pytest.mark.parametrize('template',[t.value for t in Template])
def test_incomplete_never_stored(template):
    with pytest.raises(StorageError):encode(model(template,populated=False))


@pytest.mark.parametrize('payload',['{','[]','{}','{"schema":1,"schema":1,"character":{}}',
    '{"schema":NaN,"character":{}}','{"schema":true,"character":{}}','{"schema":2,"character":{}}','x'*(LIMIT+1)],
    ids=['syntax','array','empty','duplicates','nonfinite','boolean-version','unknown-version','oversize'])
def test_invalid_json(payload):
    with pytest.raises(StorageError):load(payload,model())


@pytest.mark.parametrize('key,value',[('level',True),('level','7'),('level',0),('level',float('inf')),
    ('name','=BAD'),('name','https://example.invalid'),('name',SOURCE),('name','x'*129),('name',None),
    ('readiness','incomplete_identity'),('progression','gestalt'),('system','SW5e'),('template','bogus'),
    ('extracted_at','2026-02-03T04:05:06'),('extracted_at','2026-02-03T04:05:06Z'),('extracted_at','2026-02-03T05:05:06+01:00'),
    ('classes',[]),('abilities',[]),('skills',[]),('passives',[{}]*5),('issues',[{}]*129),('resources',{})])
def test_required_semantics_and_types(key,value):
    p=model();obj=json.loads(encode(p));obj['character'][key]=value
    with pytest.raises(StorageError):load(json.dumps(obj),p)


@pytest.mark.parametrize('where',['root','body','ability','resource'])
def test_unknown_or_missing_members(where):
    p=model();obj=json.loads(encode(p));target={'root':obj,'body':obj['character'],
        'ability':obj['character']['abilities'][0],'resource':obj['character']['resources']['value']}[where]
    target['unknown']=1
    with pytest.raises(StorageError):load(json.dumps(obj),p)
    target.pop('unknown');target.pop(next(iter(target)))
    with pytest.raises(StorageError):load(json.dumps(obj),p)


@pytest.mark.parametrize('field',['base_score','base_modifier','effective_score','effective_modifier','save_bonus','save_proficient','code'])
def test_ability_scalar_types(field):
    p=model();obj=json.loads(encode(p));obj['character']['abilities'][0][field]='bad'
    with pytest.raises(StorageError):load(json.dumps(obj),p)


@pytest.mark.parametrize('field',['tier','ability','total','row','custom','name'])
def test_skill_invalid_fields(field):
    p=model();obj=json.loads(encode(p));obj['character']['skills'][0][field]=None
    with pytest.raises(StorageError):load(json.dumps(obj),p)


@pytest.mark.parametrize('field',['energy','focus','soul','lookup_rank'])
@pytest.mark.parametrize('value',[1,False,'42','=B','B\x00','x'*65])
def test_rank_codec_matches_reconciled_policy(field,value):
    p=model('dbznd5e_v0_1');obj=json.loads(encode(p));obj['character']['resources']['value']['arts'][field]=value
    with pytest.raises(StorageError):load(json.dumps(obj),p)


def test_duplicate_skill_and_cross_metadata():
    p=model();obj=json.loads(encode(p));obj['character']['skills'][1]['name']=' ACROBATICS '
    with pytest.raises(StorageError):load(json.dumps(obj),p)
    with pytest.raises(StorageError):decode(encode(p),SOURCE,'dnd5e_v0_2',utc(p.extracted_at))
    with pytest.raises(StorageError):decode(encode(p),SOURCE,p.template.value,'2026-01-01T00:00:00+00:00')


def test_optional_unavailable_zero_n_a_and_inconsistent_values():
    from character_fixtures import character_fixture
    from dragongear.characters.service import preview_workbook
    from dragongear.sheets.client import SheetsClient
    from registry_fixtures import TIME
    t=character_fixture('dnd5e_v0_2');t.cells['Creation',8,9]='N/A';t.cells['Combat',37,16]=0
    t.cells['Sheet',4,3]=None;t.cells['Combat',6,7]=100
    p=preview_workbook(SheetsClient(t),SOURCE,clock=lambda:TIME).character
    q=load(encode(p),p)
    assert q.resources.pact.spell_level is PactLevel.NOT_APPLICABLE
    assert q.resources.pact.capacity==0 and q.size is None and q.combat.health.current==100


def test_corrupt_slot_cannot_fabricate_capacity():
    p=model('dnd5e_v0_2');obj=json.loads(encode(p));obj['character']['resources']['value']['regular'][0]['remaining']=99
    with pytest.raises(StorageError):load(json.dumps(obj),p)


def test_invalid_private_source_metadata_is_storage_failure():
    p=model()
    with pytest.raises(StorageError) as e:decode(encode(p),'invalid source',p.template.value,utc(p.extracted_at))
    assert e.value.exit_code==8
