{{ config(materialized='table') }}
with base as (
    select distinct trip_distance
    from {{ ref('clean_trips') }}
)

select
    row_number() over (order by trip_distance) as trip_distance_id_sk,
    trip_distance
from base
