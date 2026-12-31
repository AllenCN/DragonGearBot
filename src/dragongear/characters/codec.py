"""Schema-1 strict normalized JSON. Static type registry; no executable data."""
import json
import math
import re
from . import models as m
from .registry_types import StorageError, timestamp, utc
from .validation import Reader, normalize
from dragongear.sheets.models import CellRange, RangeValues
from dragongear.sheets.reference import SpreadsheetReference
from dragongear.sheets.errors import SheetsError

LIMIT=256*1024
# Explicit ordered wire fields and types. ? is optional; [] is a tuple.
SCHEMA={
    m.ClassTrack:'name:text128 subclass:text160? level:int? shared_level:bool primary:bool',
    m.Ability:'code:ability base_score:int? base_modifier:int? effective_score:int effective_modifier:int save_bonus:int save_proficient:bool',
    m.Skill:'name:text96 ability:ability tier:Tier total:int row:int custom:bool',
    m.Passive:'name:text80 value:num',
    m.Health:'temporary:num current:num maximum:num maximum_adjustment:num?',
    m.Combat:'initiative:int armor_class:int walking_speed:num inspiration:bool reported_proficiency:int? health:Health',
    m.PointPool:'temporary:num? current:num? maximum:num? maximum_adjustment:num? availability:Availability',
    m.SlotPool:'spell_level:slotlevel? checkbox_states:bool[]? marked_expended:int? capacity:int? expended:int? remaining:int? availability:Availability',
    m.DndResources:'regular:SlotPool[] pact_supported:bool pact:SlotPool?',
    m.SwResources:'force:PointPool tech:PointPool',
    m.Arts:'energy:rank? focus:rank? soul:rank? lookup_rank:rank? die_text:text64?',
    m.DbzResources:'spell_points:PointPool battle_points:PointPool power_level:num? arts:Arts',
    m.Issue:'code:IssueCode field:address severity:Severity',
    m.CharacterPreview:'system:System template:Template readiness:Readiness progression:Progression name:text128 race:text128? size:text64? classes:ClassTrack[] level:int experience:num? experience_to_next:num? proficiency:int abilities:Ability[] skills:Skill[] passives:Passive[] combat:Combat resources:resources extracted_at:time issues:Issue[]',
}
TYPES={cls.__name__:cls for cls in SCHEMA}
ENUMS={cls.__name__:cls for cls in (m.System,m.Template,m.Readiness,m.Progression,m.Tier,m.Availability,m.PactLevel,m.IssueCode,m.Severity)}
ABILITIES=('STR','DEX','CON','INT','WIS','CHA')


def bad():raise StorageError('invalid_snapshot')


def text(value,limit,rank=False):
    if type(value) is not str:bad()
    r=Reader((RangeValues(CellRange.parse("'Combat'!K28:K28"),((value,),)),))
    result=r.rank(('Combat',28,11)) if rank else r.text(('Combat',28,11),limit=limit)
    if result is None or r.issues:bad()
    return value


def convert(value,kind,encode=False):
    if kind.endswith('?'):
        return None if value is None else convert(value,kind[:-1],encode)
    if kind.endswith('[]'):
        if type(value) is not (tuple if encode else list) or len(value)>128:bad()
        result=[convert(v,kind[:-2],encode) for v in value]
        return result if encode else tuple(result)
    if kind in ('int','num'):
        if type(value) not in ((int,) if kind=='int' else (int,float)):bad()
        try:
            if not math.isfinite(value):bad()
        except OverflowError:bad()
        return value
    if kind=='bool':
        if type(value) is not bool:bad()
        return value
    if kind=='time':return utc(value) if encode else timestamp(value)
    if kind.startswith('text'):return text(value,int(kind[4:]))
    if kind=='rank':return text(value,64,True)
    if kind=='ability':
        if type(value) is not str or value not in ABILITIES:bad()
        return value
    if kind=='address':
        if type(value) is not str or not re.fullmatch(r'(?:Sheet|Combat|Creation)![A-Z]{1,3}[1-9][0-9]{0,3}(?::[A-Z]{1,3}[1-9][0-9]{0,3})?',value):bad()
        return value
    if kind=='slotlevel':
        if value is m.PactLevel.NOT_APPLICABLE:return 'N/A' if encode else value
        if not encode and value=='N/A':return m.PactLevel.NOT_APPLICABLE
        return convert(value,'int',encode)
    if kind in ENUMS:
        cls=ENUMS[kind]
        if encode:
            if type(value) is not cls:bad()
            return value.value
        if type(value) is not str:bad()
        try:return cls(value)
        except ValueError:bad()
    if kind=='resources':
        if encode:
            if type(value) not in (m.DndResources,m.SwResources,m.DbzResources):bad()
            return {'kind':type(value).__name__,'value':convert(value,type(value).__name__,True)}
        if type(value) is not dict or set(value)!={'kind','value'} or value['kind'] not in ('DndResources','SwResources','DbzResources'):bad()
        return convert(value['value'],value['kind'])
    cls=TYPES[kind];spec=[p.split(':') for p in SCHEMA[cls].split()]
    if encode:
        if type(value) is not cls:bad()
        return {key:convert(getattr(value,key),typ,True) for key,typ in spec}
    if type(value) is not dict or set(value)!={k for k,_ in spec}:bad()
    args={key:convert(value[key],typ) for key,typ in spec}
    if cls is m.CharacterPreview:return args
    return cls(**args)


