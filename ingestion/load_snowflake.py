from __future__ import annotations

import pandas as pd
from snowflake.connector.pandas_tools import write_pandas

from ingestion.config import settings
from ingestion.extract_311 import iter_311_batches
from ingestion.snowflake_connection import connect


TABLE_NAME = "SERVICE_REQUESTS"
STAGE_TABLE_NAME = "SERVICE_REQUESTS_STAGE"


TARGET_COLUMNS = [
    "UNIQUE_KEY",
    "CREATED_DATE",
    "CLOSED_DATE",
    "AGENCY",
    "AGENCY_NAME",
    "COMPLAINT_TYPE",
    "DESCRIPTOR",
    "LOCATION_TYPE",
    "INCIDENT_ZIP",
    "CITY",
    "BOROUGH",
    "STATUS",
    "DUE_DATE",
    "RESOLUTION_DESCRIPTION",
    "LATITUDE",
    "LONGITUDE",
]


DATETIME_COLUMNS = [
    "CREATED_DATE",
    "CLOSED_DATE",
    "DUE_DATE",
]


NUMERIC_COLUMNS = [
    "LATITUDE",
    "LONGITUDE",
]


TEXT_COLUMNS = [
    "UNIQUE_KEY",
    "AGENCY",
    "AGENCY_NAME",
    "COMPLAINT_TYPE",
    "DESCRIPTOR",
    "LOCATION_TYPE",
    "INCIDENT_ZIP",
    "CITY",
    "BOROUGH",
    "STATUS",
    "RESOLUTION_DESCRIPTION",
]


def ensure_raw_table(conn) -> None:
    """
    Create the permanent RAW table if it does not already exist.
    """

    sql = f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        UNIQUE_KEY VARCHAR NOT NULL,
        CREATED_DATE TIMESTAMP_NTZ,
        CLOSED_DATE TIMESTAMP_NTZ,
        AGENCY VARCHAR,
        AGENCY_NAME VARCHAR,
        COMPLAINT_TYPE VARCHAR,
        DESCRIPTOR VARCHAR,
        LOCATION_TYPE VARCHAR,
        INCIDENT_ZIP VARCHAR,
        CITY VARCHAR,
        BOROUGH VARCHAR,
        STATUS VARCHAR,
        DUE_DATE TIMESTAMP_NTZ,
        RESOLUTION_DESCRIPTION VARCHAR,
        LATITUDE FLOAT,
        LONGITUDE FLOAT,
        INGESTED_AT TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
    )
    """

    with conn.cursor() as cur:
        cur.execute(sql)


def create_stage_table(conn) -> None:
    """
    Create a temporary staging table.

    Date columns are deliberately VARCHAR here.
    They are converted safely to TIMESTAMP_NTZ during MERGE.
    This avoids pandas/Parquet timestamp conversion problems.
    """

    sql = f"""
    CREATE OR REPLACE TEMP TABLE {STAGE_TABLE_NAME} (
        UNIQUE_KEY VARCHAR,
        CREATED_DATE VARCHAR,
        CLOSED_DATE VARCHAR,
        AGENCY VARCHAR,
        AGENCY_NAME VARCHAR,
        COMPLAINT_TYPE VARCHAR,
        DESCRIPTOR VARCHAR,
        LOCATION_TYPE VARCHAR,
        INCIDENT_ZIP VARCHAR,
        CITY VARCHAR,
        BOROUGH VARCHAR,
        STATUS VARCHAR,
        DUE_DATE VARCHAR,
        RESOLUTION_DESCRIPTION VARCHAR,
        LATITUDE FLOAT,
        LONGITUDE FLOAT
    )
    """

    with conn.cursor() as cur:
        cur.execute(sql)


def normalize_batch(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize one API batch before sending it to Snowflake.
    """

    if df.empty:
        return pd.DataFrame(columns=TARGET_COLUMNS)

    work = df.copy()

    # Make all column names consistent.
    work.columns = [
        str(column).upper()
        for column in work.columns
    ]

    # These two fields are essential for the pipeline.
    required_columns = [
        "UNIQUE_KEY",
        "CREATED_DATE",
    ]

    missing_required = [
        column
        for column in required_columns
        if column not in work.columns
    ]

    if missing_required:
        raise RuntimeError(
            "API batch is missing required columns: "
            + ", ".join(missing_required)
        )

    # Optional Socrata fields can disappear completely when
    # every value on a page is null. Re-create them.
    for column in TARGET_COLUMNS:
        if column not in work.columns:
            work[column] = pd.NA

    # Keep exactly the expected columns and order.
    work = work[TARGET_COLUMNS].copy()

    # Remove rows without a usable unique key.
    work["UNIQUE_KEY"] = (
        work["UNIQUE_KEY"]
        .astype("string")
        .str.strip()
    )

    work = work[
        work["UNIQUE_KEY"].notna()
        & (work["UNIQUE_KEY"] != "")
    ].copy()

    # Remove duplicates inside the current batch.
    work = work.drop_duplicates(
        subset=["UNIQUE_KEY"],
        keep="last",
    )

    # Convert datetime fields to UTC first, then serialize them
    # as ISO-like strings for safe Snowflake staging.
    for column in DATETIME_COLUMNS:
        parsed = pd.to_datetime(
            work[column],
            errors="coerce",
            utc=True,
        )

        work[column] = parsed.dt.strftime(
            "%Y-%m-%d %H:%M:%S.%f"
        )

        work[column] = work[column].where(
            parsed.notna(),
            None,
        )

    # Convert numeric columns safely.
    for column in NUMERIC_COLUMNS:
        work[column] = pd.to_numeric(
            work[column],
            errors="coerce",
        )

        work[column] = work[column].where(
            work[column].notna(),
            None,
        )

    # Normalize all text fields and turn pandas NA into Python None.
    for column in TEXT_COLUMNS:
        work[column] = work[column].astype("string")

        work[column] = work[column].where(
            work[column].notna(),
            None,
        )

    return work


