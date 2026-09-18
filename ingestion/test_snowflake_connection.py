from __future__ import annotations

from snowflake.connector.errors import Error as SnowflakeError

from ingestion.config import settings
from ingestion.snowflake_connection import connect


def main() -> None:
    print("Snowflake password + MFA connection test")
    print(f"Account: {settings.snowflake_account}")
    print(f"User: {settings.snowflake_user}")
    print(f"Role: {settings.snowflake_role}")
    print("Credential: password configured" if settings.snowflake_password else "Credential: password MISSING")

    try:
        conn = connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        CURRENT_USER(),
                        CURRENT_ROLE(),
                        CURRENT_WAREHOUSE(),
                        CURRENT_DATABASE(),
                        CURRENT_SCHEMA()
                    """
                )
                row = cur.fetchone()
            print("Connection successful")
            print(f"User: {row[0]}")
            print(f"Role: {row[1]}")
            print(f"Warehouse: {row[2]}")
            print(f"Database: {row[3]}")
            print(f"Schema: {row[4]}")
        finally:
            conn.close()
    except SnowflakeError as exc:
        print(f"Snowflake connection failed: errno={getattr(exc, 'errno', None)}")
        print(str(exc))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
