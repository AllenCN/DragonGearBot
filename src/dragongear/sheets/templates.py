"""Reconciled bounded structural predicates; never a formula evaluator."""
import re
from .models import CellRange, Detection, Missing, RenderMode

COMMON = frozenset(('Portrait', 'Creation', 'Sheet', 'Features', 'Combat', 'Inventory'))
DND = frozenset(('Spell Book', 'SpellListReference'))
SW = frozenset(('Force and Tech Powers', 'ForceAndTechPowerReference'))
PROBES = (('Combat', 'B31:E32'), ('Combat', 'K5:O9'), ('Combat', 'K22:P31'),
          ('Combat', 'K36:P37'), ('Creation', 'H5:J9'), ('Creation', 'A3:A9'),
          ('OtherReference', 'F1:H33'))
TEMPLATES = {'dnd5e_v0_1': 'D&D 5e', 'dnd5e_v0_2': 'D&D 5e',
             'sw5e_v0_1_1': 'SW5e', 'dbznd5e_v0_1': 'Stranger Worlds DBZ&D'}
META_LABELS = {('Creation',5,8):'Spells A', ('Creation',5,9):'Spells B',
               ('Creation',5,10):'Combined Lvl', ('Creation',7,8):'Pact Magic Lvl',
               ('Creation',7,9):'Slot Lvl', ('Creation',7,10):'Slots'}
SW_LABELS = {('Combat',5,11):'Forcecasting', ('Combat',9,11):'Temp Force Pt',
             ('Combat',9,12):'Force Pts', ('Combat',9,14):'Max Force Pts',
             ('Combat',9,15):'Max FP Adjust', ('Combat',27,11):'Techcasting',
             ('Combat',31,11):'Temp Tech Pt', ('Combat',31,12):'Tech Pts',
             ('Combat',31,14):'Max Tech Pts', ('Combat',31,15):'Max Tech Adj.',
             ('Creation',3,1):'Gestalt Classes:', ('Creation',5,1):'Gestalt Hit Die:',
             ('Creation',9,1):'Gestalt Subclasses:'}
DBZ_ANCHORS = {('Combat',22,11):'Spell Points', ('Combat',27,11):'Arts',
               ('Combat',31,2):'Battle Points:', ('Combat',32,2):'Power Level:'}
DBZ_LABELS = {**DBZ_ANCHORS, ('Combat',26,11):'Temp SP', ('Combat',26,12):'Current SP',
              ('Combat',26,14):'Max SP', ('Combat',26,15):'Max SP Adjust',
              ('Combat',31,11):'Energy', ('Combat',31,12):'Focus', ('Combat',31,13):'Soul',
              ('Combat',31,14):'Lookup', ('Combat',31,15):'Art Die',
              ('OtherReference',1,6):'Level', ('OtherReference',1,7):'Power Cost',
              ('OtherReference',13,6):'Level', ('OtherReference',13,7):'Spell Points',
              ('OtherReference',13,8):'Max Spell Lvl'}
CHECKBOXES = tuple(('Combat',r,c) for r in range(23,32)
                   for c in range(12, {23:15,24:14,25:14,26:14,27:14,28:13,29:13,30:12,31:12}[r]+1)
                   ) + tuple(('Combat',37,c) for c in range(11,16))
STRINGS = re.compile(r'"(?:[^"]|"")*"')
IDENTIFIER = re.compile(r"(?<![\w.$'])\b([A-Za-z_][A-Za-z0-9_.]*)(?![\w.$'])")
A1 = re.compile(r"(?<![\w.$'!])"
                r"(?:(?P<sheet>'(?:[^']|'')+'|[A-Za-z_][A-Za-z0-9_.]*)\s*!\s*)?"
                r'(?P<start>\$?[A-Za-z]{1,3}\$?[1-9][0-9]*)'
                r'(?:\s*:\s*(?P<end>\$?[A-Za-z]{1,3}\$?[1-9][0-9]*))?'
                r'(?![\w.$]|\s*[!(])')


