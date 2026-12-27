select *
from {{ ref('location_dim') }}
where pickup_location_id not between 1 and 265
   or dropoff_location_id not between 1 and 265
