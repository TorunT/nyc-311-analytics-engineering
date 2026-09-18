from __future__ import annotations

import snowflake.connector

from ingestion.config import Settings, settings


def connect(cfg: Settings = settings):
    """Connect to Snowflake with username + password + MFA."""
    cfg.validate()
    return snowflake.connector.connect(
        account=cfg.snowflake_account,
        user=cfg.snowflake_user,
        password=cfg.snowflake_password,
        authenticator="username_password_mfa",
        role=cfg.snowflake_role,
        warehouse=cfg.snowflake_warehouse,
        database=cfg.snowflake_database,
        schema=cfg.snowflake_schema,
        client_request_mfa_token=True,
        login_timeout=60,
        validate_default_parameters=True,
        session_parameters={"QUERY_TAG": "nyc-311-analytics-engineering"},
    )
