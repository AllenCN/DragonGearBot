"""Bounded transient orchestration; caller owns the client and its lifetime."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from dragongear.sheets.models import CellRange, RenderMode, Workbook, Detection
from dragongear.sheets.reference import SpreadsheetReference, parse_reference
from dragongear.sheets.templates import _inspect_with_evidence
from .fields import EXTRACTION_PROBES
from .extractors import extract_character
from .models import CharacterPreview, CharacterDataError, Issue, IssueCode, Severity, Template


@dataclass(frozen=True)
class PreviewOutcome:
    workbook: Workbook = field(repr=False)
    detection: Detection
    character: CharacterPreview | None = field(repr=False)


def preview_workbook(client,reference,*,clock=None):
    reference=reference if isinstance(reference,SpreadsheetReference) else parse_reference(reference)
    workbook,detection,markers=_inspect_with_evidence(client,reference)
    if detection.status!='recognized':return PreviewOutcome(workbook,detection,None)
    tabs={t.title:t for t in workbook.tabs};ranges=[];missing=[]
    for sheet,cells in EXTRACTION_PROBES:
        if detection.template_id==Template.SW.value and (sheet,cells)==('Creation','D10:G10'):continue
        text=f"'{sheet}'!{cells}";bound=CellRange.parse(text);tab=tabs.get(sheet)
        if tab is None or (tab.rows is not None and bound.end_row>tab.rows) or (tab.columns is not None and bound.end_column>tab.columns):
            missing.append(Issue(IssueCode.REQUIRED,text,Severity.ERROR));continue
        ranges.append(text)
    if missing:raise CharacterDataError(missing)
    values=client.ranges(reference,ranges,RenderMode.VALUES)
    now=(clock or (lambda:datetime.now(timezone.utc)))()
    # Fresh extraction anchors take precedence for overlapping Creation labels.
    # Marker resources are reused in memory; no second marker fetch or formulas.
    character=extract_character(workbook,detection,tuple(values)+tuple(markers),reference,now)
    return PreviewOutcome(workbook,detection,character)
