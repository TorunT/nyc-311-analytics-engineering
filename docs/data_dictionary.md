# Data Dictionary

## Fact table: fct_service_requests
- service_request_id: NYC 311 unique request key
- created_date_key: surrogate calendar lookup key in YYYYMMDD form
- agency_key: joins to dim_agency
- complaint_key: joins to dim_complaint
- location_key: joins to dim_location
- created_date: request creation timestamp
- closed_date: agency closure timestamp
- status: standardized request status
- resolution_hours: hours between created and closed timestamps
- is_closed: 1 when a closed timestamp exists
- is_within_due_date: heuristic based on due_date availability and closure timestamp
- latitude / longitude: geographic coordinates from the source

## Important interpretation note
`is_within_due_date` is a project-derived operational metric, not an official NYC 311 SLA metric. It should be labeled as such in dashboards and resume/interview discussion.
