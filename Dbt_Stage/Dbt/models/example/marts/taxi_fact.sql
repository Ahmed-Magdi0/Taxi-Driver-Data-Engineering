{{ config(materialized='table') }}
select
    td.trip_type_sk,
    vd.vendor_id_sk,
    pt.payment_type_sk,
    rc.ratecode_id_sk,
    pc.passenger_count_sk,
    l.location_id_sk,
    d.datetime_id_sk,
    dis.trip_distance_id_sk,
    ct.fare_amount,
    ct.extra,
    ct.mta_tax,
    ct.tip_amount,
    ct.tolls_amount,
    ct.ehail_fee,
    ct.total_amount
from {{ ref('clean_trips') }} ct
left join {{ ref('trip_dim') }} td
    on ct.trip_type = td.trip_type
left join {{ ref('vendor_dim') }} vd
    on ct.vendor_id = vd.vendor_id
left join {{ ref('payment_type_dim') }} pt
    on ct.payment_type = pt.payment_type
left join {{ ref('Rate_Code_Dim') }} rc
    on ct.ratecode_id = rc.ratecode_id
-- These columns can be null, and null = null never matches in a plain join
left join {{ ref('Passenger_Count_Dim') }} pc
    on ct.passenger_count is not distinct from pc.passenger_count
left join {{ ref('trip_distance_dim') }} dis
    on ct.trip_distance is not distinct from dis.trip_distance
left join {{ ref('location_dim') }} l
    on ct.pickup_location_id is not distinct from l.original_pickup_location_id
    and ct.dropoff_location_id is not distinct from l.original_dropoff_location_id
left join {{ ref('date_dim') }} d
    on ct.pickup_datetime is not distinct from d.original_pickup_datetime
    and ct.dropoff_datetime is not distinct from d.original_dropoff_datetime
