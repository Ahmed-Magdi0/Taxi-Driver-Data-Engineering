-- Run once, before the first Airflow run. Safe to run again.
create warehouse if not exists taxi_driver_wh
    warehouse_size = xsmall
    auto_suspend = 60
    auto_resume = true
    initially_suspended = true;

create database if not exists taxi_driver_db;
create schema if not exists taxi_driver_db.taxi;
use schema taxi_driver_db.taxi;

create stage if not exists taxi_stage;

-- Text columns in the same order as the CSV. dbt does the casting, so one bad
-- value doesn't fail the whole load.
create table if not exists raw_trips (
    vendor_id             varchar,
    pickup_location_id    varchar,
    dropoff_location_id   varchar,
    pickup_datetime       varchar,
    dropoff_datetime      varchar,
    ratecode_id           varchar,
    store_and_fwd_flag    varchar,
    passenger_count       varchar,
    trip_distance         varchar,
    fare_amount           varchar,
    extra                 varchar,
    mta_tax               varchar,
    tip_amount            varchar,
    tolls_amount          varchar,
    ehail_fee             varchar,
    total_amount          varchar,
    payment_type          varchar,
    trip_type             varchar,
    congestion_surcharge  varchar,
    cbd_congestion_fee    varchar
);
