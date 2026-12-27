"""Loads the sample CSV into a local DuckDB file, so dbt can run without Snowflake."""

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "Taxi_Driver_Raw_Data" / "taxi_data.csv"

# dbt expects a database called taxi_driver_db, and DuckDB names it after the file
with duckdb.connect(str(ROOT / "ci" / "taxi_driver_db.duckdb")) as db:
    db.execute("create schema if not exists taxi")
    db.execute(
        "create or replace table taxi.raw_trips as "
        "select * from read_csv(?, header = true, nullstr = 'NULL', all_varchar = true)",
        [str(CSV)],
    )
    print(db.execute("select count(*) from taxi.raw_trips").fetchone()[0], "trips loaded")
