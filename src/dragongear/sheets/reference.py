from dataclasses import dataclass, field
import re
from urllib.parse import urlsplit
from .errors import SheetsError, Category

ID = re.compile(r'[A-Za-z0-9_-]{1,256}', re.ASCII)


@dataclass(frozen=True)
class SpreadsheetReference:
    spreadsheet_id: str = field(repr=False)

    def __post_init__(self):
        if not isinstance(self.spreadsheet_id, str) or not ID.fullmatch(self.spreadsheet_id):
            raise SheetsError(Category.REFERENCE)


def parse_reference(value):
    if not isinstance(value, str) or len(value) > 4096:
        raise SheetsError(Category.REFERENCE)
    value = value.strip()
    if ID.fullmatch(value):
        return SpreadsheetReference(value)
    if any(ord(c) < 33 or ord(c) == 127 for c in value):
        raise SheetsError(Category.REFERENCE)
    try:
        url = urlsplit(value)
        if url.scheme != 'https' or url.netloc != 'docs.google.com':
            raise ValueError()
        match = re.fullmatch(r'/spreadsheets/d/([A-Za-z0-9_-]{1,256})(?:/(?:edit|view))?', url.path)
        if not match or match[1] == 'e':
            raise ValueError()
    except ValueError:
        raise SheetsError(Category.REFERENCE) from None
    return SpreadsheetReference(match[1])
