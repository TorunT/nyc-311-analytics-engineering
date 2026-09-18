select
    unique_key,
    created_date_key,
    closed_date_key,
    agency_key,
    complaint_key,
    location_key,

    created_date,
    closed_date,
    due_date,
    status,
    descriptor,
    location_type,
    resolution_description,
    latitude,
    longitude,

    resolution_hours,
    is_closed,
    met_due_date,
    ingested_at
from {{ ref('int_311_enriched') }}
