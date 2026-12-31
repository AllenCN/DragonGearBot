"""Pure field extraction from validated read results; no network or persistence."""
from datetime import timezone
from .fields import ABILITIES, HEADERS
from .models import (Ability, Arts, Availability, CharacterPreview, ClassTrack, Combat,
    DbzResources, DndResources, Health, IssueCode, Passive, PactLevel, PointPool, Progression,
    Readiness, Severity, Skill, SlotPool, SwResources, System, Template, Tier)
from .validation import Reader, blank, normalize


def classes(r,template,level):
    sw=template is Template.SW
    r.headers({('Creation',3,1):'Gestalt Classes:',('Creation',9,1):'Gestalt Subclasses:'} if sw else {
        ('Creation',3,1):'Class:',('Creation',4,1):'Subclass:',
        ('Creation',9,1):'Additional Class:',('Creation',10,1):'Additional Subclass:'})
    tracks=[]
    positions=((3,9,None),(4,10,None)) if sw else ((3,4,4),(9,10,7))
    for index,(name_row,sub_row,level_col) in enumerate(positions):
        name=r.text(('Creation',name_row,2),identity=True)
        if name is None:
            if index==0 or sw:r.issue(IssueCode.IDENTITY,('Creation',name_row,2),Severity.IDENTITY)
            continue
        subclass=r.text(('Creation',sub_row,2),limit=160)
        own_level=None
        if not sw:
            cell=('Creation',10,level_col)
            if blank(r.at(cell)):
                r.issue(IssueCode.IDENTITY,cell,Severity.IDENTITY)
            else:own_level=r.number(cell,required=True,integral=True,positive=True)
        tracks.append(ClassTrack(name,subclass,own_level,sw,index==0))
    if sw:mode=Progression.GESTALT if len(tracks)==2 else Progression.INCOMPLETE
    elif not tracks or not tracks[0].primary or any(t.level is None for t in tracks):mode=Progression.INCOMPLETE
    else:mode=Progression.MULTI if len(tracks)==2 else Progression.SINGLE
    if not sw and mode is not Progression.INCOMPLETE and sum(t.level for t in tracks)!=level:
        r.issue(IssueCode.CLASS_SUM,('Sheet',5,3))
    return tuple(tracks),mode


def skills(r):
    result=[];seen=set();tiers={'':Tier.NONE,'half':Tier.HALF,'prof':Tier.PROFICIENT,'expert':Tier.EXPERT}
    for row in range(25,52):
        custom=row>42;name_address=('Combat',row,6);ability_address=('Combat',row,7)
        name_raw,ability_raw=r.at(name_address),r.at(ability_address)
        instruction=(custom and normalize(name_raw)=={
            43:'here is',44:'where you',45:'can enter',46:'custom',47:'skills',
            48:'as',49:'desired',50:'or',51:'needed'}.get(row))
        if instruction:
            def unused(value):
                return blank(value) or (isinstance(value,str) and not value.strip())
            tier,adjust,total=(r.at(('Combat',row,col)) for col in (8,9,10))
            if (all(unused(value) for value in (ability_raw,tier,adjust)) and
                    (blank(total) or (type(total) in (int,float) and total==0))):
                continue
            # A configured instructional name follows ordinary validation; it
            # must never be swallowed by the older no-ability placeholder path.
            if unused(ability_raw):
                invalid_tier=not unused(tier) and not (isinstance(tier,str) and normalize(tier) in tiers)
                r.issue(IssueCode.TIER if invalid_tier else IssueCode.CUSTOM,
                        ('Combat',row,8) if invalid_tier else name_address)
                continue
        if custom and blank(ability_raw):
            placeholder=normalize(name_raw).startswith(('add ','enter ','select ','choose ','custom skill'))
            tier=r.at(('Combat',row,8));total=r.at(('Combat',row,10))
            configured=(not blank(name_raw) or not blank(tier) or
                        (not blank(total) and not (type(total) in (int,float) and total==0)))
            if configured and not placeholder:
                r.issue(IssueCode.CUSTOM,name_address)
            continue
        name=r.text(name_address,limit=96,required=not custom)
        ability=normalize(ability_raw).upper()
        tier_raw=r.at(('Combat',row,8))
        tier_text='' if blank(tier_raw) else normalize(tier_raw)
        valid_tier=blank(tier_raw) or (isinstance(tier_raw,str) and tier_text in tiers)
        if name is None or ability not in ('STR','DEX','CON','INT','WIS','CHA') or not valid_tier:
            if not custom:r.fail(IssueCode.TIER if not valid_tier else IssueCode.REQUIRED,('Combat',row,8 if not valid_tier else 7))
            r.issue(IssueCode.TIER if not valid_tier else IssueCode.CUSTOM,('Combat',row,8 if not valid_tier else 6));continue
        total=r.number(('Combat',row,10),required=not custom,integral=True)
        if total is None:continue
        key=normalize(name)
        if key in seen:r.fail(IssueCode.DUPLICATE,name_address)
        seen.add(key);result.append(Skill(name,ability,tiers[tier_text],total,row,custom))
    return tuple(result)


