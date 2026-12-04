"""Small, dependency-free client for Chicago health data published via Socrata.

The repository does not specify a Chicago Health Atlas dataset or its schema.
This client therefore accepts the dataset ID and filter-column names from the
caller rather than embedding an unverified dataset identifier.
"""

from __future__ import annotations

import json
import os
import re
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class HealthAtlasAPIError(RuntimeError):
    """A configuration, transport, or response error from the data API."""


class ChicagoHealthAtlasClient:
    """Fetch public, aggregate Chicago health records from a Socrata dataset.

    Args:
        dataset_id: Socrata resource ID (four characters, a hyphen, four
            characters), obtained from the chosen public dataset's page.
        app_token: Optional Socrata application token. If omitted, the
            ``CHICAGO_HEALTH_ATLAS_APP_TOKEN`` environment variable is used.
        base_url: Socrata resource root. Defaults to Chicago's open-data portal.
        timeout: Per-request timeout in seconds.

    No patient-level data is requested or stored. The caller should select
    aggregate, public indicators and avoid sending personal information in
    filters.
    """

    DEFAULT_BASE_URL = "https://data.cityofchicago.org/resource"
    _DATASET_ID = re.compile(r"^[A-Za-z0-9]{4}-[A-Za-z0-9]{4}$")
    _COLUMN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
    MAX_LIMIT = 1000

    def __init__(
        self,
        dataset_id: str,
        *,
        app_token: str | None = None,
        base_url: str | None = None,
        timeout: float = 10.0,
    ) -> None:
        if not isinstance(dataset_id, str) or not self._DATASET_ID.fullmatch(dataset_id):
            raise ValueError("dataset_id must be a Socrata resource ID such as abcd-1234")
        if not 0 < timeout <= 60:
            raise ValueError("timeout must be greater than 0 and no more than 60 seconds")

        self.dataset_id = dataset_id
        self.app_token = app_token or os.getenv("CHICAGO_HEALTH_ATLAS_APP_TOKEN")
        self.base_url = (base_url or os.getenv("CHICAGO_HEALTH_ATLAS_BASE_URL") or self.DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout

    def query(
        self,
        *,
        filters: dict[str, str | int | float] | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        """Return a page of records, optionally filtering exact column values.

        The API uses Socrata's ``$where`` query. Filter keys must be simple
        column names; values are escaped and quoted as literals. Pagination is
        bounded to protect both the upstream service and callers.
        """
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= self.MAX_LIMIT:
            raise ValueError(f"limit must be an integer between 1 and {self.MAX_LIMIT}")
        if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
            raise ValueError("offset must be a non-negative integer")

        params: dict[str, str | int] = {"$limit": limit, "$offset": offset}
        if filters:
            clauses: list[str] = []
            for column, value in filters.items():
                if not self._COLUMN.fullmatch(column):
                    raise ValueError(f"invalid filter column: {column!r}")
                if not isinstance(value, (str, int, float)) or isinstance(value, bool):
                    raise ValueError(f"filter value for {column!r} must be a string or number")
                literal = str(value).replace("'", "''")
                clauses.append(f"{column} = '{literal}'")
            params["$where"] = " AND ".join(clauses)

        url = f"{self.base_url}/{self.dataset_id}.json?{urlencode(params)}"
        headers = {"Accept": "application/json", "User-Agent": "make-deep-human-chat-too/1.0"}
        if self.app_token:
            headers["X-App-Token"] = self.app_token
        request = Request(url, headers=headers, method="GET")

        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = response.read()
        except HTTPError as exc:
            raise HealthAtlasAPIError(f"Chicago health data API returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise HealthAtlasAPIError("Could not reach the Chicago health data API") from exc

        try:
            data = json.loads(payload)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise HealthAtlasAPIError("Chicago health data API returned invalid JSON") from exc
        if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
            raise HealthAtlasAPIError("Expected the API to return a JSON array of records")
        return data

    def get_community_area(
        self,
        community_area: str,
        *,
        area_column: str = "community_area",
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Fetch records for one community area using the dataset's area column.

        Dataset schemas vary; pass ``area_column`` when the dataset uses a
        different field name (for example, ``community_area_name``).
        """
        if not isinstance(community_area, str) or not community_area.strip():
            raise ValueError("community_area must be a non-empty string")
        return self.query(filters={area_column: community_area.strip()}, limit=limit)
