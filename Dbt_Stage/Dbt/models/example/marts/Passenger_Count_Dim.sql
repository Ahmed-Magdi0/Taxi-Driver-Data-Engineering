{{ config(materialized='table') }}
with base as (
    select distinct passenger_count
    from {{ ref('clean_trips') }}
)

select
    row_number() over (order by passenger_count) as passenger_count_sk,
    passenger_count
from base
