import math
import threading
import time
import rolldice
from dragongear.config import Limits
from .expressions import validate
from .models import RollResult, RollRequest, IterativeRollResult

_RNG_LOCK = threading.RLock()
PRESETS = {'DnD 5e': (6, '4d6K3'), 'DnD 5e Easy': (6, '2d20K1'),
           'DnD 5e Daring': (6, '1d20'), 'DBU': (7, '1d8'), 'All-Star': (9, '2d4')}


class DiceService:
    def __init__(self, limits=Limits(), evaluator=None):
        self.limits = limits
        self.evaluator = evaluator or rolldice.roll_dice

    def _evaluate(self, original, expanded, comment):
        try:
            total, explanation = self.evaluator(expanded, functions=False)
            if type(total) not in (int, float) or not math.isfinite(total):
                raise ValueError()
            if not isinstance(explanation, str):
                raise ValueError()
        except Exception:
            raise ValueError('Invalid or unsupported dice expression/result.') from None
        return RollResult(original.strip(), expanded, total, explanation, comment)

    def roll(self, expression, comment=None):
        expanded, _ = validate(expression, self.limits)
        with _RNG_LOCK:
            return self._evaluate(expression, expanded, comment)

    def iterroll(self, expression, count, difficulty=None):
        if type(count) is not int or not 1 <= count <= self.limits.iterations:
            raise ValueError('Iteration count is outside safety limits.')
        if difficulty is not None and (type(difficulty) is not int or difficulty < 0):
            raise ValueError('Difficulty must be a nonnegative integer.')
        expanded, work = validate(expression, self.limits)
        if work * count > self.limits.work:
            raise ValueError('Command exceeds aggregate work limit.')
        difficulty = difficulty or None
        with _RNG_LOCK:
            results = tuple(self._evaluate(expression, expanded, None) for _ in range(count))
        return IterativeRollResult(results, sum(r.total for r in results), difficulty,
                                  sum(r.total >= difficulty for r in results) if difficulty is not None else None)

    def batchroll(self, requests):
        if not 1 <= len(requests) <= 25:
            raise ValueError('Batch requires 1–25 expression/label pairs.')
        prepared, work = [], 0
        for request in requests:
            if not isinstance(request.comment, str) or not request.comment.strip() or len(request.comment) > 256:
                raise ValueError('Each label must contain 1–256 characters.')
            expanded, cost = validate(request.expression, self.limits)
            work += cost
            prepared.append((request.expression, expanded, request.comment))
        if work > self.limits.work:
            raise ValueError('Command exceeds aggregate work limit.')
        with _RNG_LOCK:
            return tuple(self._evaluate(*args) for args in prepared)

    def reseed(self, seed=None, *, authorized=False):
        if seed is not None and not authorized:
            raise ValueError('Explicit seeds are owner-only.')
        if seed is not None and type(seed) is not int:
            raise ValueError('Seed must be an integer.')
        with _RNG_LOCK:
            rolldice.random.seed(time.time_ns() if seed is None else seed)

    def randchar(self, preset=None):
        name = preset if preset in PRESETS else 'DnD 5e'
        count, expression = PRESETS[name]
        return name, preset is not None and preset not in PRESETS, self.iterroll(expression, count)
