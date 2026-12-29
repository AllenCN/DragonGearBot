from dataclasses import dataclass


@dataclass(frozen=True)
class RollRequest:
    expression: str
    comment: str


@dataclass(frozen=True)
class RollResult:
    original_expression: str
    expanded_expression: str
    total: int | float
    raw_explanation: str
    comment: str | None = None


@dataclass(frozen=True)
class IterativeRollResult:
    results: tuple[RollResult, ...]
    total: int | float
    difficulty: int | None
    successes: int | None
