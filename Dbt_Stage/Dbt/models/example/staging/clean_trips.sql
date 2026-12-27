-- Codes we can't trust map to the TLC "unknown" code. Measures we can't trust become null.
select
    coalesce(vendor_id, 0) as vendor_id,
    coalesce(trip_type, 0) as trip_type,
    case when ratecode_id between 1 and 6 then ratecode_id else 0 end as ratecode_id,
    case when payment_type between 0 and 6 then payment_type else 5 end as payment_type,
    case when passenger_count between 1 and 9 then passenger_count end as passenger_count,
    case when abs(trip_distance) <= 250 then abs(trip_distance) end as trip_distance,
    pickup_location_id,
    dropoff_location_id,
    pickup_datetime,
    dropoff_datetime,
    -- About half the fares lost their sign: the total is positive and only adds up
    -- with a positive fare. Real refunds have a negative total and stay negative.
    case when fare_amount < 0 and total_amount > 0 then abs(fare_amount) else fare_amount end as fare_amount,
    extra,
    mta_tax,
    tip_amount,
    tolls_amount,
    coalesce(ehail_fee, 0) as ehail_fee,
    total_amount
from {{ ref('stage_table') }}
