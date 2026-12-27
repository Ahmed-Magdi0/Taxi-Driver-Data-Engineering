# dbt models

```
models/example/
├── staging/
│   ├── stage_table.sql    casts the text columns of RAW_TRIPS
│   └── clean_trips.sql    handles bad codes, signs and out-of-range values
└── marts/                 8 dimensions and taxi_fact
```

Staging models are views and marts are tables.

## Star schema

`taxi_fact` has one row per trip, with the fare, extras, tax, tip, tolls, e-hail fee and total.

| Dimension             | Key                   | Holds                                      |
|-----------------------|-----------------------|--------------------------------------------|
| `vendor_dim`          | `vendor_id_sk`        | Vendor ID and name                         |
| `date_dim`            | `datetime_id_sk`      | Pickup and drop-off times, with date parts |
| `location_dim`        | `location_id_sk`      | Pickup and drop-off zones                  |
| `payment_type_dim`    | `payment_type_sk`     | Payment type and name                      |
| `Rate_Code_Dim`       | `ratecode_id_sk`      | Rate code and name                         |
| `trip_dim`            | `trip_type_sk`        | Street-hail or dispatch                    |
| `Passenger_Count_Dim` | `passenger_count_sk`  | Passenger count                            |
| `trip_distance_dim`   | `trip_distance_id_sk` | Distance in miles                          |

Keys are assigned again on every run, so rebuild the dimensions and the fact table together. Columns are described in `models/example/schema.yml`.

## Running dbt on its own

`profiles.yml` reads the password from an environment variable. Change the account and user in it to your own.

```bash
pip install dbt-snowflake
export SNOWFLAKE_PASSWORD='your-password'
dbt debug --profiles-dir .
dbt build --profiles-dir .
```
