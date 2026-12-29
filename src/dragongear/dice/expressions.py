"""Fail-closed lexical safety gate, never an expression evaluator.

The library alone parses and evaluates arithmetic. Every character and every
dice term must pass this gate before it can reach that library.
"""
import re
from dragongear.config import Limits

ALIASES = dict(std='1d20', adv='2d20K1', dis='2d20k1', reg='1d10', best='2d10K1', worst='2d10k1')
ALIAS = re.compile(r'\b(' + '|'.join(ALIASES) + r')\b')
TERM = re.compile(r'(\d*)[dD](\d+)(?:([Kkr])([<>]?)(\d*))?')
TOKEN = re.compile(r'(?:\d*[dD]\d+(?:[Kkr][<>]?\d*)?|\d+(?:\.\d+)?|\.\d+|[()+*/%\-])')


def expand(expression):
    return ALIAS.sub(lambda m: ALIASES[m[0]], expression.strip())


def split_comment(text):
    expression, separator, comment = text.partition('#')
    return expression.strip(), comment if separator else None


def validate(expression: str, limits: Limits):
    if not isinstance(expression, str) or not expression.strip() or len(expression) > limits.length:
        raise ValueError('Expression is empty or too long.')
    expanded = expand(expression)
    if len(expanded) > limits.length:
        raise ValueError('Expanded expression is too long.')
    # Match library whitespace normalization, including whitespace inside dice.
    compact = ''.join(expanded.split())
    if any(x in compact for x in ('**', '^', '!', 'R', 'X', 'x')):
        raise ValueError('Powers, explosions, repeated rerolls and drop operators are disabled in Phase 1A.')
    pos, dice, work = 0, 0, 0
    while pos < len(compact):
        match = TOKEN.match(compact, pos)
        if not match:
            raise ValueError('Unsupported dice syntax.')
        token = match[0]
        term = TERM.fullmatch(token)
        if term:
            count, sides = int(term[1] or 1), int(term[2])
            if not 1 <= count <= limits.dice or not 1 <= sides <= limits.sides:
                raise ValueError('Dice count or sides exceed safety limits.')
            modifier, comparison, value = term[3], term[4], term[5]
            if modifier in ('K', 'k'):
                if comparison or not 1 <= int(value or 1) < count:
                    raise ValueError('Keep requires 1 through count-1 dice.')
            elif modifier == 'r':
                n = int(value or 1)
                valid = (0 < n < sides if comparison == '>' else
                         1 < n <= sides if comparison == '<' else 0 < n <= sides)
                if not valid:
                    raise ValueError('Invalid single-reroll predicate.')
            dice += count
            work += count * (2 if modifier == 'r' else 1)
        pos = match.end()
    if dice > limits.dice or work > limits.work:
        raise ValueError('Expression exceeds aggregate dice/work limits.')
    return expanded, work
