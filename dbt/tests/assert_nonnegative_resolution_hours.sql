select *
from {{ ref('fct_service_requests') }}
where resolution_hours < 0
