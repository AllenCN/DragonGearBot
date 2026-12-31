"""Independent synthetic owners/sources and actual accepted extractor analogs."""
from datetime import datetime, timezone
from character_fixtures import character_fixture
from dragongear.characters.service import preview_workbook
from dragongear.characters.registry_store import RegistryStore
from dragongear.characters.lifecycle import OperatorLifecycle, OwnerLifecycle
from dragongear.sheets.client import SheetsClient

TIME=datetime(2026,2,3,4,5,6,tzinfo=timezone.utc)
SOURCE='B1_SYNTHETIC_SOURCE_ALPHA'


def model(template='dnd5e_v0_1',source=SOURCE,populated=True):
    transport=character_fixture(template,populated)
    result=preview_workbook(SheetsClient(transport),source,clock=lambda:TIME).character
    return result


def setup(tmp_path):
    store=RegistryStore(tmp_path/'registry.sqlite3');store.initialize()
    def read(ref):return model(source=ref.spreadsheet_id)
    return store,OperatorLifecycle(store,reader=read,clock=lambda:TIME),OwnerLifecycle(store,reader=read,clock=lambda:TIME)
