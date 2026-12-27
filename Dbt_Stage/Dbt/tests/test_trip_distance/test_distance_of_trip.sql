select *
from {{ ref('trip_distance_dim') }}
where trip_distance < 0 or trip_distance > 250
