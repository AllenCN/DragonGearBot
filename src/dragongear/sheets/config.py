from dataclasses import dataclass, field
from pathlib import Path
import json
import os
import stat
from .errors import SheetsError, Category

SCOPE = 'https://www.googleapis.com/auth/spreadsheets.readonly'
TOKEN_URI = 'https://oauth2.googleapis.com/token'
REPOSITORY = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class SheetsConfig:
    credentials_path: Path = field(repr=False)

    @classmethod
    def from_env(cls, env=None):
        env = os.environ if env is None else env
        value = env.get('DRAGONGEAR_GOOGLE_CREDENTIALS', '')
        if not value.strip():
            raise SheetsError(Category.CREDENTIALS)
        return cls(Path(value))

    def load_info(self):
        try:
            path = self.credentials_path.expanduser().resolve(strict=True)
            if path.is_relative_to(REPOSITORY) or not path.is_file() or path.stat().st_size > 65536:
                raise ValueError()
            # Windows ACLs must be restricted manually; POSIX mode is enforceable.
            if os.name != 'nt' and path.stat().st_mode & (stat.S_IRWXG | stat.S_IRWXO):
                raise ValueError()
            info = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(info, dict) or info.get('type') != 'service_account':
                raise ValueError()
            if info.get('token_uri') != TOKEN_URI or info.get('universe_domain', 'googleapis.com') != 'googleapis.com':
                raise ValueError()
            if info.get('subject') or info.get('delegates'):
                raise ValueError()
            if not all(isinstance(info.get(k), str) and info[k].strip() for k in ('client_email','private_key')):
                raise ValueError()
            return info
        except (OSError, ValueError, UnicodeError, RuntimeError):
            raise SheetsError(Category.CREDENTIALS) from None


def load_credentials(config):
    info = config.load_info()
    try:
        from google.oauth2.service_account import Credentials
    except ImportError:
        raise SheetsError(Category.DEPENDENCY) from None
    try:
        return Credentials.from_service_account_info(info, scopes=[SCOPE])
    except (ValueError, TypeError):
        raise SheetsError(Category.CREDENTIALS) from None
