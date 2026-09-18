with base as (
    select *
    from {{ ref('stg_311_requests') }}
),

enriched as (
    select
        unique_key,
        created_date,
        closed_date,
        cast(created_date as date) as created_date_day,
        cast(closed_date as date) as closed_date_day,
        agency,
        agency_name,
        complaint_type,
        descriptor,
        location_type,
        incident_zip,
        city,
        borough,
        status,
        due_date,
        resolution_description,
        latitude,
        longitude,
        ingested_at,

        case
            when closed_date is not null and closed_date >= created_date
                then datediff('second', created_date, closed_date) / 3600.0
            else null
        end as resolution_hours,

        case
            when upper(coalesce(status, '')) = 'CLOSED' or closed_date is not null
                then true
            else false
        end as is_closed,

        case
            when due_date is null or closed_date is null then null
            when closed_date <= due_date then true
            else false
        end as met_due_date,

        md5(coalesce(upper(trim(agency)), '__UNKNOWN__')) as agency_key,

        md5(coalesce(upper(trim(complaint_type)), '__UNKNOWN__')) as complaint_key,

        md5(
            concat_ws(
                '|',
                coalesce(upper(trim(borough)), '__UNKNOWN__'),
                coalesce(trim(incident_zip), '__UNKNOWN__'),
                coalesce(upper(trim(city)), '__UNKNOWN__')
            )
        ) as location_key,

        to_number(to_char(cast(created_date as date), 'YYYYMMDD')) as created_date_key,

        case
            when closed_date is not null
                then to_number(to_char(cast(closed_date as date), 'YYYYMMDD'))
            else null
        end as closed_date_key

    from base
)

select *
from enriched
