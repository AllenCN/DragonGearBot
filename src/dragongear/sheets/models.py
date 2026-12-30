from dataclasses import dataclass, field
from enum import Enum
import re
from .errors import SheetsError, Category


class RenderMode(str, Enum):
    VALUES = 'UNFORMATTED_VALUE'
    FORMULAS = 'FORMULA'


def column(text):
    n = 0
    for letter in text:
        n = n*26+ord(letter)-64
    return n


@dataclass(frozen=True)
class CellRange:
    sheet: str
    start_row: int
    start_column: int
    end_row: int
    end_column: int

    @classmethod
    def parse(cls, text):
        if not isinstance(text, str) or len(text) > 350:
            raise SheetsError(Category.REFERENCE)
        m = re.fullmatch(r"(?:'((?:[^']|''){1,256})'|([A-Za-z_][A-Za-z0-9_ ]{0,255}))!([A-Z]{1,3})([1-9][0-9]{0,6}):([A-Z]{1,3})([1-9][0-9]{0,6})", text)
        if not m:
            raise SheetsError(Category.REFERENCE)
        result = cls((m[1] or m[2]).replace("''", "'"),int(m[4]),column(m[3]),int(m[6]),column(m[5]))
        if any(ord(c)<32 or ord(c)==127 for c in result.sheet):
            raise SheetsError(Category.REFERENCE)
        if result.end_row < result.start_row or result.end_column < result.start_column or result.end_column > 18278:
            raise SheetsError(Category.REFERENCE)
        return result

    @property
    def cells(self):
        return (self.end_row-self.start_row+1)*(self.end_column-self.start_column+1)


@dataclass(frozen=True)
class Tab:
    sheet_id: int
    title: str
    hidden: bool
    rows: int | None
    columns: int | None


@dataclass(frozen=True)
class Workbook:
    title: str = field(repr=False)
    tabs: tuple[Tab, ...]


class Missing(Enum):
    CELL = 'missing'


@dataclass(frozen=True)
class RangeValues:
    bounds: CellRange
    rows: tuple[tuple[object, ...], ...] = field(repr=False)

    def at(self, row, col):
        r, c = row-self.bounds.start_row, col-self.bounds.start_column
        if not 0 <= r <= self.bounds.end_row-self.bounds.start_row or not 0 <= c <= self.bounds.end_column-self.bounds.start_column:
            raise IndexError('Cell outside requested bounds')
        return self.rows[r][c] if r < len(self.rows) and c < len(self.rows[r]) else Missing.CELL


@dataclass(frozen=True)
class Detection:
    status: str
    system: str | None
    template_id: str | None
    evidence: tuple[str, ...]
