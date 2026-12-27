# Dashboard

![Overview](overview.png)

![Operations](operations.png)

`ci/plot_dashboard.py` draws both pages from the dbt models, using the sample data in this repo.

## Power BI

`Dashboard_Taxi.pbix` is the interactive version. It reads the star schema from Snowflake (`TAXI_DRIVER_DB.TAXI`). The copy saved here still holds an earlier load with duplicated trips, so refresh it before using its numbers:

1. Open the file in Power BI Desktop.
2. Go to **File → Options and settings → Data source settings** and enter your own Snowflake credentials.
3. Click **Refresh** on the Home ribbon.
