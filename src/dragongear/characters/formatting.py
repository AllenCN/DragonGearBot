"""Local bounded display only. No exports/logging and no cell/formula dumps."""
import re
import unicodedata
from enum import Enum
from .models import DndResources, SwResources, Readiness

OUTPUT_LIMIT=65536


def text(value,limit=160):
    if value is None:return 'unavailable'
    value=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',str(value))
    value=''.join(' ' if unicodedata.category(c)[0] in ('C','Z') else c for c in value)
    value=re.sub(r'[A-Za-z][A-Za-z0-9+.-]*://[^\s]+','[link omitted]',value)
    value=re.sub(r'\b[^\s@]+@[^\s@]+\.[A-Za-z]{2,}\b','[address omitted]',value)
    return value if len(value)<=limit else value[:limit]+' … [display truncated]'


def number(value):
    return 'unknown/unavailable' if value is None else value.value if isinstance(value,Enum) else str(value)


def pool(label,value):
    return (f'{label} [{value.availability.value}]: temp {number(value.temporary)}, current {number(value.current)}, '
            f'max {number(value.maximum)}; max adjustment metadata {number(value.maximum_adjustment)}')


def slots(label,value):
    return (f'{label} [{value.availability.value}]: capacity {number(value.capacity)}, '
            f'expended {number(value.expended)}, remaining {number(value.remaining)}; '
            f'physical boxes marked expended {number(value.marked_expended)}')


def render_preview(p):
    def show(value,limit=160):
        return text(value.replace(p.source.spreadsheet_id,'[reference redacted]') if isinstance(value,str) else value,limit)
    lines=[f'Spreadsheet: {show(p.workbook_title)}',f'System: {p.system.value}',f'Template ID: {p.template.value}',
        'Detection status: recognized',f'Preview readiness: {p.readiness.value}',
        'Character status: Preview only — identity incomplete' if p.readiness is Readiness.INCOMPLETE else
        'Character status: Ready for future registration review — not registered',
        f'Name: {show(p.name) if p.name is not None else "identity not populated"}',
        f'Race/species: {show(p.race)}; Size: {show(p.size)}',
        f'Progression: {p.progression.value}; Character level: {p.level}; Proficiency: {p.proficiency}',
        f'XP: {number(p.experience)}; To next (reported): {number(p.experience_to_next)}']
    for i,c in enumerate(p.classes,1):
        lines.append(f'Class track {i} ({"primary" if c.primary else "additional"}): {show(c.name)}; subclass {show(c.subclass)}; '+
                     (f'shared character level {p.level}' if c.shared_level else f'reported class level {number(c.level)}'))
    for a in p.abilities:
        lines.append(f'{a.code}: base score/mod {number(a.base_score)}/{number(a.base_modifier)}; '
                     f'effective score/mod {a.effective_score}/{a.effective_modifier}; effective save {a.save_bonus}; save proficient {a.save_proficient}')
    for skill in p.skills:
        lines.append(f'Skill {show(skill.name,96)} ({skill.ability}, {skill.tier.value}): effective total {skill.total}')
    for passive in p.passives:lines.append(f'Passive {show(passive.name,80)}: {passive.value}')
    c=p.combat;hp=c.health
    lines += [f'Initiative: {c.initiative}; AC: {c.armor_class}; Walking speed: {c.walking_speed}; Inspiration: {c.inspiration}',
              f'HP: temp {hp.temporary}; current {hp.current}; adjusted max {hp.maximum}; max adjustment metadata {number(hp.maximum_adjustment)}']
    resources=p.resources
    if isinstance(resources,DndResources):
        lines.extend(slots(f'Regular level {s.spell_level}',s) for s in resources.regular)
        if resources.pact_supported:
            lines.append(slots('Pact Magic',resources.pact));lines.append(f'Pact slot level (reported): {number(resources.pact.spell_level)}')
        else:lines.append('Pact Magic capability: absent in legacy profile; generic Other is not treated as Pact')
    elif isinstance(resources,SwResources):lines.extend([pool('Force Points',resources.force),pool('Tech Points',resources.tech)])
    else:
        arts=resources.arts
        lines.extend([pool('Spell Points',resources.spell_points),pool('Battle Points (current / maximum orientation)',resources.battle_points),
            f'Power Level (sheet-reported): {number(resources.power_level)}',
            f'Arts ranks Energy/Focus/Soul: {show(arts.energy,64)}/{show(arts.focus,64)}/{show(arts.soul,64)}; lookup rank {show(arts.lookup_rank,64)}; die text {show(arts.die_text,64)} (inert)'])
    lines += [f'Successful read timestamp: {p.extracted_at.isoformat()}', 'Access: Read-only',
              'Persistence: Not implemented / no data saved']
    # Core numeric lines are always retained. Bounded fields/collections keep
    # this section below the output budget even for 309-digit finite integers.
    core='\n'.join(lines)
    if len(core)>OUTPUT_LIMIT:raise RuntimeError('Preview output invariant exceeded')
    warnings=[f'Issue [{i.severity.value}] {i.code.value}: {i.field}' for i in p.issues]
    shown=0
    for line in warnings[:20]:
        if len(core)+len(line)+1>OUTPUT_LIMIT-100:break
        core+='\n'+line
        shown+=1
    if shown<len(warnings):core+=f'\n[Issue display truncated: {len(warnings)-shown} more; normalized issues retained in memory]'
    return core
