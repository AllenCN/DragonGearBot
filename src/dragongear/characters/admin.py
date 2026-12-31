"""Trusted host-local operator CLI. No Discord adapter or implicit registry."""
import argparse
import sys
from .registry_types import RegistryError, StorageError, Context, alias, snowflake
from .registry_store import RegistryStore
from .lifecycle import OwnerLifecycle, OperatorLifecycle
from .models import CharacterDataError
from .formatting import render_preview, OUTPUT_LIMIT
from dragongear.sheets.errors import SheetsError
from dragongear.sheets.reference import parse_reference


class Parser(argparse.ArgumentParser):
    def error(self,message):
        self.print_usage(sys.stderr)
        self.exit(2,'Invalid character arguments. Use --help.\n')


def render_status(s):
    if s is None:return 'Active selection: none'
    lines=[f'Alias: {s.alias}',f'Availability: {s.availability}',f'Last successful read: {s.last_success}',
        f'Refresh: {s.attempt}; category: {s.category or "none"}',f'Attempt started: {s.started or "none"}',
        f'Attempt completed: {s.completed or "none"}',
        f'Last completed: {s.last_completed or "none"}; category: {s.last_category or "none"}; time: {s.last_completed_at or "none"}']
    if s.system is not None:lines.append(f'System: {s.system}; Template: {s.template}')
    lines.append('Stored last-known-good snapshot; manual refresh only; source may have changed.')
    return '\n'.join(lines)


def render_stored(result):
    header='Stored snapshot — read-only resources\n'+render_status(result.status)+'\n'
    prefixes=('Spreadsheet:','Preview readiness:','Character status:','Successful read timestamp:',
              'Persistence:','Access:')
    body='\n'.join(line for line in render_preview(result.character).splitlines() if not line.startswith(prefixes))
    output=header+body+'\nPersistence: dedicated registry / last successful normalized read'
    if len(output)>OUTPUT_LIMIT:output=output[:OUTPUT_LIMIT-40]+'\n[Stored display truncated]'
    return output


def terminal_text(value):
    # Windows redirected streams may use a legacy code page. Preserve model
    # Unicode, but escape unencodable display codepoints instead of a traceback.
    encoding=getattr(sys.stdout,'encoding',None) or 'utf-8'
    value=value.encode(encoding,errors='backslashreplace').decode(encoding)
    if len(value)>OUTPUT_LIMIT:value=value[:OUTPUT_LIMIT-40]+'\n[Terminal display truncated]'
    return value


def main(argv=None,*,reader=None,store_factory=RegistryStore):
    parser=Parser(prog='python -m dragongear characters',description='Trusted local operator registry; no Discord authorization or commands.')
    parser.add_argument('--db',help='Explicit private existing-parent path; init alone creates a registry.')
    commands=parser.add_subparsers(dest='action',required=True,parser_class=Parser)
    for name in ('init','register','revoke','list','status','show','select','active','clear','refresh'):
        p=commands.add_parser(name)
        if name!='init':p.add_argument('--owner',required=True)
        if name in ('register','revoke','status','show','select','refresh'):p.add_argument('--alias',required=True)
        if name=='register':p.add_argument('reference')
        if name in ('select','active','clear'):
            group=p.add_mutually_exclusive_group(required=True)
            group.add_argument('--guild');group.add_argument('--dm',action='store_true')
    args=parser.parse_args(argv)
    try:
        if not args.db:raise RegistryError('invalid_arguments',2)
        owner=snowflake(args.owner) if args.action!='init' else None
        name=alias(args.alias) if hasattr(args,'alias') else None
        where=(Context.dm() if args.dm else Context.guild(args.guild)) if hasattr(args,'dm') else None
        if args.action=='register':parse_reference(args.reference)
        store=store_factory(args.db)
        kw={'reader':reader} if reader is not None else {}
        owners=OwnerLifecycle(store,**kw);operators=OperatorLifecycle(store,**kw)
        if args.action=='init':store.initialize();output='Character registry initialized (schema 1).'
        elif args.action=='register':output=render_status(operators.register(owner,name,args.reference))
        elif args.action=='revoke':operators.revoke(owner,name);output='Registration revoked; dependent selections cleared.'
        elif args.action=='list':
            roster=owners.roster(owner)
            output=f'Registrations: {roster.total}\n'+'\n'.join(f'{s.alias}: {s.availability}; last read {s.last_success}; refresh {s.attempt}' for s in roster.entries)
            if roster.total>len(roster.entries):output+=f'\n[List truncated: showing first {len(roster.entries)} of {roster.total}]'
        elif args.action=='status':output=render_status(owners.status(owner,name))
        elif args.action=='show':output=render_stored(owners.show(owner,name))
        elif args.action=='select':output=render_status(owners.select(owner,name,where))
        elif args.action=='active':output=render_status(owners.active(owner,where))
        elif args.action=='clear':owners.clear(owner,where);output='Selection cleared.'
        else:output=render_status(operators.refresh(owner,name))
        print(terminal_text(output));return 0
    except (RegistryError,SheetsError,CharacterDataError) as error:
        category=error.category.value if isinstance(error,SheetsError) else error.category
        # Codes/constant categories only. Never print rejected args, path, payload
        # or an external exception, including CharacterDataError input fields.
        message='Unavailable; outcome not recorded.' if isinstance(error,StorageError) else 'Operation could not complete.'
        if error.exit_code==9:message='Superseded; retry explicitly.'
        print(f'{category}: {message}',file=sys.stderr);return error.exit_code
