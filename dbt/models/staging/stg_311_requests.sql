with source as (
    select *
    from {{ source('raw', 'service_requests') }}
),

cleaned as (
    select
        nullif(trim(unique_key), '') as unique_key,
        created_date,
        closed_date,
        nullif(trim(agency), '') as agency,
        nullif(trim(agency_name), '') as agency_name,
        nullif(trim(complaint_type), '') as complaint_type,
        nullif(trim(descriptor), '') as descriptor,
        nullif(trim(location_type), '') as location_type,
        nullif(trim(incident_zip), '') as incident_zip,
        nullif(trim(city), '') as city,
        nullif(trim(borough), '') as borough,
        nullif(trim(status), '') as status,
        due_date,
        nullif(trim(resolution_description), '') as resolution_description,
        latitude,
        longitude,
        ingested_at
    from source
)

select *
from cleaned
