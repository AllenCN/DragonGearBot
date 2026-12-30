from enum import Enum


class Category(str, Enum):
    REFERENCE = 'invalid_reference'
    CREDENTIALS = 'missing_invalid_credentials'
    DEPENDENCY = 'missing_dependency'
    AUTH = 'authentication_failure'
    ACCESS = 'inaccessible_or_not_found'
    API = 'api_configuration'
    TRANSIENT = 'quota_transient'
    NETWORK = 'timeout_network'
    RESPONSE = 'malformed_response'


MESSAGES = {
    Category.REFERENCE: 'Supply a valid spreadsheet ID or canonical Google Sheets HTTPS URL.',
    Category.CREDENTIALS: 'Set DRAGONGEAR_GOOGLE_CREDENTIALS to a readable, valid service-account key outside the repository.',
    Category.DEPENDENCY: 'Install optional Sheets dependencies: python -m pip install -e ".[sheets]"',
    Category.AUTH: 'Google authentication failed. Check the externally stored service-account key.',
    Category.ACCESS: 'Workbook inaccessible or not found. Check Viewer sharing and the reference.',
    Category.API: 'Sheets API configuration is unavailable. Check that the API is enabled.',
    Category.TRANSIENT: 'Sheets quota or service temporarily unavailable. Try again later.',
    Category.NETWORK: 'Google request timed out or the network is unavailable.',
    Category.RESPONSE: 'Google returned a malformed or oversized response.',
}


class SheetsError(Exception):
    def __init__(self, category):
        self.category = Category(category)
        super().__init__(MESSAGES[self.category])

    @property
    def exit_code(self):
        if self.category in (Category.REFERENCE, Category.CREDENTIALS, Category.DEPENDENCY):
            return 2
        if self.category in (Category.AUTH, Category.ACCESS):
            return 3
        return 4
