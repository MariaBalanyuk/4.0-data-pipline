
import logging
from typing import Any

import httpx
from tenacity import (
    Retrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.exceptions import ExtractionError

logger = logging.getLogger(__name__)


class APIClient:
    """HTTP client responsible for external API extraction."""

    def __init__(
        self,
        api_url: str,
        timeout: float = 20.0,
        max_retries: int = 3,
    ) -> None:
        if max_retries < 1:
            raise ValueError("max_retries must be at least 1")

        self.api_url = api_url
        self.timeout = timeout
        self.max_retries = max_retries

    def _request(self) -> list[dict[str, Any]]:
        """Perform HTTP request with configurable transport retries."""

        retryer = Retrying(
            retry=retry_if_exception_type(httpx.TransportError),
            stop=stop_after_attempt(self.max_retries),
            wait=wait_exponential(
                multiplier=1,
                min=1,
                max=5,
            ),
            reraise=True,
        )

        for attempt in retryer:
            with attempt:
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.get(self.api_url)
                    response.raise_for_status()
                    payload = response.json()

                if not isinstance(payload, list):
                    raise ExtractionError(
                        "API response must be a JSON array"
                    )

                if not all(isinstance(item, dict) for item in payload):
                    raise ExtractionError(
                        "API response contains non-object records"
                    )

                return payload

        raise ExtractionError("API request attempts exhausted")

    def fetch(self) -> list[dict[str, Any]]:
        """Fetch records from the configured API."""

        logger.info(
            "Starting API extraction",
            extra={"api_url": self.api_url},
        )

        try:
            records = self._request()

        except httpx.TransportError as exc:
            logger.exception("API transport failure")
            raise ExtractionError(
                "API connection failed"
            ) from exc

        except httpx.HTTPStatusError as exc:
            logger.exception(
                "API returned unsuccessful HTTP status",
                extra={"status_code": exc.response.status_code},
            )
            raise ExtractionError("API request failed") from exc

        except ValueError as exc:
            logger.exception("API returned invalid JSON")
            raise ExtractionError("Invalid API response") from exc

        logger.info(
            "API extraction completed",
            extra={"records_fetched": len(records)},
        )

        return records

