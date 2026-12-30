"""Entirely synthetic structures: no live IDs, records or copied formulas."""
from dragongear.sheets.models import CellRange
from dragongear.sheets.templates import COMMON, DND, SW


def fixture(template='dnd5e_v0_1', populated=False):
    tabs=set(COMMON)|(set(SW) if template=='sw5e_v0_1_1' else set(DND))
    if template=='dbznd5e_v0_1':tabs.add('OtherReference')
    values={};formulas={}
    def put(sheet,row,col,value,formula=None):
        values[sheet,row,col]=value
        formulas[sheet,row,col]=value if formula is None else formula
    if template.startswith('dnd5e'):
        put('Combat',22,11,'Spell Slots')
        for row,count in zip(range(23,32),(4,3,3,3,3,2,2,1,1)):
            number=row-22
            put('Combat',row,11,f'{number}'+{1:'st',2:'nd',3:'rd'}.get(number,'th'))
            for col in range(12,12+count):put('Combat',row,col,bool(populated and col%2))
        for col in range(11,16):put('Combat',37,col,bool(populated and col%2))
        put('Combat',36,11,'Other')
    if template=='dnd5e_v0_2':
        for row in range(23,32):
            put('Combat',row,16,0 if not populated else 2,'=IF(MulticlassSpellLvl>0,1,0)')
        put('Combat',36,11,'Pact Magic Spell Slots - N/A',
            '="Pact Magic Spell Slots - "&IF(IsWarlock,WarlockSlotLvl,"N/A")')
        put('Combat',37,16,0 if not populated else 2,'=WarlockSlots+0')
        for row,labels in [(5,('Spells A','Spells B','Combined Lvl')),
                           (7,('Pact Magic Lvl','Slot Lvl','Slots'))]:
            for col,label in enumerate(labels,8):put('Creation',row,col,label)
        for row,col,value,formula in [
            (6,8,0,'=IF(ClassA="Synthetic",ClassALvl,0)'),
            (6,9,0,'=IF(ClassB="Synthetic",ClassBLvl,0)'),
            (6,10,0,'=SUM(H6:I6)'), (8,8,0,'=INDIRECT(I9)'),
            (8,9,0,'=IF(IsWarlock,INDIRECT(I9),0)'),
            (8,10,0,'=IF(IsWarlock,H8,0)'),
            (9,8,False,'=OR(REGEXMATCH(ClassA,"(?i)Warlock"),REGEXMATCH(ClassB,"Warlock"))'),
            (9,9,'ClassALvl','=IF(IsWarlock,IF(ClassA="Warlock","ClassALvl","ClassBLvl"),"ClassALvl")')]:
            put('Creation',row,col,value,formula)
    if template=='sw5e_v0_1_1':
        for row,col,label in [(5,11,'Forcecasting'),(9,11,'Temp Force Pt'),
                              (9,12,'Force Pts'),(9,14,'Max Force Pts'),(9,15,'Max FP Adjust'),
                              (27,11,'Techcasting'),(31,11,'Temp Tech Pt'),(31,12,'Tech Pts'),
                              (31,14,'Max Tech Pts'),(31,15,'Max Tech Adj.')]:
            put('Combat',row,col,label)
        for row,label in [(3,'Gestalt Classes:'),(5,'Gestalt Hit Die:'),(9,'Gestalt Subclasses:')]:
            put('Creation',row,1,label)
        for row,name in [(6,'MaxForcePoints'),(28,'MaxTechPoints')]:
            put('Combat',row,11,0);put('Combat',row,12,7 if populated else 0)
            put('Combat',row,13,'/');put('Combat',row,14,11 if populated else 0,'='+name+'+0')
            put('Combat',row,15,0)
        put('Combat',23,16,'Synthetic power','=INDEX(SyntheticPowerLookup,A1)')
    if template=='dbznd5e_v0_1':
        for row,col,label in [(22,11,'Spell Points'),(27,11,'Arts'),(31,2,'Battle Points:'),
            (32,2,'Power Level:'),(26,11,'Temp SP'),(26,12,'Current SP'),(26,14,'Max SP'),
            (26,15,'Max SP Adjust'),(31,11,'Energy'),(31,12,'Focus'),(31,13,'Soul'),
            (31,14,'Lookup'),(31,15,'Art Die')]:put('Combat',row,col,label)
        put('Combat',32,4,0 if not populated else 123,'=G6*Sheet!C5+E31')
        put('Combat',22,12,0,'=SUM(OtherReference!F2:G11)')
        put('Combat',23,14,0,'=IF(SpellcasterLevel>0,SUM(OtherReference!F14:H33),0)')
        put('Combat',28,15,0,'=N28+0')
        put('Combat',31,4,3 if populated else 0);put('Combat',31,5,8 if populated else 0)
        for row,labels in [(1,('Level','Power Cost')),(13,('Level','Spell Points','Max Spell Lvl'))]:
            for col,label in enumerate(labels,6):put('OtherReference',row,col,label)
        for row in range(2,12):
            put('OtherReference',row,6,row-2);put('OtherReference',row,7,(row-2)*2)
        for row in range(14,34):
            put('OtherReference',row,6,row-13);put('OtherReference',row,7,(row-13)*3)
            put('OtherReference',row,8,min(9,(row-12)//2))
    metadata={'properties':{'title':'Renamed synthetic workbook'},'sheets':[
        {'properties':{'sheetId':i,'title':name,'hidden':name.endswith('Reference'),
                       'gridProperties':{'rowCount':100,'columnCount':30}}}
        for i,name in enumerate(sorted(tabs))]}
    return FakeTransport(metadata,values,formulas)


class FakeTransport:
    def __init__(self, metadata, values=None, formulas=None):
        self.data=metadata
        self.cells=values or {}
        self.formula_cells=formulas or {}
        self.calls=[]
        self.closed=False

    def metadata(self,**kwargs):
        self.calls.append(('metadata',kwargs))
        return self.data

    def values(self,**kwargs):
        self.calls.append(('values',kwargs))
        source=self.formula_cells if kwargs['valueRenderOption']=='FORMULA' else self.cells
        value_ranges=[]
        for name in kwargs['ranges']:
            bound=CellRange.parse(name)
            rows=[]
            for r in range(bound.start_row,bound.end_row+1):
                row=[source.get((bound.sheet,r,c),None) for c in range(bound.start_column,bound.end_column+1)]
                while row and row[-1] is None:row.pop()
                rows.append(row)
            while rows and not rows[-1]:rows.pop()
            value_ranges.append({'range':name,'majorDimension':'ROWS','values':rows})
        return {'valueRanges':value_ranges}

    def close(self):self.closed=True
