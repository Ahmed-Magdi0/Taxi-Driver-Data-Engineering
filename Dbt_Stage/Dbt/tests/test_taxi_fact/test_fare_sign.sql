select *
from {{ ref('taxi_fact') }}
where fare_amount < 0 and total_amount > 0
