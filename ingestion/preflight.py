from __future__ import annotations

from ingestion.config import ENV_FILE, settings


def masked(value: str) -> str:
    if not value:
        return "MISSING"
    return f"configured ({len(value)} chars)"


def main() -> None:
    settings.validate(require_socrata=True)
    print("Configuration preflight passed")
    print(f".env: {ENV_FILE}")
    print(f"Snowflake account: {settings.snowflake_account}")
    print(f"Snowflake user: {settings.snowflake_user}")
    print(f"Snowflake password: {masked(settings.snowflake_password)}")
    print("Snowflake authentication: username + password + MFA")
    print(f"Snowflake role: {settings.snowflake_role}")
    print(f"Warehouse: {settings.snowflake_warehouse}")
    print(f"Database/schema: {settings.snowflake_database}.{settings.snowflake_schema}")
    print(f"Socrata token: {masked(settings.socrata_app_token)}")
    print(f"Date window: {settings.start_date} to {settings.end_date} (end exclusive)")
    print(f"Page size: {settings.page_size}")


if __name__ == "__main__":
    main()
