"""Lazy official discovery client over a bounded requests adapter.

No alternate Sheets API implementation: discovery still constructs the reads.
The adapter prevents hidden HTTP/refresh retries and arbitrary redirects.
"""
import json
from urllib.parse import urlsplit
from .config import SheetsConfig, load_credentials, TOKEN_URI
from .errors import SheetsError, Category

TIMEOUT = 15
MAX_BYTES = 2_097_152


def status_error(status, reason=None, *, token=False):
    if token and status in (400,401,403):
        return SheetsError(Category.AUTH)
    if status == 401:
        return SheetsError(Category.AUTH)
    if status in (403,404):
        if reason in ('accessNotConfigured','SERVICE_DISABLED'):
            return SheetsError(Category.API)
        if reason in ('rateLimitExceeded','userRateLimitExceeded','quotaExceeded'):
            return SheetsError(Category.TRANSIENT)
        return SheetsError(Category.ACCESS)
    if status in (429,500,502,503,504):
        return SheetsError(Category.TRANSIENT)
    return SheetsError(Category.API)


class Response(dict):
    def __init__(self, status, headers):
        super().__init__(headers)
        self.status = status
        self.reason = ''


class AuthResponse:
    def __init__(self, status, data, headers):
        self.status, self.data, self.headers = status, data, headers


class BoundedHttp:
    def __init__(self, credentials, session):
        self.credentials, self.session = credentials, session

    def fetch(self, url, method, body, headers):
        import requests
        try:
            with self.session.request(method, url, data=body, headers=headers,
                                      timeout=TIMEOUT, allow_redirects=False, stream=True) as response:
                chunks, size = [], 0
                for chunk in response.iter_content(65536):
                    size += len(chunk)
                    if size > MAX_BYTES:
                        raise SheetsError(Category.RESPONSE)
                    chunks.append(chunk)
                return response.status_code, b''.join(chunks), dict(response.headers)
        except (requests.Timeout, requests.ConnectionError):
            raise SheetsError(Category.NETWORK) from None
        except requests.RequestException:
            raise SheetsError(Category.NETWORK) from None

    def auth_request(self, url, method='GET', body=None, headers=None, **kwargs):
        if url != TOKEN_URI or method != 'POST':
            raise SheetsError(Category.AUTH)
        status, data, response_headers = self.fetch(url,method,body,headers)
        # Raise before google-auth sees errors: its token helper otherwise has
        # its own retry loop. The outer Sheets client alone owns retries.
        if status != 200:
            raise status_error(status,token=True)
        return AuthResponse(status,data,response_headers)

    def request(self, uri, method='GET', body=None, headers=None, **kwargs):
        parsed = urlsplit(uri)
        if method != 'GET' or parsed.scheme != 'https' or parsed.netloc != 'sheets.googleapis.com' or not parsed.path.startswith('/v4/spreadsheets/'):
            raise SheetsError(Category.API)
        headers = dict(headers or {})
        try:
            self.credentials.before_request(self.auth_request, method, uri, headers)
        except SheetsError:
            raise
        except Exception as error:
            # Only known auth failures are sanitized; programming errors remain
            # distinguishable and never become an unsupported-template result.
            from google.auth.exceptions import GoogleAuthError
            if isinstance(error, GoogleAuthError):
                raise SheetsError(Category.AUTH) from None
            raise
        status, data, response_headers = self.fetch(uri,method,body,headers)
        return Response(status,response_headers),data

    def close(self):
        self.session.close()


class GoogleTransport:
    def __init__(self, config=None):
        self.config = config
        self._service = None
        self._http = None

    def _connect(self):
        if self._service is None:
            try:
                from googleapiclient.discovery import build
                import requests
            except ImportError:
                raise SheetsError(Category.DEPENDENCY) from None
            credentials = load_credentials(self.config or SheetsConfig.from_env())
            session = requests.Session()
            session.trust_env = False  # no implicit netrc credentials or proxy auth
            session.mount('https://',requests.adapters.HTTPAdapter(max_retries=0))
            self._http = BoundedHttp(credentials,session)
            try:
                self._service = build('sheets','v4',http=self._http,cache_discovery=False,
                                      static_discovery=True,num_retries=0)
            except Exception:
                self.close()
                raise
        return self._service.spreadsheets()

    def _execute(self, kind, **kwargs):
        try:
            api = self._connect()
            request = api.get(**kwargs) if kind == 'metadata' else api.values().batchGet(**kwargs)
            return request.execute(num_retries=0)
        except SheetsError:
            raise
        except Exception as error:
            # Do not log raw HttpError: it can contain the complete URI/body.
            from googleapiclient.errors import HttpError
            if isinstance(error, HttpError):
                reason = None
                try:
                    obj = json.loads(error.content)
                    nested = obj['error']
                    reasons = [r.get('reason') for r in nested.get('errors',[]) if isinstance(r,dict)]
                    reasons += [r.get('reason') for r in nested.get('details',[]) if isinstance(r,dict)]
                    reason = next((r for r in reasons if r in ('accessNotConfigured','SERVICE_DISABLED','rateLimitExceeded','userRateLimitExceeded','quotaExceeded')),None)
                except (ValueError,TypeError,KeyError,AttributeError):
                    pass
                raise status_error(error.resp.status,reason) from None
            if isinstance(error,(ValueError,UnicodeError)):
                raise SheetsError(Category.RESPONSE) from None
            raise

    def metadata(self, **kwargs):
        return self._execute('metadata',**kwargs)

    def values(self, **kwargs):
        return self._execute('values',**kwargs)

    def close(self):
        if self._http is not None:
            self._http.close()
        self._http = self._service = None
