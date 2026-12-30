import json
import sys
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from sheets_fixtures import fixture
from dragongear.sheets.client import SheetsClient
from dragongear.sheets.config import TOKEN_URI, SheetsConfig, load_credentials
from dragongear.sheets.errors import Category, SheetsError
from dragongear.sheets.reference import SpreadsheetReference
from dragongear.sheets.models import RenderMode
from dragongear.sheets.templates import inspect_workbook
from dragongear.sheets.transport import BoundedHttp, GoogleTransport, MAX_BYTES, status_error


class Reply:
    def __init__(self,status=200,data=b'{}',headers=None):
        self.status_code,self.data,self.headers=status,data,headers or {}
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def iter_content(self,size):yield self.data


def http(data=b'{}',status=200):
    session=SimpleNamespace(request=Mock(return_value=Reply(status,data)),close=Mock())
    creds=SimpleNamespace(before_request=Mock())
    return BoundedHttp(creds,session)


def test_http_timeout_redirect_limits_and_auth():
    t=http()
    response,data=t.request('https://sheets.googleapis.com/v4/spreadsheets/SYNTHETIC_ID')
    assert response.status==200 and data==b'{}'
    assert t.session.request.call_args.kwargs['timeout']==15
    assert t.session.request.call_args.kwargs['allow_redirects'] is False
    assert t.session.request.call_args.kwargs['stream'] is True
    response=t.auth_request(TOKEN_URI,method='POST',body=b'synthetic')
    assert response.status==200 and response.data==b'{}'
    t.close();t.session.close.assert_called_once()


@pytest.mark.parametrize('method,url',[('POST','https://sheets.googleapis.com/v4/spreadsheets/SYNTHETIC_ID'),
    ('GET','https://www.googleapis.com/drive/v3/files'),('GET','https://evil.invalid/'),
    ('DELETE','https://sheets.googleapis.com/v4/spreadsheets/SYNTHETIC_ID')])
def test_no_writes_or_drive_or_arbitrary_hosts(method,url):
    t=http()
    with pytest.raises(SheetsError):t.request(url,method)
    t.session.request.assert_not_called()
    t.credentials.before_request.assert_not_called()


@pytest.mark.parametrize('status',[400,401,403,429,503,302])
def test_refresh_error_no_hidden_retries(status):
    t=http(status=status)
    with pytest.raises(SheetsError):t.auth_request(TOKEN_URI,method='POST')
    assert t.session.request.call_count==1
    with pytest.raises(SheetsError):t.auth_request('https://evil.invalid/token',method='POST')
    assert t.session.request.call_count==1


def test_response_byte_cap_and_network_redaction():
    t=http(b'x'*(MAX_BYTES+1))
    with pytest.raises(SheetsError) as e:t.request('https://sheets.googleapis.com/v4/spreadsheets/SYNTHETIC_ID')
    assert e.value.category==Category.RESPONSE
    import requests
    t=http();t.session.request.side_effect=requests.Timeout('SECRET_BODY')
    with pytest.raises(SheetsError) as e:t.request('https://sheets.googleapis.com/v4/spreadsheets/SYNTHETIC_ID')
    assert e.value.category==Category.NETWORK and 'SECRET_BODY' not in str(e.value)


def test_exact_official_discovery_requests_without_network(monkeypatch):
    import dragongear.sheets.transport as module
    import requests
    creds=SimpleNamespace(before_request=Mock())
    monkeypatch.setattr(module,'load_credentials',lambda _:creds)
    t=GoogleTransport(SimpleNamespace())
    responses=[
        Reply(data=json.dumps(fixture().data).encode(),headers={'content-type':'application/json'}),
        Reply(data=b'{"valueRanges":[{"range":"Combat!A1:A1","majorDimension":"ROWS","values":[[true]]}]}',headers={'content-type':'application/json'})]
    request=Mock(side_effect=responses)
    monkeypatch.setattr(requests.Session,'request',request)
    client=SheetsClient(t)
    reference=SpreadsheetReference('SYNTHETIC_ID')
    assert client.metadata(reference).title=='Renamed synthetic workbook'
    assert client.ranges(reference,["'Combat'!A1:A1"],RenderMode.FORMULAS)[0].at(1,1) is True
    assert request.call_count==2
    for call in request.call_args_list:
        assert call.args[0]=='GET'
        assert call.args[1].startswith('https://sheets.googleapis.com/v4/spreadsheets/SYNTHETIC_ID')
    assert t._http.session.trust_env is False
    assert t._http.session.get_adapter('https://').max_retries.total==0
    client.close()


@pytest.mark.parametrize('status,reason,category',[(403,'accessNotConfigured',Category.API),
    (403,'SERVICE_DISABLED',Category.API),(403,'userRateLimitExceeded',Category.TRANSIENT),
    (404,'notFound',Category.ACCESS),(401,'authError',Category.AUTH),(503,'backendError',Category.TRANSIENT)])
def test_official_http_errors_sanitized(monkeypatch,status,reason,category):
    from googleapiclient.errors import HttpError
    from httplib2 import Response
    raw=HttpError(Response({'status':str(status)}),json.dumps({'error':{'message':'SECRET_BODY','errors':[{'reason':reason}]}}).encode(),uri='SECRET_URI')
    t=GoogleTransport();api=Mock();api.get.return_value.execute.side_effect=raw
    monkeypatch.setattr(t,'_connect',lambda:api)
    with pytest.raises(SheetsError) as e:t.metadata()
    assert e.value.category==category and 'SECRET' not in str(e.value)
    api.get.return_value.execute.assert_called_once_with(num_retries=0)


def test_quoted_string_not_formula_reference():
    t=fixture('dnd5e_v0_2')
    t.formula_cells['Combat',23,16]='="MulticlassSpellLvl"'
    assert inspect_workbook(SheetsClient(t),SpreadsheetReference('SYNTHETIC_ID'))[1].status=='unsupported'


def test_literal_formula_string_is_not_evaluated_anchor():
    t=fixture('dnd5e_v0_2')
    t.cells['Combat',23,16]=t.formula_cells['Combat',23,16]
    assert inspect_workbook(SheetsClient(t),SpreadsheetReference('SYNTHETIC_ID'))[1].status=='unsupported'


def test_real_parser_rejects_malformed_key_redacted(tmp_path):
    info=dict(type='service_account',client_email='synthetic@example.invalid',private_key='SYNTHETIC INVALID',token_uri=TOKEN_URI)
    path=tmp_path/'synthetic-key.json';path.write_text(json.dumps(info));path.chmod(0o600)
    with pytest.raises(SheetsError) as e:load_credentials(SheetsConfig(path))
    assert e.value.category==Category.CREDENTIALS and str(path) not in str(e.value)


def test_repository_credential_file_is_never_opened(monkeypatch,tmp_path):
    import dragongear.sheets.config as module
    monkeypatch.setattr(module,'REPOSITORY',tmp_path)
    path=tmp_path/'do-not-open.json';path.write_text('SYNTHETIC')
    monkeypatch.setattr(type(path),'read_text',Mock(side_effect=AssertionError('must not read repo key')))
    with pytest.raises(SheetsError):SheetsConfig(path).load_info()
