"""Draws the Overview and Operations pages from the modelled tables in DuckDB."""

from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Taxi_Driver_DashBoard"

PAGE, CARD, BORDER = "#f5f4fa", "#ffffff", "#e4e1f0"
INK, MUTED, GRID = "#191919", "#666666", "#ecebf2"
VIOLET, ORANGE, GREY = "#6a4ce2", "#f47230", "#c9c7d1"
RAMP = LinearSegmentedColormap.from_list("violet", ["#f3f0fd", "#b9aaf3", "#6a4ce2", "#33208a"])
DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
WIDTH, HEIGHT = 1600, 1000

INSTALLED = {font.name for font in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = "Inter" if "Inter" in INSTALLED else "DejaVu Sans"

db = duckdb.connect(str(ROOT / "ci" / "taxi_driver_db.duckdb"), read_only=True)
db.execute("""
    create temp view trips as
    select
        f.fare_amount, f.total_amount, dis.trip_distance,
        cast(d.pickup_datetime as timestamp) as pickup,
        split_part(v.vendor_name, ',', 1) as vendor,
        t.trip_type_name as trip_type,
        p.payment_type_name as payment,
        r.ratecode_id_name as rate_code,
        l.pickup_location_id as zone
    from taxi.taxi_fact f
    join taxi.date_dim d using (datetime_id_sk)
    join taxi.vendor_dim v using (vendor_id_sk)
    join taxi.trip_dim t using (trip_type_sk)
    join taxi.payment_type_dim p using (payment_type_sk)
    join taxi.Rate_Code_Dim r using (ratecode_id_sk)
    join taxi.location_dim l using (location_id_sk)
    join taxi.trip_distance_dim dis using (trip_distance_id_sk)
""")


def rows(sql):
    return db.execute(sql).fetchall()


def money(value):
    value = float(value)
    if value >= 1e6:
        return f"${value / 1e6:.2f}M"
    return f"${value / 1e3:.1f}K" if value >= 1e3 else f"${value:.0f}"


def new_page(title):
    fig = plt.figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=150, facecolor=PAGE)
    fig.text(40 / WIDTH, 1 - 52 / HEIGHT, title, color=INK, fontsize=22, fontweight="bold")
    fig.text(40 / WIDTH, 1 - 80 / HEIGHT, "NYC green taxi, July 2025. Drawn from the dbt models.", color=MUTED, fontsize=11)
    return fig


def card(fig, x, y, w, h):
    """Positions are in pixels from the top left."""
    fig.add_artist(FancyBboxPatch(
        (x / WIDTH, 1 - (y + h) / HEIGHT), w / WIDTH, h / HEIGHT,
        boxstyle="round,pad=0,rounding_size=0.008", mutation_aspect=WIDTH / HEIGHT,
        facecolor=CARD, edgecolor=BORDER, linewidth=1, transform=fig.transFigure, zorder=-1))


def chart(fig, x, y, w, h, title, note, left=60, right=30, bottom=45):
    card(fig, x, y, w, h)
    fig.text((x + 22) / WIDTH, 1 - (y + 34) / HEIGHT, title, color=INK, fontsize=12.5, fontweight="bold")
    fig.text((x + 22) / WIDTH, 1 - (y + 55) / HEIGHT, note, color=MUTED, fontsize=9.5)
    top = 85
    ax = fig.add_axes([(x + left) / WIDTH, 1 - (y + h - bottom) / HEIGHT,
                       (w - left - right) / WIDTH, (h - top - bottom) / HEIGHT])
    ax.set_facecolor("none")
    ax.tick_params(length=0, colors=MUTED, labelsize=9.5)
    for side in ax.spines.values():
        side.set_visible(False)
    return ax


def columns(ax, labels, values, text):
    ax.bar(range(len(values)), values, width=0.55, color=VIOLET)
    for i, value in enumerate(values):
        ax.annotate(text(value), (i, value), xytext=(0, 4), textcoords="offset points",
                    ha="center", color=INK, fontsize=9.5)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_yticks([])
    ax.axhline(0, color="#bbbbbb", linewidth=1)
    ax.margins(y=0.14)


def bars(ax, labels, values, text, colors=VIOLET):
    ax.barh(range(len(values)), values, height=0.5, color=colors)
    for i, value in enumerate(values):
        ax.annotate(text(value), (value, i), xytext=(6, 0), textcoords="offset points",
                    va="center", color=INK, fontsize=9.5)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_xticks([])
    ax.invert_yaxis()
    ax.margins(x=0.16)


