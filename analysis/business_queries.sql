-- KPI 1: Request volume and closure rate
select
  count(*) as total_requests,
  sum(is_closed) as closed_requests,
  round(100.0 * sum(is_closed) / nullif(count(*), 0), 2) as closure_rate_pct
from NYC311_ANALYTICS.MARTS.FCT_SERVICE_REQUESTS;

-- KPI 2: Median and average resolution time by agency
select
  a.agency_code,
  count(*) as requests,
  round(avg(f.resolution_hours), 2) as avg_resolution_hours,
  round(median(f.resolution_hours), 2) as median_resolution_hours
from NYC311_ANALYTICS.MARTS.FCT_SERVICE_REQUESTS f
join NYC311_ANALYTICS.MARTS.DIM_AGENCY a using (agency_key)
where f.resolution_hours is not null
group by 1
order by requests desc;

-- KPI 3: Monthly request trend by borough
select
  date_trunc('month', f.created_date) as month,
  l.borough,
  count(*) as requests
from NYC311_ANALYTICS.MARTS.FCT_SERVICE_REQUESTS f
join NYC311_ANALYTICS.MARTS.DIM_LOCATION l using (location_key)
group by 1,2
order by 1,2;
