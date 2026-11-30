
from unittest.mock import MagicMock, patch

import httpx
import pytest

from app.core.exceptions import ExtractionError
from app.ingestion.extract import APIClient


def test_api_client_fetch_returns_records():
    expected_records = [
        {
            "id": 1,
            "userId": 10,
            "title": "Test",
            "body": "Body",
        }
    ]

    response = MagicMock()
    response.json.return_value = expected_records

    client_context = MagicMock()
    client_context.__enter__.return_value.get.return_value = response

    with patch(
        "app.ingestion.extract.httpx.Client",
        return_value=client_context,
    ):
        client = APIClient("https://example.com")
        result = client.fetch()

    assert result == expected_records


def test_api_client_rejects_non_list_response():
    response = MagicMock()
    response.json.return_value = {"message": "not a list"}

    client_context = MagicMock()
    client_context.__enter__.return_value.get.return_value = response

    with patch(
        "app.ingestion.extract.httpx.Client",
        return_value=client_context,
    ):
        client = APIClient("https://example.com")

        with pytest.raises(ExtractionError):
            client.fetch()


def test_api_client_rejects_non_object_records():
    response = MagicMock()
    response.json.return_value = ["invalid record"]

    client_context = MagicMock()
    client_context.__enter__.return_value.get.return_value = response

    with patch(
        "app.ingestion.extract.httpx.Client",
        return_value=client_context,
    ):
        client = APIClient("https://example.com")

        with pytest.raises(ExtractionError):
            client.fetch()


def test_api_client_rejects_zero_retries():
    with pytest.raises(ValueError):
        APIClient(
            "https://example.com",
            max_retries=0,
        )


def test_api_client_uses_configured_retry_count():
    client = APIClient(
        "https://example.com",
        max_retries=5,
    )

    assert client.max_retries == 5
