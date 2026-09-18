with ranked as (
    select
        agency_key,
        agency,
        agency_name,
        row_number() over (
            partition by agency_key
            order by created_date desc, unique_key desc
        ) as rn
    from {{ ref('int_311_enriched') }}
)

select
    agency_key,
    agency,
    agency_name
from ranked
where rn = 1
