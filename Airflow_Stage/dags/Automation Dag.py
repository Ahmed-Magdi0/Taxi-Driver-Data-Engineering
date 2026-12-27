from datetime import datetime
from airflow import DAG
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator
from airflow.operators.python import PythonOperator
from airflow.providers.snowflake.hooks.snowflake import SnowflakeHook
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup
import glob
import os


# === PATHS ===
LOCAL_DATA_PATH = os.getenv("TAXI_DATA_PATH", "/home/khaled/taxi_data/")
DBT_PROJECT_DIR = os.getenv("TAXI_DBT_PROJECT", "/home/khaled/fat/taxi_driver_project")
DBT_VENV = os.getenv("TAXI_DBT_VENV", "/home/khaled/dbt-env")
LOG_DIR = os.getenv("TAXI_LOG_DIR", "/home/khaled/fat/logs")

# Its own folder, so files left in the stage by earlier runs are not loaded
STAGE_PATH = "@taxi_stage/raw_trips"


# === FUNCTIONS ===
def upload_to_stage_func():
    hook = SnowflakeHook(snowflake_conn_id="snowflake")
    files = sorted(glob.glob(os.path.join(LOCAL_DATA_PATH, "*.csv")))
    if not files:
        raise FileNotFoundError(f"No CSV files found in {LOCAL_DATA_PATH}")
    hook.run(f"REMOVE {STAGE_PATH}")
    for file in files:
        hook.run(f"PUT 'file://{file}' {STAGE_PATH} OVERWRITE = TRUE")


def dbt_command(command, log_file):
    return (
        "set -e\n"
        f"source {DBT_VENV}/bin/activate\n"
        f"cd {DBT_PROJECT_DIR}\n"
        f"dbt {command} >> {LOG_DIR}/{log_file} 2>&1\n"
    )


# === DAG DEFINITION ===
with DAG(
    dag_id="snowflake_test_dag",
    start_date=datetime(2025, 10, 17),
    schedule=None,
    catchup=False,
    description="Load --> Transform --> Test pipeline using Snowflake + DBT",
) as dag:

    # GROUP 1: Snowflake Stage
    with TaskGroup("snowflake_stage", tooltip="Load CSV files into Snowflake") as snowflake_stage:
        test_conn = SQLExecuteQueryOperator(
            task_id="test_connection",
            conn_id="snowflake",
            sql="SELECT CURRENT_VERSION();",
        )

        upload_to_stage = PythonOperator(
            task_id="upload_to_stage",
            python_callable=upload_to_stage_func
        )

        # Full reload in one transaction: a failed COPY leaves the old rows in place.
        # FORCE is needed because Snowflake skips files it has already loaded.
        load_data_from_stage_to_table = SQLExecuteQueryOperator(
            task_id="load_data_from_stage_to_table",
            conn_id="snowflake",
            autocommit=False,
            split_statements=True,
            sql=f"""
                DELETE FROM raw_trips;
                COPY INTO raw_trips
                FROM {STAGE_PATH}
                FILE_FORMAT = (
                    TYPE = CSV
                    FIELD_OPTIONALLY_ENCLOSED_BY='"'
                    SKIP_HEADER=1
                    NULL_IF=('NULL')
                )
                FORCE = TRUE;
            """,
        )

        # Internal order of group
        test_conn >> upload_to_stage >> load_data_from_stage_to_table

    #  GROUP 2: DBT Transformation
    with TaskGroup("dbt_transformation", tooltip="Run DBT dimension and fact models") as dbt_transformation:
        run_all_dims = BashOperator(
            task_id="run_all_dims",
            bash_command=dbt_command("run --exclude taxi_fact", "dimensions.log"),
        )

        run_dbt_taxi_fact = BashOperator(
            task_id="run_taxi_fact_model",
            bash_command=dbt_command("run --select taxi_fact", "taxi_fact.log"),
        )

        run_all_dims >> run_dbt_taxi_fact

    # GROUP 3: DBT Testing
    with TaskGroup("dbt_testing", tooltip="Test DBT models after transformation") as dbt_testing:
        test_dbt_model = BashOperator(
            task_id="test_dbt_models",
            bash_command=dbt_command("test", "dbt_test.log"),
        )

    # === Dependencies Between Groups ===
    snowflake_stage >> dbt_transformation >> dbt_testing
