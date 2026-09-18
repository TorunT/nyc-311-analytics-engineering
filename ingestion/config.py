from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE, override=False)


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _positive_int(name: str, default: str) -> int:
    raw = _env(name, default)
    try:
        value = int(raw)
    except ValueError as exc:
        raise RuntimeError(f"{name} must be an integer, got {raw!r}") from exc
    if value <= 0:
        raise RuntimeError(f"{name} must be greater than 0")
    return value


@dataclass(frozen=True)
class Settings:
    snowflake_account: str
    snowflake_user: str
    snowflake_password: str
    snowflake_role: str
    snowflake_warehouse: str
    snowflake_database: str
    snowflake_schema: str
    socrata_app_token: str
    start_date: str
    end_date: str
    page_size: int
    request_timeout: int
    max_retries: int

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            snowflake_account=_env("SNOWFLAKE_ACCOUNT"),
            snowflake_user=_env("SNOWFLAKE_USER"),
            snowflake_password=_env("SNOWFLAKE_PASSWORD"),
            snowflake_role=_env("SNOWFLAKE_ROLE", "NYC311_ROLE"),
            snowflake_warehouse=_env("SNOWFLAKE_WAREHOUSE", "NYC311_WH"),
            snowflake_database=_env("SNOWFLAKE_DATABASE", "NYC311_ANALYTICS"),
            snowflake_schema=_env("SNOWFLAKE_SCHEMA", "RAW"),
            socrata_app_token=_env("SOCRATA_APP_TOKEN"),
            start_date=_env("NYC311_START_DATE", "2026-01-01"),
            end_date=_env("NYC311_END_DATE", "2026-01-02"),
            page_size=_positive_int("NYC311_PAGE_SIZE", "100"),
            request_timeout=_positive_int("NYC311_REQUEST_TIMEOUT", "120"),
            max_retries=_positive_int("NYC311_MAX_RETRIES", "6"),
        )

    def validate(self, *, require_socrata: bool = False) -> None:
        required = {
            "SNOWFLAKE_ACCOUNT": self.snowflake_account,
            "SNOWFLAKE_USER": self.snowflake_user,
            "SNOWFLAKE_PASSWORD": self.snowflake_password,
            "SNOWFLAKE_ROLE": self.snowflake_role,
            "SNOWFLAKE_WAREHOUSE": self.snowflake_warehouse,
            "SNOWFLAKE_DATABASE": self.snowflake_database,
            "SNOWFLAKE_SCHEMA": self.snowflake_schema,
        }
        if require_socrata:
            required["SOCRATA_APP_TOKEN"] = self.socrata_app_token

        missing = [name for name, value in required.items() if not value]
        if missing:
            raise RuntimeError(
                "Missing required environment variables: " + ", ".join(missing)
            )

        if ".snowflakecomputing.com" in self.snowflake_account.lower():
            raise RuntimeError(
                "SNOWFLAKE_ACCOUNT must be the account identifier (for example ORG-ACCOUNT), "
                "not a snowflakecomputing.com hostname."
            )

        try:
            start = datetime.strptime(self.start_date, "%Y-%m-%d").date()
            end = datetime.strptime(self.end_date, "%Y-%m-%d").date()
        except ValueError as exc:
            raise RuntimeError(
                "NYC311_START_DATE and NYC311_END_DATE must use YYYY-MM-DD"
            ) from exc
        if start >= end:
            raise RuntimeError("NYC311_START_DATE must be earlier than NYC311_END_DATE")
        if not 1 <= self.page_size <= 5000:
            raise RuntimeError("NYC311_PAGE_SIZE must be between 1 and 5000")


settings = Settings.from_env()
