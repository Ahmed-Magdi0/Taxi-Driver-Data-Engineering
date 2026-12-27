# Airflow DAG

`dags/Automation Dag.py` defines `snowflake_test_dag`. It has no schedule, so trigger it by hand.

```mermaid
graph LR
    A[test_connection] --> B[upload_to_stage]
    B --> C[load_data_from_stage_to_table]
    C --> D[run_all_dims]
    D --> E[run_taxi_fact_model]
    E --> F[test_dbt_models]
```

| Task                            | What it does                                                            |
|---------------------------------|-------------------------------------------------------------------------|
| `test_connection`               | Checks that Snowflake is reachable                                      |
| `upload_to_stage`               | Clears `@taxi_stage/raw_trips` and uploads the CSV files                |
| `load_data_from_stage_to_table` | Reloads `RAW_TRIPS` in one transaction, so a failed load keeps the old rows |
| `run_all_dims`                  | Builds the staging views and dimensions                                 |
| `run_taxi_fact_model`           | Builds `TAXI_FACT`                                                      |
| `test_dbt_models`               | Runs `dbt test`                                                         |

A failed task stops the run.

## Setup

Install the Snowflake provider, and dbt in its own virtual environment:

```bash
pip install apache-airflow-providers-snowflake
python -m venv dbt-venv && dbt-venv/bin/pip install dbt-snowflake
```

Create a connection in **Admin → Connections**:

| Field     | Value            |
|-----------|------------------|
| Conn Id   | `snowflake`      |
| Conn Type | Snowflake        |
| Schema    | `TAXI`           |
| Warehouse | `TAXI_DRIVER_WH` |
| Database  | `TAXI_DRIVER_DB` |

Add your account, user and password there too. Airflow stores the password in its own database, so don't commit `airflow.db`.

The DAG reads its paths from environment variables:

| Variable           | Points to                          |
|--------------------|------------------------------------|
| `TAXI_DATA_PATH`   | Folder with the CSV files          |
| `TAXI_DBT_PROJECT` | This repo's `Dbt_Stage/Dbt` folder |
| `TAXI_DBT_VENV`    | dbt virtual environment            |
| `TAXI_LOG_DIR`     | Existing folder for dbt logs       |

`SNOWFLAKE_PASSWORD` must be set as well, because the DAG runs dbt.

dbt output goes to `dimensions.log`, `taxi_fact.log` and `dbt_test.log` in `TAXI_LOG_DIR`. Look there first when a dbt task fails.
