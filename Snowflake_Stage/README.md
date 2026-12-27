# Snowflake setup

[`setup.sql`](setup.sql) creates everything the pipeline needs. Run it once in a Snowflake worksheet; running it again changes nothing.

| Object           | Name             | Used for                              |
|------------------|------------------|---------------------------------------|
| Warehouse        | `TAXI_DRIVER_WH` | Loading and dbt, X-Small              |
| Database, schema | `TAXI_DRIVER_DB.TAXI` | Raw table and dbt models         |
| Stage            | `taxi_stage`     | CSV files uploaded by Airflow         |
| Table            | `RAW_TRIPS`      | The CSV rows, every column as text    |

`COPY` loads by position, so a CSV must have its columns in the same order as `RAW_TRIPS`.