def semantic(p):
    if p.readiness is not m.Readiness.READY or p.level<1 or not 1<=len(p.classes)<=2:bad()
    if any(i.severity in (m.Severity.ERROR,m.Severity.IDENTITY) for i in p.issues):bad()
    if p.template is m.Template.SW:
        if p.system is not m.System.SW or p.progression is not m.Progression.GESTALT or len(p.classes)!=2:bad()
        if any(not c.shared_level or c.level is not None for c in p.classes):bad()
    else:
        if p.system is not (m.System.DBZ if p.template is m.Template.DBZ else m.System.DND):bad()
        if p.progression is not (m.Progression.SINGLE if len(p.classes)==1 else m.Progression.MULTI):bad()
        if any(c.shared_level or c.level is None or c.level<1 for c in p.classes):bad()
    if [c.primary for c in p.classes]!=[True]+[False]*(len(p.classes)-1):bad()
    if tuple(a.code for a in p.abilities)!=ABILITIES or len(p.passives)>4:bad()
    if not 18<=len(p.skills)<=27 or tuple(s.row for s in p.skills[:18])!=tuple(range(25,43)):bad()
    if any(s.custom!=(s.row>42) or not 25<=s.row<=51 for s in p.skills):bad()
    if [s.row for s in p.skills]!=sorted({s.row for s in p.skills}):bad()
    if len({normalize(s.name) for s in p.skills})!=len(p.skills):bad()
    r=p.resources
    if p.template in (m.Template.LEGACY,m.Template.UPGRADED):
        if type(r) is not m.DndResources or len(r.regular)!=9 or r.pact_supported!=(p.template is m.Template.UPGRADED):bad()
        if (r.pact is not None)!=r.pact_supported:bad()
        for level,(slot,count) in enumerate(zip(r.regular,(4,3,3,3,3,2,2,1,1)),1):
            if slot.spell_level!=level:bad()
            slot_check(slot,count,p.template is m.Template.LEGACY)
        if r.pact is not None:
            slot_check(r.pact,5,False)
            if r.pact.spell_level not in (None,m.PactLevel.NOT_APPLICABLE) and not 0<=r.pact.spell_level<=5:bad()
            if r.pact.availability is m.Availability.REPORTED:
                if r.pact.capacity>0 and (type(r.pact.spell_level) is not int or not 1<=r.pact.spell_level<=5):bad()
                if r.pact.capacity==0 and r.pact.spell_level not in (0,m.PactLevel.NOT_APPLICABLE):bad()
    elif p.template is m.Template.SW:
        if type(r) is not m.SwResources:bad()
        point_check(r.force,True);point_check(r.tech,True)
    else:
        if type(r) is not m.DbzResources:bad()
        point_check(r.spell_points,True);point_check(r.battle_points,False)


def point_check(p,temp):
    if not temp and (p.temporary is not None or p.maximum_adjustment is not None):bad()
    if p.availability is m.Availability.UNKNOWN:bad()
    if p.availability is m.Availability.REPORTED:
        if p.current is None or p.maximum is None or (temp and p.temporary is None):bad()
        if p.current<0 or p.maximum<0 or p.current>p.maximum or (temp and p.temporary<0):bad()


def slot_check(s,count,legacy):
    if s.capacity is not None and not 0<=s.capacity<=count:bad()
    if s.checkbox_states is not None:
        if len(s.checkbox_states)!=count or s.marked_expended!=sum(s.checkbox_states):bad()
    elif s.marked_expended is not None:bad()
    if s.availability is m.Availability.UNKNOWN:
        if not legacy or s.checkbox_states is None or any(v is not None for v in (s.capacity,s.expended,s.remaining)):bad()
    if legacy and any(v is not None for v in (s.capacity,s.expended,s.remaining)):bad()
    if s.availability is m.Availability.REPORTED:
        if legacy or s.capacity is None or not 0<=s.capacity<=count or s.checkbox_states is None:bad()
        if s.expended!=sum(s.checkbox_states[:s.capacity]) or s.remaining!=s.capacity-s.expended:bad()
    if s.availability is m.Availability.UNAVAILABLE and (s.expended is not None or s.remaining is not None):bad()


def pairs(items):
    result={}
    for key,value in items:
        if key in result:bad()
        result[key]=value
    return result


def decode(payload,source,template,read_at):
    try:
        if type(payload) is not str or len(payload.encode('utf-8'))>LIMIT:bad()
        obj=json.loads(payload,object_pairs_hook=pairs,parse_constant=lambda _:bad())
        if type(obj) is not dict or set(obj)!={'schema','character'} or type(obj['schema']) is not int or obj['schema']!=1:bad()
        args=convert(obj['character'],'CharacterPreview')
        p=m.CharacterPreview(source=SpreadsheetReference(source),workbook_title='Stored character',**args)
        if p.template.value!=template or utc(p.extracted_at)!=read_at:bad()
        # A source reference is stored once, privately in the registration row.
        # Reject a duplicated reference embedded in any normalized string.
        def strings(v):
            if type(v) is str:yield v
            elif type(v) is dict:
                for x in v.values():yield from strings(x)
            elif type(v) is list:
                for x in v:yield from strings(x)
        if any(source in s for s in strings(obj['character']) if s!=template and s!=read_at):bad()
        semantic(p);return p
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError,OverflowError,SheetsError):bad()


def encode(p):
    obj={'schema':1,'character':convert(p,'CharacterPreview',True)}
    try:payload=json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':'),sort_keys=True)
    except (ValueError,UnicodeError,OverflowError):bad()
    decode(payload,p.source.spreadsheet_id,p.template.value,utc(p.extracted_at))
    return payload