def point_pool(r,temp,current,maximum,adjust=None):
    t=r.number(temp) if temp else None
    c,m=r.number(current),r.number(maximum)
    a=r.number(adjust) if adjust else None
    available=c is not None and m is not None and (temp is None or t is not None)
    if available and (c<0 or m<0 or (t is not None and t<0) or c>m):
        r.issue(IssueCode.INCONSISTENT,current);available=False
    return PointPool(t,c,m,a,Availability.REPORTED if available else Availability.UNAVAILABLE)


def slot_pool(r,row,physical,level,legacy=False,pact=False):
    states=tuple(r.at(('Combat',row,c)) for c in physical)
    if not all(type(v) is bool for v in states):
        r.issue(IssueCode.BOOLEAN,('Combat',row,physical[0]))
        return SlotPool(level,None,None,None,None,None,Availability.UNAVAILABLE)
    marked=sum(states)
    if legacy:return SlotPool(level,states,marked,None,None,None,Availability.UNKNOWN)
    capacity=r.number(('Combat',row,16),integral=True)
    if capacity is None or not 0<=capacity<=len(states):
        r.issue(IssueCode.CAPACITY,('Combat',row,16))
        return SlotPool(level,states,marked,None,None,None,Availability.UNAVAILABLE)
    if any(states[capacity:]):r.issue(IssueCode.OUTSIDE,('Combat',row,16))
    if pact:
        raw=r.at(('Creation',8,9))
        valid_zero=(type(raw) in (int,float) and raw==0) or normalize(raw)=='n/a'
        slot_level=(r.number(('Creation',8,9),integral=True) if capacity>0 else
                    PactLevel.NOT_APPLICABLE if normalize(raw)=='n/a' else 0 if valid_zero else None)
        if slot_level is None or (capacity>0 and not 1<=slot_level<=5):
            r.issue(IssueCode.PACT_LEVEL,('Creation',8,9))
            return SlotPool(None,states,marked,capacity,None,None,Availability.UNAVAILABLE)
        level=slot_level
    expended=sum(states[:capacity])
    return SlotPool(level,states,marked,capacity,expended,capacity-expended,Availability.REPORTED)


def dnd_resources(r,template):
    legacy=template is Template.LEGACY
    if legacy:r.issue(IssueCode.LEGACY_CAPACITY,('Combat',22,11),Severity.LIMITATION)
    regular=tuple(slot_pool(r,level+22,tuple(range(12,12+count)),level,legacy=legacy)
                  for level,count in enumerate((4,3,3,3,3,2,2,1,1),1))
    pact=None if legacy else slot_pool(r,37,tuple(range(11,16)),None,pact=True)
    return DndResources(regular,not legacy,pact)


def sw_resources(r,template):
    return SwResources(point_pool(r,('Combat',6,11),('Combat',6,12),('Combat',6,14),('Combat',6,15)),
                       point_pool(r,('Combat',28,11),('Combat',28,12),('Combat',28,14),('Combat',28,15)))


