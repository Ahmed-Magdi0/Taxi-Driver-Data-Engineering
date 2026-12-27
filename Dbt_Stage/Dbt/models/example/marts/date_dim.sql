{{ config(materialized='table') }}
with base as (
    select distinct pickup_datetime, dropoff_datetime
    from {{ ref('clean_trips') }}
),

-- TLC records start in 2009. The raw file uses 1900-01-01 as a placeholder.
valid as (
    select
        row_number() over (order by pickup_datetime, dropoff_datetime) as datetime_id_sk,
        pickup_datetime  as original_pickup_datetime,
        dropoff_datetime as original_dropoff_datetime,
        case when year(pickup_datetime) >= 2009 then pickup_datetime end as pickup_ts,
        case when year(dropoff_datetime) >= 2009 then dropoff_datetime end as dropoff_ts
    from base
),

-- A dropoff before the pickup, or more than 12 hours after it, is a meter error
checked as (
    select
        datetime_id_sk,
        original_pickup_datetime,
        original_dropoff_datetime,
        pickup_ts,
        case
            when pickup_ts is null or datediff('minute', pickup_ts, dropoff_ts) between 0 and 720
            then dropoff_ts
        end as dropoff_ts
    from valid
),

final as (
    select *, coalesce(dropoff_ts, pickup_ts) as trip_ts
    from checked
)

select
    datetime_id_sk,
    to_char(pickup_ts, 'YYYY-MM-DD HH24:MI:SS')  as pickup_datetime,
    to_char(dropoff_ts, 'YYYY-MM-DD HH24:MI:SS') as dropoff_datetime,
    {{ get_date_part('trip_ts') }},
    original_pickup_datetime,
    original_dropoff_datetime
from final
