"""Draws docs/trips_by_hour.png from the modelled tables and prints the headline numbers."""

from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
db = duckdb.connect(str(ROOT / "ci" / "taxi_driver_db.duckdb"), read_only=True)

trips, revenue, avg_fare, avg_miles = db.execute("""
    select count(*), sum(total_amount), avg(fare_amount), avg(trip_distance)
    from taxi.taxi_fact
    join taxi.trip_distance_dim using (trip_distance_id_sk)
""").fetchone()
print(f"{trips:,} trips, ${revenue:,.2f} revenue, ${avg_fare:.2f} average fare, {avg_miles:.2f} average miles")

hours = db.execute("""
    select cast(substr(pickup_datetime, 12, 2) as integer) as hour, count(*)
    from taxi.taxi_fact
    join taxi.date_dim using (datetime_id_sk)
    where pickup_datetime is not null
    group by 1
    order by 1
""").fetchall()
known = sum(n for _, n in hours)
peak_hour, peak = max(hours, key=lambda row: row[1])

INK, MUTED, GRID, BLUE = "#191919", "#666666", "#e6e6e6", "#257de0"
plt.rcParams["font.family"] = "DejaVu Sans"
fig, ax = plt.subplots(figsize=(9, 4), dpi=160)
ax.bar([h for h, _ in hours], [n for _, n in hours], width=0.62, color=BLUE)
ax.annotate(f"{peak:,}", (peak_hour, peak), xytext=(0, 4), textcoords="offset points",
            ha="center", color=INK, fontsize=9)
ax.set_xticks(range(0, 24, 3), [f"{h:02d}:00" for h in range(0, 24, 3)])
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
ax.grid(axis="y", color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
ax.tick_params(length=0, colors=MUTED, labelsize=9)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#bbbbbb")
fig.tight_layout(rect=(0, 0, 1, 0.86))
fig.text(0.02, 0.93, "Trips by pickup hour", color=INK, fontsize=13, fontweight="bold")
fig.text(0.02, 0.87, f"July 2025, {known:,} trips with a known pickup time", color=MUTED, fontsize=9)
(ROOT / "docs").mkdir(exist_ok=True)
fig.savefig(ROOT / "docs" / "trips_by_hour.png")