def normalize(value):
    return ' '.join(value.casefold().split()) if isinstance(value,str) else ''


def level(value,expected):
    if type(value) in (int,float): return value==expected
    ordinal = f'{expected}' + {1:'st',2:'nd',3:'rd'}.get(expected,'th')
    return normalize(value) in (str(expected),f'level {expected}',f'{expected} level',ordinal,ordinal+' level')


class Markers:
    def __init__(self,values,formulas):
        self.values,self.formulas=values,formulas

    def captured(self,sheet,row,col,formula=False):
        return any(v.bounds.sheet==sheet and v.bounds.start_row<=row<=v.bounds.end_row
                   and v.bounds.start_column<=col<=v.bounds.end_column
                   for v in (self.formulas if formula else self.values))

    def at(self,sheet,row,col,formula=False):
        for value in self.formulas if formula else self.values:
            b=value.bounds
            if b.sheet==sheet and b.start_row<=row<=b.end_row and b.start_column<=col<=b.end_column:
                return value.at(row,col)
        return Missing.CELL

    def observed(self,*address):
        return self.captured(*address) and self.captured(*address,formula=True)

    def blank(self,*address):
        return self.observed(*address) and all(self.at(*address,formula=mode) in (Missing.CELL,None,'')
                                             for mode in (False,True))

    def literal(self,address,text):
        return self.observed(*address) and all(normalize(self.at(*address,formula=mode))==normalize(text)
                                               for mode in (False,True))

    def labels(self,labels):
        return all(self.literal(address,text) for address,text in labels.items())

    def formula(self,sheet,row,col,reference=None):
        address=(sheet,row,col)
        raw=self.at(*address,formula=True)
        valid=self.observed(*address) and isinstance(raw,str) and raw.startswith('=') and self.at(*address)!=raw
        if not valid or reference is None: return valid
        parts=self.parts(*address)
        return parts is not None and any(match['sheet'] is not None
            and match['sheet'].strip("'").replace("''", "'").casefold()==reference.casefold()
            for match in A1.finditer(parts[0]))

    def text(self,sheet,r1,c1,r2,c2):
        return ' '.join(normalize(self.at(sheet,r,c)) for r in range(r1,r2+1) for c in range(c1,c2+1))

    def parts(self,*address):
        if not self.formula(*address): return None
        raw=self.at(*address,formula=True)
        literals=tuple(s[1:-1].replace('""','"') for s in STRINGS.findall(raw))
        outside=STRINGS.sub(' ',raw)
        return None if '"' in outside else (outside,literals)

    def named(self,address,*names):
        parts=self.parts(*address)
        if parts is None: return False
        found=set()
        for match in IDENTIFIER.finditer(parts[0]):
            left,right=parts[0][:match.start()],parts[0][match.end():]
            if re.search(r'!\s*$',left) or re.match(r'\s*[!(]',right): continue
            if not re.fullmatch(r'[A-Za-z]{1,3}[1-9][0-9]*',match[1]): found.add(match[1].casefold())
        return all(name.casefold() in found for name in names)

    def function(self,address,name):
        parts=self.parts(*address)
        if parts is None: return False
        return any(not re.search(r'!\s*$',parts[0][:match.start()]) for match in
                   re.finditer(r'(?<![\w.$!])'+re.escape(name)+r'\s*\(',parts[0],re.I))

    def quoted(self,address,*texts,search=False):
        parts=self.parts(*address)
        if parts is None: return False
        literals=[s.casefold() for s in parts[1]]
        return all(any(re.search(r'\b'+re.escape(t.casefold())+r'\b',s) if search
                       else t.casefold()==s for s in literals) for t in texts)

    def ref(self,address,target,sheet=None):
        parts=self.parts(*address)
        if parts is None: return False
        target=target.replace('$','').upper()
        for match in A1.finditer(parts[0]):
            qualifier=match['sheet']
            if qualifier is not None: qualifier=qualifier.strip("'").replace("''", "'")
            if (qualifier.casefold() if qualifier else None)!=(sheet.casefold() if sheet else None): continue
            start=match['start'].replace('$','').upper()
            end=(match['end'] or '').replace('$','').upper()
            if (':' in target and target==start+':'+end) or (':' not in target and target in (start,end)): return True
        return False

    def checkbox(self,address):
        return self.observed(*address) and all(type(self.at(*address,formula=mode)) is bool for mode in (False,True))

    def integer(self,address,predicate):
        value,raw=self.at(*address),self.at(*address,formula=True)
        return (self.observed(*address) and type(value) is int and predicate(value)
                and ((type(raw) is int and predicate(raw)) or self.formula(*address)))


