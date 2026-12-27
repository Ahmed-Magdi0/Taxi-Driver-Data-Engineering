-- A bad join would drop or duplicate trips
select f.n as fact_rows, r.n as raw_rows
from (select count(*) as n from {{ ref('taxi_fact') }}) f
cross join (select count(*) as n from {{ source('SOURCE', 'RAW_TRIPS') }}) r
where f.n != r.n
