# Power BI dashboard

`Dashboard_Taxi.pbix` reads the star schema from Snowflake (`TAXI_DRIVER_DB.TAXI`) and has two pages, Overview and Operations.

To refresh it:

1. Open the file in Power BI Desktop.
2. Go to **File → Options and settings → Data source settings** and enter your own Snowflake credentials.
3. Click **Refresh** on the Home ribbon.

`Overview.jpg` and `Operations.jpg` were taken before duplicate loads were fixed, so their totals are higher than the current data.
