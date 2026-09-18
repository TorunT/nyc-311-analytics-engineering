with source as (

    select
        location_key,
        borough,
        incident_zip,
        city,
        created_date,
        unique_key
    from {{ ref('int_311_enriched') }}

),

ranked as (

    select
        location_key,

        case
            when borough is null
                or trim(borough) = ''
                then 'UNKNOWN'
            else upper(trim(borough))
        end as borough,

        case
            when incident_zip is null
                or trim(incident_zip) = ''
                then 'UNKNOWN'
            else trim(incident_zip)
        end as incident_zip,

        case
            when city is null
                or trim(city) = ''
                then 'UNKNOWN'
            else upper(trim(city))
        end as city,

        row_number() over (
            partition by location_key
            order by
                created_date desc,
                unique_key desc
        ) as rn

    from source

)

select
    location_key,
    borough,
    incident_zip,
    city
from ranked
where rn = 1