"""Invented independent character records; no live IDs, formulas or people."""
from sheets_fixtures import fixture


def character_fixture(template='dnd5e_v0_1',populated=True,multiclass=False):
    t=fixture(template,populated=False)
    def put(sheet,row,col,value):t.cells[sheet,row,col]=value
    headers={
        ('Sheet',2,2):'Name',('Sheet',2,5):'Race',('Sheet',2,8):'Prof. Bonus',
        ('Sheet',4,2):'Size',('Sheet',5,2):'Level',('Sheet',5,4):'EXP',('Sheet',5,7):'To Next',
        ('Sheet',22,8):'Passives',('Sheet',9,8):'Saving Throws',
        ('Sheet',9,2):'Strength (STR)',('Sheet',9,4):'Dexterity (DEX)',('Sheet',9,6):'Constitution (CON)',
        ('Sheet',15,2):'Intelligence (INT)',('Sheet',15,4):'Wisdom (WIS)',('Sheet',15,6):'Charisma (CHA)',
        ('Combat',15,6):'Attributes and Saving Throws',('Combat',23,6):'Skills',
        ('Combat',5,6):'Character Health',('Combat',9,6):'Temp HP',('Combat',9,7):'Current HP',
        ('Combat',9,9):'Max HP',('Combat',9,10):'Max HP Adjust',
    }
    for row in (10,16):
        for col in (2,4,6):headers['Sheet',row,col]='Score';headers['Sheet',row,col+1]='Mod'
    for row in (14,20):
        for col in (2,4,6):headers['Sheet',row,col]='Save Prof.?'
    for row,label in zip((10,12,14,16,18,20),('STR','DEX','CON','INT','WIS','CHA')):headers['Sheet',row,8]=label
    for row,labels in [(4,('Prof. Bonus','Initiative','Walking Speed','Inspiration','AC')),
                       (16,('Attribute','Score','Adjust Score','Mod','Save')),
                       (24,('Skill','Attribute','Prof?','Adjust Total','Total'))]:
        for col,label in enumerate(labels,6):headers['Combat',row,col]=label
    for row,label in enumerate(('Strength','Dexterity','Constitution','Intelligence','Wisdom','Charisma'),17):headers['Combat',row,6]=label
    for address,label in headers.items():put(*address,label)
    t.extraction_headers=dict(headers)
    put('Sheet',2,3,'Mira "星" (Test)' if populated else None)
    put('Sheet',3,3,'PLAYER SENTINEL - never import')
    put('Sheet',3,6,'DISPLAY CLASS SENTINEL - never parse')
    put('Sheet',4,6,'DISPLAY SUBCLASS SENTINEL - never parse')
    put('Sheet',2,6,'Construct' if populated else None);put('Sheet',4,3,'Medium' if populated else None)
    put('Sheet',5,3,7 if populated else 1);put('Sheet',2,9,4)
    put('Sheet',5,5,1234 if populated else None);put('Sheet',5,8,55 if populated else None)
    if template=='sw5e_v0_1_1':
        t.extraction_headers.update({('Creation',3,1):'Gestalt Classes:',('Creation',9,1):'Gestalt Subclasses:'})
        for row,value in [(3,'Guardian'),(4,'Engineer'),(9,'Order'),(10,'Workshop')]:
            put('Creation',row,2,value if populated else None)
    else:
        for row,label in [(3,'Class:'),(4,'Subclass:'),(9,'Additional Class:'),(10,'Additional Subclass:')]:put('Creation',row,1,label)
        t.extraction_headers.update({('Creation',3,1):'Class:',('Creation',4,1):'Subclass:',
                                     ('Creation',9,1):'Additional Class:',('Creation',10,1):'Additional Subclass:'})
        put('Creation',3,2,'Scout (2024)' if populated else None)
        put('Creation',4,2,'Path "Dawn"' if populated else None)
        put('Creation',9,2,'Artificer' if populated and multiclass else None)
        put('Creation',10,2,'Maker' if populated and multiclass else None)
        put('Creation',10,4,4 if populated and multiclass else 7 if populated else 1)
        put('Creation',10,7,3)
    for index,(row,score,mod,save_row,save_col) in enumerate([(11,2,3,14,3),(11,4,5,14,5),(11,6,7,14,7),
                                                          (17,2,3,20,3),(17,4,5,20,5),(17,6,7,20,7)]):
        put('Sheet',row,score,11+index);put('Sheet',row,mod,index-1);put('Sheet',save_row,save_col,bool(index%2))
        put('Combat',17+index,7,17+index);put('Combat',17+index,8,99)
        put('Combat',17+index,9,7+index);put('Combat',17+index,10,27+index)
    names=['Acrobatics','Animal Handling','Arcana','Athletics','Deception','History','Insight','Intimidation',
           'Investigation','Medicine','Nature','Perception','Performance','Persuasion','Religion','Sleight of Hand','Stealth','Survival']
    if template=='sw5e_v0_1_1':names[2]='Technology';names[5]='Lore';names[14]='Piloting'
    for i,name in enumerate(names):
        row=i+25
        for col,value in [(6,name),(7,('STR','DEX','CON','INT','WIS','CHA')[i%6]),(8,('','Half','Prof','Expert')[i%4]),(9,1000),(10,35+i)]:put('Combat',row,col,value)
    for row in range(43,52):put('Combat',row,6,'Choose a custom skill');put('Combat',row,10,0)
    if populated:
        for col,value in [(6,'Star Cartography'),(7,'INT'),(8,'Expert'),(9,900),(10,23)]:put('Combat',43,col,value)
    for row,label,value in [(23,'Quiet Scan',19),(24,'Tempo',0)]:put('Sheet',row,8,label);put('Sheet',row,9,value)
    for col,value in [(6,4),(7,6),(8,35),(9,False),(10,18)]:put('Combat',1,col,value)
    for col,value in [(6,2),(7,23 if populated else 12),(9,31 if populated else 10),(10,9)]:put('Combat',6,col,value)
    if template=='dnd5e_v0_2':
        for row,count in zip(range(23,32),(4,3,3,3,3,2,2,1,1)):
            for col in range(12,12+count):put('Combat',row,col,False)
            put('Combat',row,16,0)
        if populated:
            put('Combat',23,16,2);put('Combat',23,12,True);put('Combat',23,14,True)
        put('Combat',37,16,2 if populated else 0);put('Creation',8,9,3 if populated else 0)
        if populated:put('Combat',37,11,True);put('Combat',37,13,True)
    if template=='sw5e_v0_1_1':
        for row,temporary,current,maximum,adjust in [(6,2,5,13,4),(28,1,6,17,5)]:
            for col,value in [(11,temporary),(12,current),(14,maximum),(15,adjust)]:put('Combat',row,col,value if populated else 0)
    if template=='dbznd5e_v0_1':
        for row,col,value in [(23,11,2),(23,12,4),(23,14,19),(23,15,8),(31,4,3),(31,5,12),(32,4,777),
                              (28,11,'C'),(28,12,'D+'),(28,13,'a-b'),(28,14,'Lookup Z'),(28,15,'2d6')]:
            put('Combat',row,col,value if populated else
                ('+1d6' if col==15 else 'B' if col==14 else 'C') if row==28 else 0)
    # Preserve the original synthetic formula anchors, but synchronize ordinary
    # literals (including newly supplied extraction headers) across both modes.
    for address,value in t.cells.items():
        raw=t.formula_cells.get(address)
        if not isinstance(raw,str) or not raw.startswith('='):t.formula_cells[address]=value
    return t
