"""Pure scalar/header validation. Errors contain codes/addresses, never cell data."""
import math
import re
import unicodedata
from dragongear.sheets.models import Missing
from .models import CharacterDataError, Issue, IssueCode, Severity


def normalize(value):
    return ' '.join(value.casefold().split()) if isinstance(value,str) else ''


def blank(value):
    return value is Missing.CELL or value is None or value == ''


def address_text(address):
    sheet,row,col=address
    letters=''
    while col:
        col,rem=divmod(col-1,26);letters=chr(65+rem)+letters
    return f'{sheet}!{letters}{row}'


class Reader:
    def __init__(self, ranges):
        self.ranges=tuple(ranges)
        self.issues=[]

    def at(self,address):
        sheet,row,col=address
        for values in self.ranges:
            b=values.bounds
            if b.sheet==sheet and b.start_row<=row<=b.end_row and b.start_column<=col<=b.end_column:
                return values.at(row,col)
        return Missing.CELL

    def issue(self,code,address,severity=Severity.WARNING):
        item=Issue(code,address_text(address) if isinstance(address,tuple) else address,severity)
        if len(self.issues)>=128:
            raise CharacterDataError((Issue(IssueCode.REQUIRED,'preview issue budget',Severity.ERROR),))
        self.issues.append(item)

    def fail(self,code,address):
        raise CharacterDataError((Issue(code,address_text(address),Severity.ERROR),))

    def headers(self,headers):
        problems=tuple(Issue(IssueCode.STRUCTURE,address_text(a),Severity.ERROR)
                       for a,text in headers.items() if normalize(self.at(a))!=normalize(text))
        if problems:raise CharacterDataError(problems)

    def number(self,address,*,required=False,integral=False,positive=False):
        value=self.at(address)
        valid=type(value) in (int,float)
        if valid:
            try:valid=math.isfinite(value)
            except OverflowError:valid=False
        if valid and integral:valid=(type(value) is int or value.is_integer())
        if valid and positive:valid=value>0
        if not valid:
            code=IssueCode.REQUIRED if blank(value) else IssueCode.NUMBER
            if required:self.fail(code,address)
            self.issue(IssueCode.OPTIONAL if blank(value) else code,address)
            return None
        return int(value) if integral else value

    def boolean(self,address,*,required=False):
        value=self.at(address)
        if type(value) is bool:return value
        if required:self.fail(IssueCode.BOOLEAN,address)
        self.issue(IssueCode.BOOLEAN,address)
        return None

    def text(self,address,*,limit=128,required=False,identity=False):
        value=self.at(address)
        if blank(value) or (isinstance(value,str) and not value.strip()):
            if required:self.fail(IssueCode.REQUIRED,address)
            if not identity:self.issue(IssueCode.OPTIONAL,address)
            return None
        valid=isinstance(value,str) and len(value)<=limit
        if valid:
            leading=re.sub(r"^[\s']+",'',value)
            valid=not (leading.startswith('=') or re.match(r'^#(?:REF!|VALUE!|N/A|DIV/0!|NAME\?|NUM!|NULL!|ERROR!|SPILL!)',leading,re.I)
                       or re.search(r'[A-Za-z][A-Za-z0-9+.-]*://',value)
                       or re.search(r'\b[^\s@]+@[^\s@]+\.[A-Za-z]{2,}\b',value))
            valid=valid and not any(unicodedata.category(c)[0]=='C' and c not in '\n\r\t' for c in value)
        if not valid:
            if required or identity:self.fail(IssueCode.TEXT,address)
            self.issue(IssueCode.TEXT,address);return None
        return value  # preserve meaningful Unicode, punctuation and whitespace

    def rank(self,address):
        value=self.text(address,limit=64)
        if value is not None and not any(c.isalpha() for c in value):
            self.issue(IssueCode.TEXT,address)
            return None
        return value
