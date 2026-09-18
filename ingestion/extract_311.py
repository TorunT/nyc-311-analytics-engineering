from __future__ import annotations

import random
import time
from datetime import date, datetime, timedelta
from typing import Iterator

import pandas as pd
import requests

from ingestion.config import settings


API_URL = "https://data.cityofnewyork.us/api/v3/views/erm2-nwe9/query.json"

SELECT_COLUMNS = [
    "unique_key",
    "created_date",
    "closed_date",
    "agency",
    "agency_name",
    "complaint_type",
    "descriptor",
    "location_type",
    "incident_zip",
    "city",
    "borough",
    "status",
    "due_date",
    "resolution_description",
    "latitude",
    "longitude",
]

EXPECTED_COLUMNS = [column.upper() for column in SELECT_COLUMNS]

DATETIME_COLUMNS = [
    "CREATED_DATE",
    "CLOSED_DATE",
    "DUE_DATE",
]

NUMERIC_COLUMNS = [
    "LATITUDE",
    "LONGITUDE",
]

RETRYABLE_STATUS_CODES = {
    429,
    500,
    502,
    503,
    504,
}


def _parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def _normalize_rows(rows: list[dict]) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=EXPECTED_COLUMNS)

    df = pd.DataFrame(rows)

    df.columns = [str(column).upper() for column in df.columns]

    # Socrata may omit a field entirely when every value in the
    # current response page is null. Re-create all expected columns
    # so every batch has a stable schema.
    for column in EXPECTED_COLUMNS:
        if column not in df.columns:
            df[column] = pd.NA

    # Keep a deterministic column order.
    df = df[EXPECTED_COLUMNS].copy()

    for column in DATETIME_COLUMNS:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
        )

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    return df


def _post_query(
    query: str,
    page_number: int,
    page_size: int,
) -> list[dict]:
    if not settings.socrata_app_token:
        raise RuntimeError(
            "SOCRATA_APP_TOKEN is missing. "
            "Add a Socrata application token to the project .env file."
        )

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "X-App-Token": settings.socrata_app_token,
        "User-Agent": "nyc-311-analytics-engineering/5.0",
    }

    payload = {
        "query": query,
        "page": {
            "pageNumber": page_number,
            "pageSize": page_size,
        },
        "includeSystem": False,
        "includeSynthetic": False,
        "timeout": settings.request_timeout,
    }

    last_error: Exception | None = None

    for attempt in range(1, settings.max_retries + 1):
        try:
            response = requests.post(
                API_URL,
                headers=headers,
                json=payload,
                timeout=settings.request_timeout + 30,
            )

            if response.status_code in RETRYABLE_STATUS_CODES:
                retry_after = response.headers.get("Retry-After")

                if retry_after and retry_after.isdigit():
                    wait_seconds = min(
                        float(retry_after),
                        60.0,
                    )
                else:
                    wait_seconds = min(
                        (2 ** (attempt - 1)) + random.random(),
                        30.0,
                    )

                print(
                    f"Temporary API error {response.status_code}; "
                    f"retry {attempt}/{settings.max_retries} "
                    f"in {wait_seconds:.1f}s"
                )

                time.sleep(wait_seconds)
                continue

            response.raise_for_status()

            data = response.json()

            if isinstance(data, list):
                return data

            if isinstance(data, dict):
                for key in ("data", "results", "rows"):
                    if isinstance(data.get(key), list):
                        return data[key]

            raise RuntimeError(
                f"Unexpected Socrata response shape: "
                f"{type(data).__name__}"
            )

        except (
            requests.RequestException,
            ValueError,
            RuntimeError,
        ) as exc:
            last_error = exc

            if attempt == settings.max_retries:
                break

            wait_seconds = min(
                (2 ** (attempt - 1)) + random.random(),
                30.0,
            )

            print(
                f"API/network error: {exc}. "
                f"retry {attempt}/{settings.max_retries} "
                f"in {wait_seconds:.1f}s"
            )

            time.sleep(wait_seconds)

    raise RuntimeError(
        "NYC 311 SODA3 API failed after "
        f"{settings.max_retries} attempts"
    ) from last_error


def iter_311_batches(
    start_date: str,
    end_date: str,
    page_size: int = 1000,
) -> Iterator[pd.DataFrame]:
    start = _parse_date(start_date)
    end = _parse_date(end_date)

    if start >= end:
        raise ValueError(
            "NYC311_START_DATE must be earlier "
            "than NYC311_END_DATE"
        )

    if not 1 <= page_size <= 5000:
        raise ValueError(
            "NYC311_PAGE_SIZE must be between 1 and 5000"
        )

    day = start

    while day < end:
        next_day = day + timedelta(days=1)

        query = (
            f"SELECT {','.join(SELECT_COLUMNS)} "
            f"WHERE created_date >= "
            f"'{day.isoformat()}T00:00:00.000' "
            f"AND created_date < "
            f"'{next_day.isoformat()}T00:00:00.000' "
            "ORDER BY created_date ASC, unique_key ASC"
        )

        page_number = 1

        while True:
            print(
                "NYC 311 SODA3 | "
                f"date={day.isoformat()} | "
                f"page={page_number} | "
                f"page_size={page_size}"
            )

            rows = _post_query(
                query,
                page_number,
                page_size,
            )

            if not rows:
                break

            df = _normalize_rows(rows)

            if not df.empty:
                yield df

            if len(rows) < page_size:
                break

            page_number += 1

        day = next_day


def extract_311(
    start_date: str,
    end_date: str,
    page_size: int = 1000,
) -> pd.DataFrame:
    batches = list(
        iter_311_batches(
            start_date,
            end_date,
            page_size,
        )
    )

    if not batches:
        return pd.DataFrame(columns=EXPECTED_COLUMNS)

    return pd.concat(
        batches,
        ignore_index=True,
    )


if __name__ == "__main__":
    print(f"START_DATE={settings.start_date}")
    print(f"END_DATE={settings.end_date}")
    print(f"PAGE_SIZE={settings.page_size}")
    print(
        "APP_TOKEN_CONFIGURED="
        f"{bool(settings.socrata_app_token)}"
    )

    data = extract_311(
        settings.start_date,
        settings.end_date,
        settings.page_size,
    )

    print(data.head())
    print(f"Rows extracted: {len(data):,}")
    print(f"Columns: {list(data.columns)}")