def dbz_resources(r,template):
    return DbzResources(point_pool(r,('Combat',23,11),('Combat',23,12),('Combat',23,14),('Combat',23,15)),
        point_pool(r,None,('Combat',31,4),('Combat',31,5)),r.number(('Combat',32,4)),
        Arts(*(r.rank(('Combat',28,c)) for c in range(11,15)),r.text(('Combat',28,15),limit=64)))


RESOURCE_EXTRACTORS={Template.LEGACY:dnd_resources,Template.UPGRADED:dnd_resources,
                     Template.SW:sw_resources,Template.DBZ:dbz_resources}


def extract_character(workbook,detection,values,source,extracted_at):
    """Pure operation; only validated unformatted read results are accepted."""
    template=Template(detection.template_id)
    if detection.status!='recognized':raise ValueError('Extraction requires a recognized template')
    if extracted_at.tzinfo is None or extracted_at.utcoffset() is None:raise ValueError('Clock must be timezone-aware')
    r=Reader(values);r.headers(HEADERS)
    name=r.text(('Sheet',2,3),identity=True)
    if name is None:r.issue(IssueCode.IDENTITY,('Sheet',2,3),Severity.IDENTITY)
    level=r.number(('Sheet',5,3),required=True,integral=True,positive=True)
    proficiency=r.number(('Sheet',2,9),required=True,integral=True)
    tracks,progression=classes(r,template,level)
    abilities=tuple(Ability(code,r.number(('Sheet',row,score),integral=True),
        r.number(('Sheet',row,mod),integral=True),r.number(('Combat',combat_row,7),required=True,integral=True),
        r.number(('Combat',combat_row,9),required=True,integral=True),r.number(('Combat',combat_row,10),required=True,integral=True),
        r.boolean(('Sheet',save_row,save_col),required=True))
        for code,_,row,score,mod,save_row,save_col,combat_row in ABILITIES)
    skill_rows=skills(r)
    passives=[]
    for row in range(23,27):
        if blank(r.at(('Sheet',row,8))) and blank(r.at(('Sheet',row,9))):continue
        label=r.text(('Sheet',row,8),limit=80);value=r.number(('Sheet',row,9))
        if label is not None and value is not None:passives.append(Passive(label,value))
    hp=Health(r.number(('Combat',6,6),required=True),r.number(('Combat',6,7),required=True),
              r.number(('Combat',6,9),required=True),r.number(('Combat',6,10)))
    if hp.current>hp.maximum or min(hp.temporary,hp.current,hp.maximum)<0:r.issue(IssueCode.INCONSISTENT,('Combat',6,7))
    combat=Combat(r.number(('Combat',1,7),required=True,integral=True),r.number(('Combat',1,10),required=True,integral=True),
        r.number(('Combat',1,8),required=True),r.boolean(('Combat',1,9),required=True),
        r.number(('Combat',1,6),integral=True),hp)
    if combat.reported_proficiency is not None and combat.reported_proficiency!=proficiency:r.issue(IssueCode.INCONSISTENT,('Combat',1,6))
    if combat.walking_speed<0:r.issue(IssueCode.INCONSISTENT,('Combat',1,8))
    resources=RESOURCE_EXTRACTORS[template](r,template)
    race=r.text(('Sheet',2,6),identity=False);size=r.text(('Sheet',4,3),limit=64)
    experience=r.number(('Sheet',5,5));next_level=r.number(('Sheet',5,8))
    for address,value in [(('Sheet',5,5),experience),(('Sheet',5,8),next_level)]:
        if value is not None and value<0:r.issue(IssueCode.INCONSISTENT,address)
    readiness=Readiness.INCOMPLETE if any(i.severity is Severity.IDENTITY for i in r.issues) else Readiness.READY
    return CharacterPreview(source,workbook.title,System(detection.system),template,readiness,progression,
        name,race,size,tracks,level,experience,next_level,proficiency,abilities,skill_rows,tuple(passives),
        combat,resources,extracted_at.astimezone(timezone.utc),tuple(r.issues))