def overview():
    fig = new_page("Overview")
    trips, revenue, fare, miles, vendors, dated = rows("""
        select count(*), sum(total_amount), avg(fare_amount), avg(trip_distance),
               count(distinct vendor), count(pickup)
        from trips
    """)[0]
    tiles = [("Total trips", f"{trips:,}"), ("Total revenue", money(revenue)),
             ("Average fare", f"${fare:.2f}"), ("Average distance", f"{miles:.2f} mi"),
             ("Vendors", str(vendors))]
    for i, (label, value) in enumerate(tiles):
        x = 40 + i * 308
        card(fig, x, 105, 288, 110)
        fig.text((x + 22) / WIDTH, 1 - 140 / HEIGHT, label, color=MUTED, fontsize=10.5)
        fig.text((x + 22) / WIDTH, 1 - 190 / HEIGHT, value, color=INK, fontsize=24, fontweight="semibold")

    dated_note = f"{dated:,} trips with a known pickup time"
    by_day = dict(rows("select dayname(pickup), count(*) from trips where pickup is not null group by 1"))
    ax = chart(fig, 40, 235, 750, 355, "Trips by weekday", dated_note, left=25, right=25)
    columns(ax, DAYS, [by_day[d] for d in DAYS], lambda v: f"{v:,}")

    vendor = rows("select vendor, sum(total_amount) from trips group by 1 order by 2 desc")
    ax = chart(fig, 810, 235, 750, 355, "Revenue by vendor", "All trips", left=220, bottom=30)
    bars(ax, [v for v, _ in vendor], [float(r) for _, r in vendor], money)

    by_hour = dict(rows("select hour(pickup), count(*) from trips where pickup is not null group by 1"))
    ax = chart(fig, 40, 610, 750, 355, "Trips by pickup hour", dated_note, left=70)
    ax.bar(range(24), [by_hour.get(h, 0) for h in range(24)], width=0.6, color=VIOLET)
    ax.set_xticks(range(0, 24, 3), [f"{h:02d}:00" for h in range(0, 24, 3)])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)

    distance = rows("""
        select case when trip_distance < 1 then 0 when trip_distance < 2 then 1
                    when trip_distance < 5 then 2 when trip_distance < 10 then 3 else 4 end as band,
               sum(total_amount)
        from trips where trip_distance is not null group by 1 order by 1
    """)
    ax = chart(fig, 810, 610, 750, 355, "Revenue by trip distance", "Miles, leaving out trips with no usable distance", left=25, right=25)
    columns(ax, ["Under 1", "1 to 2", "2 to 5", "5 to 10", "10 or more"],
            [float(r) for _, r in distance], money)
    fig.savefig(OUT / "overview.png", facecolor=PAGE)


def operations():
    fig = new_page("Operations")
    counts = {(v, t): n for v, t, n in rows("select vendor, trip_type, count(*) from trips group by all")}
    vendors = [v for v, in rows("select vendor from trips group by 1 order by count(*) desc")]
    ax = chart(fig, 40, 105, 750, 270, "Trip type by vendor", "Share of trips", left=220, right=40, bottom=52)
    start = [0.0] * len(vendors)
    for kind, color, ink in (("Street-hail", VIOLET, "#ffffff"), ("Dispatch", ORANGE, INK), ("Unknown", GREY, INK)):
        share = [100 * counts.get((v, kind), 0) / sum(n for (w, _), n in counts.items() if w == v) for v in vendors]
        ax.barh(range(len(vendors)), share, left=start, height=0.5, color=color, label=kind,
                edgecolor=CARD, linewidth=2)
        for i, value in enumerate(share):
            if value >= 6:
                ax.text(start[i] + value / 2, i, f"{value:.0f}%", ha="center", va="center", color=ink, fontsize=9.5)
        start = [a + b for a, b in zip(start, share)]
    ax.set_yticks(range(len(vendors)), vendors)
    ax.set_xticks([])
    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.04), ncol=3, frameon=False, fontsize=9.5,
              labelcolor=MUTED, handlelength=1, handleheight=1, borderaxespad=0, borderpad=0.2)

    payment = rows("select payment, count(*) from trips group by 1 order by payment = 'Unknown', 2 desc")
    ax = chart(fig, 810, 105, 750, 270, "Payment method", "Trips. The source has no valid code for the unknown ones.",
               left=120, bottom=25)
    bars(ax, [p for p, _ in payment], [n for _, n in payment], lambda v: f"{v:,}",
         [GREY if p == "Unknown" else VIOLET for p, _ in payment])

    grid = [[0] * 24 for _ in DAYS]
    for day, hour, n in rows("select dayofweek(pickup), hour(pickup), count(*) from trips where pickup is not null group by all"):
        grid[day][hour] = n
    ax = chart(fig, 40, 395, 1520, 280, "Trips by weekday and hour",
               f"{sum(map(sum, grid)):,} trips with a known pickup time", left=115, right=110, bottom=40)
    mesh = ax.pcolormesh(range(25), range(8), grid, cmap=RAMP, vmin=0, edgecolor=CARD, linewidth=2)
    ax.set_xticks([h + 0.5 for h in range(0, 24, 3)], [f"{h:02d}:00" for h in range(0, 24, 3)])
    ax.set_yticks([i + 0.5 for i in range(7)], DAYS)
    ax.invert_yaxis()
    box = ax.get_position()
    bar = fig.colorbar(mesh, cax=fig.add_axes([box.x1 + 0.015, box.y0, 0.008, box.height]))
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, colors=MUTED, labelsize=9)

    zones = rows("select zone, count(*) from trips where zone != 264 group by 1 order by 2 desc limit 6")
    known, = rows("select count(*) from trips where zone != 264")[0]
    ax = chart(fig, 40, 695, 750, 275, "Busiest pickup zones", f"{known:,} trips with a known zone", left=95, bottom=20)
    bars(ax, [f"Zone {z}" for z, _ in zones], [n for _, n in zones], lambda v: f"{v:,}")

    rate = rows("select rate_code, sum(total_amount) from trips group by 1 order by rate_code = 'unknown', 2 desc")
    ax = chart(fig, 810, 695, 750, 275, "Revenue by rate code", "All trips", left=175, bottom=20)
    bars(ax, [r.capitalize() if r == "unknown" else r for r, _ in rate], [float(v) for _, v in rate], money,
         [GREY if r == "unknown" else VIOLET for r, _ in rate])
    fig.savefig(OUT / "operations.png", facecolor=PAGE)


overview()
operations()
