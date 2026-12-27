# NYC green taxi pipeline

[![CI](https://github.com/Ahmed-Magdi0/Taxi-Driver-Data-Engineering/actions/workflows/ci.yml/badge.svg)](https://github.com/Ahmed-Magdi0/Taxi-Driver-Data-Engineering/actions/workflows/ci.yml)

A batch pipeline that loads NYC green taxi trips into Snowflake, models them as a star schema with dbt, and feeds a Power BI dashboard. Airflow runs it end to end.

The sample file has 48,205 trips from July 2025, and it needs a lot of cleaning: about half the pickup zones and pickup times are missing, and about half the fares have the wrong sign.

```
CSV files
    │  Airflow: PUT to an internal stage, then COPY
    ▼
RAW_TRIPS               every column as text, reloaded in full each run
    │  dbt
    ▼
stage_table             typed columns
    ▼
clean_trips             bad codes and values handled
    ▼
8 dimensions + TAXI_FACT   ──►   Power BI
```

## Results

| Trips  | Revenue       | Average fare | Average distance |
|-------:|--------------:|-------------:|-----------------:|
| 48,205 | $1,238,099.21 | $18.00       | 3.29 miles       |

![Overview page: headline figures, trips by weekday and hour, and revenue by vendor and distance](Taxi_Driver_DashBoard/overview.png)

The [Operations page](Taxi_Driver_DashBoard/operations.png) breaks trips down by type, payment method, pickup zone and rate code.

## Stack

| Layer          | Tool           |
|----------------|----------------|
| Orchestration  | Apache Airflow |
| Warehouse      | Snowflake      |
| Transformation | dbt            |
| Dashboard      | Power BI       |

## Repository layout

```
.
├── Airflow_Stage/          the DAG
├── Dbt_Stage/Dbt/          dbt project: models, tests, docs
├── Snowflake_Stage/        setup.sql
├── Taxi_Driver_Raw_Data/   sample CSV
├── ci/                     runs the models on DuckDB
├── Taxi_Driver_DashBoard/  Power BI file and dashboard images
├── Design_Star_Schema/     schema diagram
└── Presentation/
```

## How bad data is handled

Nothing is filled in with made-up values. If a value can't be recovered, it stays unknown.

| Problem in the source                             | What the pipeline does                          |
|---------------------------------------------------|-------------------------------------------------|
| Fare is negative but the total is positive        | Makes the fare positive, which matches the total |
| Fare and total are both negative (a refund)       | Keeps both as they are                          |
| Negative trip distance                            | Makes it positive                               |
| Distance over 250 miles                           | Null                                            |
| Pickup zone 9999                                  | 264, the TLC code for an unknown zone           |
| Missing pickup time, or a drop-off in 1900        | Null                                            |
| Payment type 99 or missing                        | 5, "Unknown"                                    |

## Running it

You need Python 3.8 or later, a Snowflake account, Airflow 2.x with the Snowflake provider, and `dbt-snowflake`.

1. Run [`Snowflake_Stage/setup.sql`](Snowflake_Stage/setup.sql) in a Snowflake worksheet.
2. In Airflow, create a Snowflake connection with the ID `snowflake`. The fields are listed in [`Airflow_Stage`](Airflow_Stage/README.md).
3. In the shell that starts the Airflow scheduler, set the paths and the dbt password:

   ```bash
   export TAXI_DATA_PATH=/path/to/csv/folder
   export TAXI_DBT_PROJECT=/path/to/Dbt_Stage/Dbt
   export TAXI_DBT_VENV=/path/to/dbt-venv
   export TAXI_LOG_DIR=/path/to/logs
   export SNOWFLAKE_PASSWORD='your-password'
   ```

4. Copy `Airflow_Stage/dags/Automation Dag.py` to your Airflow `dags` folder and trigger `snowflake_test_dag`.

Each run replaces the raw table with the CSV files in `TAXI_DATA_PATH`, so running it twice doesn't double the trips.

## Tests

`dbt test` runs 35 checks. Besides unique and non-null keys, they confirm that the fact table has one row per source trip and that its revenue equals the source total.

The models also run on DuckDB, so you can try them without a Snowflake account. CI does this on every push:

```bash
pip install -r ci/requirements.txt
python ci/load_sample.py
(cd Dbt_Stage/Dbt && dbt build --profiles-dir ../../ci)
python ci/plot_dashboard.py
```

---

Maintained by Ahmed Magdi
