from ingestion.config import settings
from ingestion.extract_311 import extract_311

if __name__ == "__main__":
    print("Running NYC 311 SODA3 smoke test...")
    print(f"App token configured: {bool(settings.socrata_app_token)}")
    df = extract_311(settings.start_date, settings.end_date, min(settings.page_size, 10))
    if df.empty:
        raise RuntimeError("API returned zero rows for the configured test window.")
    print(df[["UNIQUE_KEY", "CREATED_DATE", "AGENCY", "COMPLAINT_TYPE"]].head(10))
    print(f"Smoke test passed. Rows returned: {len(df):,}")