def regular_slots(m):
    return m.literal(('Combat',22,11),'Spell Slots') and all(m.observed('Combat',r,11)
            and all(level(m.at('Combat',r,11,formula=mode),r-22) for mode in (False,True)) for r in range(23,32))


def partial_upgrade(m):
    return (any(m.named(('Combat',r,16),'MulticlassSpellLvl') for r in range(23,32))
            or normalize(m.at('Combat',36,11)).startswith('pact magic spell slots -')
            or m.named(('Combat',36,11),'IsWarlock') or m.named(('Combat',36,11),'WarlockSlotLvl')
            or m.named(('Combat',37,16),'WarlockSlots')
            or any(m.literal(address,text) for address,text in META_LABELS.items()))


def upgraded(m):
    heading=normalize(m.at('Combat',36,11))
    return (all(m.named(('Combat',r,16),'MulticlassSpellLvl') for r in range(23,32))
            and heading.startswith('pact magic spell slots - ') and bool(heading[len('pact magic spell slots - '):])
            and m.named(('Combat',36,11),'IsWarlock','WarlockSlotLvl') and m.named(('Combat',37,16),'WarlockSlots')
            and m.labels(META_LABELS)
            and m.named(('Creation',6,8),'ClassA','ClassALvl') and m.named(('Creation',6,9),'ClassB','ClassBLvl')
            and m.ref(('Creation',6,10),'H6') and m.ref(('Creation',6,10),'I6')
            and m.function(('Creation',8,8),'INDIRECT') and m.ref(('Creation',8,8),'I9')
            and m.named(('Creation',8,9),'IsWarlock') and m.ref(('Creation',8,9),'I9')
            and m.named(('Creation',8,10),'IsWarlock') and m.ref(('Creation',8,10),'H8')
            and m.named(('Creation',9,8),'ClassA','ClassB') and m.quoted(('Creation',9,8),'Warlock',search=True)
            and m.named(('Creation',9,9),'IsWarlock','ClassA') and m.quoted(('Creation',9,9),'ClassALvl','ClassBLvl'))


def legacy(m):
    return (m.literal(('Combat',36,11),'Other')
            and all(m.blank('Combat',r,16) for r in (*range(23,32),37))
            and all(m.blank('Creation',r,c) for r in range(5,10) for c in range(8,11))
            and not partial_upgrade(m))


def stranger_worlds(m):
    return (m.labels(DBZ_LABELS)
            and m.ref(('Combat',32,4),'G6') and m.ref(('Combat',32,4),'C5','Sheet') and m.ref(('Combat',32,4),'E31')
            and m.ref(('Combat',22,12),'F2:G11','OtherReference')
            and m.named(('Combat',23,14),'SpellcasterLevel') and m.ref(('Combat',23,14),'F14:H33','OtherReference')
            and m.ref(('Combat',28,15),'N28')
            and all(m.integer(('OtherReference',r,6),lambda n,expected=r-2:n==expected)
                    and m.integer(('OtherReference',r,7),lambda n:n>=0) for r in range(2,12))
            and all(m.integer(('OtherReference',r,6),lambda n,expected=r-13:n==expected)
                    and m.integer(('OtherReference',r,7),lambda n:n>=0)
                    and m.integer(('OtherReference',r,8),lambda n:1<=n<=9) for r in range(14,34)))


