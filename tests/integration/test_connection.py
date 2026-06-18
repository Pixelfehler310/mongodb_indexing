import pytest

from mongodb_indexing_lab.config import Settings
from mongodb_indexing_lab.db.client import get_mongo_client, get_server_info


@pytest.mark.integration
def test_ping_reports_version() -> None:
    settings = Settings()
    client = get_mongo_client(settings)
    try:
        info = get_server_info(client)
    finally:
        client.close()

    assert "version" in info
