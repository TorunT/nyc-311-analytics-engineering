with source as (

    select
        complaint_key,
        complaint_type,
        created_date,
        unique_key
    from {{ ref('int_311_enriched') }}

),

ranked as (

    select
        complaint_key,

        case
            when complaint_type is null
                or trim(complaint_type) = ''
                then 'UNKNOWN'
            else trim(complaint_type)
        end as complaint_type,

        row_number() over (
            partition by complaint_key
            order by
                created_date desc,
                unique_key desc
        ) as rn

    from source

)

select
    complaint_key,
    complaint_type
from ranked
where rn = 1