def classify(workbook,values,formulas):
    tabs={t.title for t in workbook.tabs}
    if not COMMON<=tabs:
        if DND<=tabs and SW<=tabs: return Detection('ambiguous',None,None,('conflicting casting-family tabs',))
        return Detection('unsupported',None,None,('missing required common tabs',))
    m=Markers(values,formulas)
    dnd,sw=DND<=tabs,SW<=tabs
    slots=regular_slots(m)
    dbz=any(m.literal(address,text) for address,text in DBZ_ANCHORS.items())
    sw_heading=m.literal(('Combat',5,11),'Forcecasting') or m.literal(('Combat',27,11),'Techcasting')
    new=partial_upgrade(m)
    if ((dnd and sw) or (dbz and (slots or sw_heading or sw)) or (slots and (sw_heading or sw))
            or (sw_heading and dnd) or (new and (dbz or sw_heading or sw))):
        return Detection('ambiguous',None,None,('conflicting casting-family markers',))
    candidates=[]
    shared_dnd=dnd and slots and all(m.checkbox(address) for address in CHECKBOXES)
    if shared_dnd and legacy(m):
        candidates.append(('dnd5e_v0_1',('regular slot and boolean checkbox structure','literal Other heading','reserved capacity/metadata cells blank')))
    if shared_dnd and upgraded(m):
        candidates.append(('dnd5e_v0_2',('regular slot and checkbox structure','named regular/pact capacity references','complete caster/pact metadata linkage')))
    if sw and m.labels(SW_LABELS) and m.named(('Combat',6,14),'MaxForcePoints') and m.named(('Combat',28,14),'MaxTechPoints'):
        candidates.append(('sw5e_v0_1_1',('Force/Tech headings and pool labels','named maximum references','Gestalt structural labels')))
    if dnd and 'OtherReference' in tabs and stranger_worlds(m):
        candidates.append(('dbznd5e_v0_1',('SP/Arts and colon-terminated BP/PL labels','anchored local and cross-tab formulas','integer cost/progression reference tables')))
    if len(candidates)>1: return Detection('ambiguous',None,None,('multiple complete signatures',))
    if not candidates: return Detection('unsupported',None,None,('required structural evidence incomplete; no legacy fallback',))
    template,evidence=candidates[0]
    return Detection('recognized',TEMPLATES[template],template,evidence)


def _inspect_with_evidence(client,reference):
    workbook=client.metadata(reference)
    tabs={t.title:t for t in workbook.tabs}
    if not COMMON<=tabs.keys():
        status='ambiguous' if DND<=tabs.keys() and SW<=tabs.keys() else 'unsupported'
        evidence='conflicting casting-family tabs' if status=='ambiguous' else 'missing required common tabs'
        return workbook,Detection(status,None,None,(evidence,)),()
    ranges=[]
    for sheet,cells in PROBES:
        if sheet not in tabs: continue
        text=f"'{sheet}'!{cells}"
        bound,tab=CellRange.parse(text),tabs[sheet]
        if ((tab.rows is not None and bound.end_row>tab.rows)
                or (tab.columns is not None and bound.end_column>tab.columns)):
            continue  # unavailable evidence, never manufactured blanks
        ranges.append(text)
    if not ranges: return workbook,Detection('unsupported',None,None,('required probe evidence unavailable',)),()
    values=client.ranges(reference,ranges,RenderMode.VALUES)
    formulas=client.ranges(reference,ranges,RenderMode.FORMULAS)
    return workbook,classify(workbook,values,formulas),values


def inspect_workbook(client,reference):
    # Public selector-only interface and exact request behavior are preserved.
    workbook,detection,_=_inspect_with_evidence(client,reference)
    return workbook,detection
