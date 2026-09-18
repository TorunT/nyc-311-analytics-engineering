{{ config(materialized='table') }}

with all_dates as (

    select
        cast(created_date as date) as date_value
    from {{ ref('int_311_enriched') }}
    where created_date is not null

    union all

    select
        cast(closed_date as date) as date_value
    from {{ ref('int_311_enriched') }}
    where closed_date is not null

    union all

    select
        cast(due_date as date) as date_value
    from {{ ref('int_311_enriched') }}
    where due_date is not null

),

date_bounds as (

    select
        min(date_value) as min_date,
        max(date_value) as max_date
    from all_dates

),

date_spine as (

    select
        dateadd(
            day,
            seq4(),
            min_date
        )::date as date_day,
        max_date
    from date_bounds,
         table(generator(rowcount => 20000))

),

valid_dates as (

    select
        date_day
    from date_spine
    where date_day <= max_date

)

select
    date_day,

    to_number(
        to_char(date_day, 'YYYYMMDD')
    ) as date_key,

    year(date_day) as year_number,

    quarter(date_day) as quarter_number,

    month(date_day) as month_number,

    monthname(date_day) as month_name,

    weekofyear(date_day) as week_of_year,

    day(date_day) as day_of_month,

    dayofweekiso(date_day) as day_of_week_iso,

    decode(
        dayofweekiso(date_day),
        1, 'Mon',
        2, 'Tue',
        3, 'Wed',
        4, 'Thu',
        5, 'Fri',
        6, 'Sat',
        7, 'Sun'
    ) as day_name,

    iff(
        dayofweekiso(date_day) in (6, 7),
        true,
        false
    ) as is_weekend

from valid_dates

order by date_day