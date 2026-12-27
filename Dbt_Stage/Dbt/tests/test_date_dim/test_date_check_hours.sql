select *
from {{ ref('date_dim') }}
where datediff('minute', cast(pickup_datetime as timestamp), cast(dropoff_datetime as timestamp)) not between 0 and 720
