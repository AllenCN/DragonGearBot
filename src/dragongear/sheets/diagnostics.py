import argparse
import sys
import unicodedata
from .client import SheetsClient
from .errors import SheetsError
from .reference import parse_reference
from .templates import inspect_workbook


def safe_title(title):
    # Strip ANSI sequences as well as C0/C1, bidi/format and line separators.
    import re
    title=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',title)
    return ''.join(' ' if unicodedata.category(c)[0] in ('C','Z') else c for c in title)[:160]


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's default error echoes offending arguments, including URLs.
        self.print_usage(sys.stderr)
        self.exit(2,'Invalid diagnostic arguments. Use --help.\n')


def main(argv=None, *, client_factory=SheetsClient):
    parser=Parser(prog='python -m dragongear')
    groups=parser.add_subparsers(dest='group',required=True,parser_class=Parser)
    sheets=groups.add_parser('sheets',help='Read-only Sheets diagnostics (no Discord startup).')
    actions=sheets.add_subparsers(dest='action',required=True,parser_class=Parser)
    inspect=actions.add_parser('inspect',help='Inspect a workbook structure; no character importing.')
    inspect.add_argument('reference',help='Spreadsheet ID or canonical Google Sheets HTTPS URL')
    preview=actions.add_parser('preview',help='Transient character preview; distinct from shape-only inspect; no data saved.')
    preview.add_argument('reference',help='Spreadsheet ID or canonical Google Sheets HTTPS URL')
    args=parser.parse_args(argv)
    client=None
    try:
        reference=parse_reference(args.reference)
        client=client_factory()
        if args.action=='preview':
            from dragongear.characters.service import preview_workbook
            from dragongear.characters.formatting import render_preview
            from dragongear.characters.models import CharacterDataError
            try:
                outcome=preview_workbook(client,reference)
            except CharacterDataError as error:
                print(f'{error.category}: {error}',file=sys.stderr)
                return error.exit_code
            if outcome.character is not None:
                print(render_preview(outcome.character))
                return 0
            workbook,result=outcome.workbook,outcome.detection
        else:
            workbook,result=inspect_workbook(client,reference)
        print(f'Spreadsheet: {safe_title(workbook.title)}')
        print(f'System: {result.system or "Unknown"}')
        print(f'Template ID: {result.template_id or "None"}')
        print(f'Detection status: {result.status}')
        print('Evidence: '+'; '.join(result.evidence))
        print('Access: Read-only')
        print('Character import: Not implemented')
        return 0 if result.status=='recognized' else 5
    except SheetsError as error:
        print(f'{error.category.value}: {error}',file=sys.stderr)
        return error.exit_code
    finally:
        if client is not None:client.close()
