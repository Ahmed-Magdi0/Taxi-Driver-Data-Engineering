{{ config(materialized='table') }}
-- 264 is the TLC zone for "Unknown"
with base as (
    select distinct pickup_location_id, dropoff_location_id
    from {{ ref('clean_trips') }}
)

select
    row_number() over (order by pickup_location_id, dropoff_location_id) as location_id_sk,
    case when pickup_location_id between 1 and 265 then pickup_location_id else 264 end as pickup_location_id,
    case when dropoff_location_id between 1 and 265 then dropoff_location_id else 264 end as dropoff_location_id,
    pickup_location_id  as original_pickup_location_id,
    dropoff_location_id as original_dropoff_location_id
from base
