
# NYC 311 Analytics Engineering

An end-to-end analytics engineering portfolio project using NYC 311 Open Data, Python, Snowflake, dbt, SQL, and Power BI.

The project ingests NYC 311 service request data, transforms it into analytics-ready models, validates the data with dbt tests, and presents the results in an interactive Power BI report.

## Portfolio highlights

- API ingestion and cloud warehouse loading with Python and Snowflake.
- SQL transformations and dimensional modeling across staging, intermediate and mart layers.
- Data quality validation with dbt and reporting through Power BI.
- Demonstrates an analytics engineering workflow; this is a portfolio project, not a production deployment.

## Architecture

NYC Open Data SODA3 API → Python ingestion → Snowflake RAW → dbt STAGING → INTERMEDIATE → MARTS → Power BI

## Tech Stack

- **Python:** API extraction, validation, and data loading
- **Snowflake:** Cloud data warehouse
- **dbt and SQL:** Data transformation, dimensional modeling, and testing
- **Power BI:** Interactive reporting and analysis

## Authentication

Local development uses Snowflake username, password, and multi-factor authentication (MFA).

The connection configuration uses these environment variables:

- `SNOWFLAKE_ACCOUNT`
- `SNOWFLAKE_USER`
- `SNOWFLAKE_PASSWORD`

The Snowflake authenticator is configured as `username_password_mfa`.

This project does not use PAT, SAML, or browser-based authentication in its documented local setup.

## Quick Start

1. Copy `.env.example` to `.env` and fill in your own values.
2. Create and activate a Python virtual environment.
3. Install the dependencies from `requirements.txt`.
4. Run the ingestion preflight check:
   ```bash
   python -m ingestion.preflight
   ```
5. Test access to the NYC Open Data API:
   ```bash
   python -m ingestion.smoke_test_api
   ```
6. Test the Snowflake connection:
   ```bash
   python -m ingestion.test_snowflake_connection
   ```
7. After all three checks pass, load the data:
   ```bash
   python -m ingestion.load_snowflake
   ```
8. Validate the raw data using `snowflake/validation_queries.sql`.
9. Run dbt debug and build:
   ```bash
   python scripts/run_dbt.py debug
   python scripts/run_dbt.py build
   ```

The commands above are intended to be run from the project root with the virtual environment activated.

## Snowflake Objects

- **Warehouse:** `NYC311_WH`
- **Database:** `NYC311_ANALYTICS`
- **Schemas:** `RAW`, `STAGING`, `INTERMEDIATE`, `MARTS`
- **Role:** `NYC311_ROLE`

## Analytics Data Model

The reporting layer uses a star schema centered on service requests.

**Fact table**

- `FCT_SERVICE_REQUESTS`

**Dimension tables**

- `DIM_DATE`
- `DIM_AGENCY`
- `DIM_COMPLAINT`
- `DIM_LOCATION`

These models support analysis by date, agency, complaint type, and geographic area.

## Power BI Report

The Power BI report contains three pages.

### Executive Overview

- Total service requests
- Closure rate
- Average and median resolution time
- Due-date eligible request count
- Top 10 complaint types
- Requests by borough

### Agency Performance

- Requests by agency
- Total requests, closure rate, and average resolution time
- Agency-level performance table
- Interactive agency slicer

### Geographic & Complaint Analysis

- Requests by borough
- Top 10 complaint types for the selected borough
- Interactive borough slicer

**Metric note:** Due-date compliance is a project-defined metric based on the available due-date fields. It is not presented as an official NYC service-level agreement (SLA) measure.

## Data Quality

Data quality checks are implemented using dbt tests, including a custom test for non-negative resolution hours.

The dbt test suite completed successfully during project development.

## Security

- Never commit `.env` or other files containing credentials.
- Never include Snowflake passwords, MFA codes, or Socrata tokens in screenshots, GitHub, or documentation.
- Use your own environment variables and credentials when running the project.

## Dashboard Screenshots

### Executive Overview

![Executive Overview dashboard](screenshots/executive-overview.png)

### Agency Performance

![Agency Performance dashboard](screenshots/agency-performance.png)

### Geographic & Complaint Analysis

![Geographic and Complaint Analysis dashboard](screenshots/geographic-complaint-analysis.png)

## Portfolio navigation

- [Snowflake setup](snowflake/setup.sql)
- [Business SQL queries](analysis/business_queries.sql)
- [Data dictionary](docs/data_dictionary.md)
- [Dashboard documentation](dashboard/dashboard_documentation.md)
- [Troubleshooting](docs/troubleshooting.md)

The fact model has one row per service request. The mart schema defines uniqueness, non-null, referential integrity and accepted-value tests. This is a portfolio implementation; production scheduling, monitoring and deployment are not claimed. A fresh run requires the user's own Snowflake environment and credentials.
