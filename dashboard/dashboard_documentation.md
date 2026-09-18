# NYC 311 Operations Dashboard

## Recommended pages

### 1. Executive Overview
KPI cards:
- Total Service Requests
- Closed Requests
- Closure Rate
- Average Resolution Hours
- Median Resolution Hours
- Due-Date Compliance Rate

Charts:
- Monthly request volume trend
- Requests by borough
- Top agencies by request volume
- Top complaint types

### 2. Agency Performance
- Request volume by agency
- Average and median resolution time by agency
- Closure rate by agency
- Due-date compliance by agency

### 3. Geographic & Complaint Analysis
- Requests by borough and ZIP
- Complaint type by borough
- Resolution time by complaint type
- Optional map using latitude and longitude

## Tableau / Power BI connection
Connect directly to Snowflake and use the MARTS schema. Prefer `FCT_SERVICE_REQUESTS` joined to the four dimensions rather than the raw table.