def load_dataframe(
    conn,
    df: pd.DataFrame,
) -> int:
    """
    Stage one normalized DataFrame and MERGE it into the RAW table.
    """

    if df.empty:
        return 0

    normalized = normalize_batch(df)

    if normalized.empty:
        return 0

    create_stage_table(conn)

    success, nchunks, nrows, _ = write_pandas(
        conn=conn,
        df=normalized,
        table_name=STAGE_TABLE_NAME,
        quote_identifiers=False,
        auto_create_table=False,
        compression="snappy",
    )

    if not success:
        raise RuntimeError(
            "write_pandas reported a Snowflake load failure."
        )

    merge_sql = f"""
    MERGE INTO {TABLE_NAME} AS t
    USING {STAGE_TABLE_NAME} AS s
        ON t.UNIQUE_KEY = s.UNIQUE_KEY

    WHEN MATCHED THEN UPDATE SET
        CREATED_DATE =
            TRY_TO_TIMESTAMP_NTZ(s.CREATED_DATE),

        CLOSED_DATE =
            TRY_TO_TIMESTAMP_NTZ(s.CLOSED_DATE),

        AGENCY =
            s.AGENCY,

        AGENCY_NAME =
            s.AGENCY_NAME,

        COMPLAINT_TYPE =
            s.COMPLAINT_TYPE,

        DESCRIPTOR =
            s.DESCRIPTOR,

        LOCATION_TYPE =
            s.LOCATION_TYPE,

        INCIDENT_ZIP =
            s.INCIDENT_ZIP,

        CITY =
            s.CITY,

        BOROUGH =
            s.BOROUGH,

        STATUS =
            s.STATUS,

        DUE_DATE =
            TRY_TO_TIMESTAMP_NTZ(s.DUE_DATE),

        RESOLUTION_DESCRIPTION =
            s.RESOLUTION_DESCRIPTION,

        LATITUDE =
            s.LATITUDE,

        LONGITUDE =
            s.LONGITUDE,

        INGESTED_AT =
            CURRENT_TIMESTAMP()

    WHEN NOT MATCHED THEN INSERT (
        UNIQUE_KEY,
        CREATED_DATE,
        CLOSED_DATE,
        AGENCY,
        AGENCY_NAME,
        COMPLAINT_TYPE,
        DESCRIPTOR,
        LOCATION_TYPE,
        INCIDENT_ZIP,
        CITY,
        BOROUGH,
        STATUS,
        DUE_DATE,
        RESOLUTION_DESCRIPTION,
        LATITUDE,
        LONGITUDE,
        INGESTED_AT
    )
    VALUES (
        s.UNIQUE_KEY,
        TRY_TO_TIMESTAMP_NTZ(s.CREATED_DATE),
        TRY_TO_TIMESTAMP_NTZ(s.CLOSED_DATE),
        s.AGENCY,
        s.AGENCY_NAME,
        s.COMPLAINT_TYPE,
        s.DESCRIPTOR,
        s.LOCATION_TYPE,
        s.INCIDENT_ZIP,
        s.CITY,
        s.BOROUGH,
        s.STATUS,
        TRY_TO_TIMESTAMP_NTZ(s.DUE_DATE),
        s.RESOLUTION_DESCRIPTION,
        s.LATITUDE,
        s.LONGITUDE,
        CURRENT_TIMESTAMP()
    )
    """

    with conn.cursor() as cur:
        cur.execute(merge_sql)

    print(
        f"Merged {nrows:,} rows "
        f"from {nchunks} Snowflake chunk(s)."
    )

    return int(nrows)


def main() -> None:
    settings.validate(
        require_socrata=True
    )

    print(
        "Starting NYC 311 -> Snowflake RAW pipeline"
    )

    print(
        f"Date window: "
        f"{settings.start_date} "
        f"to {settings.end_date} "
        f"(end exclusive)"
    )

    print(
        f"Page size: {settings.page_size}"
    )

    print(
        "Snowflake auth: "
        "username + password + MFA"
    )

    conn = connect()

    total = 0

    try:
        ensure_raw_table(conn)

        for batch in iter_311_batches(
            settings.start_date,
            settings.end_date,
            settings.page_size,
        ):
            loaded_rows = load_dataframe(
                conn,
                batch,
            )

            total += loaded_rows

        print()
        print(
            "Pipeline complete."
        )

        print(
            f"Total staged/merged rows: "
            f"{total:,}"
        )

    finally:
        conn.close()


if __name__ == "__main__":
    main()