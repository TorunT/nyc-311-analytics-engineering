# Troubleshooting

## Authentication standard
This repository uses one Snowflake authentication method for local development: username + password + MFA.

Active configuration uses:
- `SNOWFLAKE_USER`
- `SNOWFLAKE_PASSWORD`
- `authenticator="username_password_mfa"`

There is no PAT, `SNOWFLAKE_PAT`, `programmatic_access_token`, SAML, or `externalbrowser` configuration in the active project.

## If connection fails
1. Run `python -m ingestion.preflight` and confirm account, user, role, warehouse, database, and schema.
2. Confirm the Snowflake username is the same human user that can sign in to Snowsight.
3. Confirm the password is current.
4. Complete the MFA prompt when Snowflake requests it.
5. If Snowflake reports an authentication-policy error, inspect the account/user authentication policy before changing Python code.
6. Do not paste passwords, MFA codes, or Socrata tokens into screenshots or chat.

## NYC API
Run `python -m ingestion.smoke_test_api` before loading Snowflake. If this fails, fix the API layer before touching Snowflake ingestion.

## Ingestion
Run `python -m ingestion.load_snowflake` only after both API and Snowflake connection tests pass.
