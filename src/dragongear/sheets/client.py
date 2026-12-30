import math
import time
from .errors import Category, SheetsError
from .models import CellRange, RangeValues, RenderMode, Workbook, Tab
from .reference import SpreadsheetReference
from .transport import GoogleTransport

METADATA_FIELDS = 'properties(title),sheets(properties(sheetId,title,hidden,gridProperties(rowCount,columnCount)))'
MAX_RANGES = 16
MAX_CELLS = 512


def malformed():
    raise SheetsError(Category.RESPONSE)


class SheetsClient:
    def __init__(self, transport=None, sleep=time.sleep):
        self.transport = transport if transport is not None else GoogleTransport()
        self.sleep = sleep

    def _request(self, operation, **kwargs):
        for attempt in range(3):
            try:
                return operation(**kwargs)
            except SheetsError as error:
                if error.category not in (Category.TRANSIENT,Category.NETWORK) or attempt == 2:
                    raise
                self.sleep(0.25 * (2**attempt))

    def metadata(self, reference):
        if not isinstance(reference, SpreadsheetReference):
            raise SheetsError(Category.REFERENCE)
        data = self._request(self.transport.metadata, spreadsheetId=reference.spreadsheet_id,
                             includeGridData=False,fields=METADATA_FIELDS)
        if not isinstance(data,dict) or not isinstance(data.get('properties'),dict): malformed()
        title = data['properties'].get('title')
        sheets = data.get('sheets')
        if not isinstance(title,str) or len(title)>1024 or not isinstance(sheets,list) or not 1<=len(sheets)<=256: malformed()
        tabs=[]
        for sheet in sheets:
            if not isinstance(sheet,dict) or not isinstance(sheet.get('properties'),dict):malformed()
            p=sheet['properties']; grid=p.get('gridProperties',{})
            if not isinstance(grid,dict):malformed()
            if type(p.get('sheetId')) is not int or p['sheetId']<0:malformed()
            if not isinstance(p.get('title'),str) or not 1<=len(p['title'])<=256:malformed()
            hidden=p.get('hidden',False)
            if type(hidden) is not bool:malformed()
            if any(k in grid and (type(grid[k]) is not int or not 1<=grid[k]<=10_000_000) for k in ('rowCount','columnCount')):malformed()
            tabs.append(Tab(p['sheetId'],p['title'],hidden,grid.get('rowCount'),grid.get('columnCount')))
        if len({t.title for t in tabs})!=len(tabs) or len({t.sheet_id for t in tabs})!=len(tabs):malformed()
        return Workbook(title,tuple(tabs))

    def ranges(self, reference, ranges, mode=RenderMode.VALUES):
        if not isinstance(reference,SpreadsheetReference):raise SheetsError(Category.REFERENCE)
        if not isinstance(mode,RenderMode):raise SheetsError(Category.REFERENCE)
        if not isinstance(ranges,(tuple,list)) or not 1<=len(ranges)<=MAX_RANGES:raise SheetsError(Category.REFERENCE)
        bounds=[CellRange.parse(r) for r in ranges]
        if sum(b.cells for b in bounds)>MAX_CELLS:raise SheetsError(Category.REFERENCE)
        if len(set(ranges))!=len(ranges):raise SheetsError(Category.REFERENCE)
        for i,a in enumerate(bounds):
            for b in bounds[i+1:]:
                if a.sheet==b.sheet and max(a.start_row,b.start_row)<=min(a.end_row,b.end_row) and max(a.start_column,b.start_column)<=min(a.end_column,b.end_column):raise SheetsError(Category.REFERENCE)
        data=self._request(self.transport.values, spreadsheetId=reference.spreadsheet_id,ranges=list(ranges),
                           valueRenderOption=mode.value,majorDimension='ROWS',fields='valueRanges(range,majorDimension,values)')
        if not isinstance(data,dict) or not isinstance(data.get('valueRanges'),list) or len(data['valueRanges'])!=len(bounds):malformed()
        results=[]
        for value,bound in zip(data['valueRanges'],bounds):
            if not isinstance(value,dict) or value.get('majorDimension')!='ROWS':malformed()
            try: returned=CellRange.parse(value.get('range'))
            except SheetsError:malformed()
            if returned!=bound:malformed()
            # Missing values key is the documented Google representation of a
            # fully empty range; missing valueRanges is not an empty workbook.
            rows=value.get('values',[])
            if not isinstance(rows,list) or len(rows)>bound.end_row-bound.start_row+1:malformed()
            for row in rows:
                if not isinstance(row,list) or len(row)>bound.end_column-bound.start_column+1:malformed()
                for cell in row:
                    if cell is not None and type(cell) not in (str,int,float,bool):malformed()
                    if isinstance(cell,str) and len(cell)>4096:malformed()
                    if type(cell) in (int,float):
                        try:valid=math.isfinite(cell)
                        except OverflowError:valid=False
                        if not valid:malformed()
            results.append(RangeValues(bound,tuple(tuple(r) for r in rows)))
        return tuple(results)

    def close(self):
        self.transport.close()
