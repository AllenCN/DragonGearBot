"""Explicit contract field addresses, including the supplied anchor clarification."""
ABILITIES = (
    ('STR','Strength',11,2,3,14,3,17), ('DEX','Dexterity',11,4,5,14,5,18),
    ('CON','Constitution',11,6,7,14,7,19), ('INT','Intelligence',17,2,3,20,3,20),
    ('WIS','Wisdom',17,4,5,20,5,21), ('CHA','Charisma',17,6,7,20,7,22),
)
HEADERS = {
    ('Sheet',2,2):'Name', ('Sheet',2,5):'Race', ('Sheet',2,8):'Prof. Bonus',
    ('Sheet',4,2):'Size', ('Sheet',5,2):'Level', ('Sheet',5,4):'EXP', ('Sheet',5,7):'To Next',
    ('Sheet',22,8):'Passives', ('Sheet',9,8):'Saving Throws',
    ('Combat',15,6):'Attributes and Saving Throws', ('Combat',23,6):'Skills',
    ('Combat',5,6):'Character Health', ('Combat',9,6):'Temp HP', ('Combat',9,7):'Current HP',
    ('Combat',9,9):'Max HP', ('Combat',9,10):'Max HP Adjust',
}
for row,labels in [(4,('Prof. Bonus','Initiative','Walking Speed','Inspiration','AC')),
                   (16,('Attribute','Score','Adjust Score','Mod','Save')),
                   (24,('Skill','Attribute','Prof?','Adjust Total','Total'))]:
    HEADERS.update({('Combat',row,c):label for c,label in enumerate(labels,6)})
for code,name,row,score,mod,save_row,save_col,combat_row in ABILITIES:
    HEADERS['Sheet',row-2,score]=f'{name} ({code})'
    HEADERS['Sheet',row-1,score]='Score'
    HEADERS['Sheet',row-1,mod]='Mod'
    HEADERS['Sheet',save_row,save_col-1]='Save Prof.?'
    HEADERS['Combat',combat_row,6]=name
for row,code in zip(range(10,21,2),('STR','DEX','CON','INT','WIS','CHA')):
    HEADERS['Sheet',row,8]=code

EXTRACTION_PROBES = (
    ('Sheet','B2:I5'), ('Sheet','B9:I20'), ('Sheet','H22:I26'),
    ('Creation','A3:B4'), ('Creation','A9:B10'), ('Creation','D10:G10'),
    ('Combat','F1:J9'), ('Combat','F15:J51'),
)
