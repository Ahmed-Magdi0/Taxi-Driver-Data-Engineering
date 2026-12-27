select f.total as fact_total, s.total as source_total
from (select sum(total_amount) as total from {{ ref('taxi_fact') }}) f
cross join (select sum(total_amount) as total from {{ ref('stage_table') }}) s
where f.total != s.total
