"""CLI entry.

From project root: ``PYTHONPATH=src python -m data_project --init --seed``
then ``python -m data_project list`` or ``python -m data_project add NAME -q N``.

Load the full Excel order sheet (all rows): ``python -m data_project load-orders PATH``.

Forecast Q1 2018 daily revenue (train on 2015–2017): ``python -m data_project forecast-seasonal PATH``.

Chart: ``python -m data_project forecast-seasonal PATH --chart`` or ``--chart out.png``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from data_project.db import add_item, get_connection, init_schema, list_items, seed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sample Python + SQL CLI")
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="SQLite database file (default: data/app.db under project root)",
    )
    parser.add_argument("--init", action="store_true", help="Create tables from sql/schema.sql")
    parser.add_argument("--seed", action="store_true", help="Load sql/seed.sql (after --init)")
    sub = parser.add_subparsers(dest="cmd")

    list_p = sub.add_parser("list", help="List all items")
    add_p = sub.add_parser("add", help="Add an item")
    add_p.add_argument("name")
    add_p.add_argument("-q", "--quantity", type=int, default=0)

    load_p = sub.add_parser("load-orders", help="Load the full Excel sheet (all rows) into memory")
    load_p.add_argument("path", type=Path, help="Path to .xlsx file")
    load_p.add_argument(
        "--sheet",
        default="OrderData",
        help="Worksheet name (default: OrderData)",
    )
    load_p.add_argument(
        "--csv",
        type=Path,
        default=None,
        metavar="FILE",
        help="Write the full sheet to a CSV file",
    )

    fc_p = sub.add_parser(
        "forecast-seasonal",
        help="Linear regression on 2015–2017 daily revenue; predict Q1 2018",
    )
    fc_p.add_argument("path", type=Path, help="Path to .xlsx file")
    fc_p.add_argument(
        "--sheet",
        default="OrderData",
        help="Worksheet name (default: OrderData)",
    )
    fc_p.add_argument(
        "--output",
        type=Path,
        default=None,
        metavar="FILE",
        help="Write daily Q1 2018 predictions to CSV (date, predicted_revenue)",
    )
    fc_p.add_argument(
        "--chart",
        nargs="?",
        type=Path,
        const=Path("data/seasonal_forecast.png"),
        default=None,
        metavar="FILE",
        help="Save PNG chart (default path if flag only: data/seasonal_forecast.png)",
    )

    args = parser.parse_args(argv)

    if args.cmd == "load-orders":
        from data_project.order_excel import load_order_sheet

        df = load_order_sheet(args.path, sheet=args.sheet)
        print(f"Loaded {len(df)} rows × {len(df.columns)} columns")
        print("Columns:", ", ".join(map(str, df.columns)))
        if args.csv is not None:
            args.csv.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(args.csv, index=False)
            print(f"Wrote {args.csv}")
        return 0

    if args.cmd == "forecast-seasonal":
        from data_project.seasonal_forecast import run_seasonal_forecast, save_forecast_chart

        r = run_seasonal_forecast(args.path, sheet=args.sheet)
        coef = r.model.coef_
        print(f"Training grid: {r.train_days} days (2015-01-01 .. 2017-12-31)")
        print(
            "Coefficients (trend t, sin, cos): "
            f"{coef[0]:.6f}, {coef[1]:.6f}, {coef[2]:.6f}; intercept {r.model.intercept_:.6f}"
        )
        print(f"Q1 2018 forecast: {len(r.forecast)} days, total predicted revenue {r.forecast.sum():,.2f}")
        if r.metrics:
            print(f"Holdout Q1 2018 vs actual (if present): MAE={r.metrics['mae']:,.2f}, RMSE={r.metrics['rmse']:,.2f}")
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            out = r.forecast.rename("predicted_revenue").to_frame()
            out.index.name = "date"
            out.to_csv(args.output)
            print(f"Wrote {args.output}")
        if args.chart is not None:
            chart_path = save_forecast_chart(r, args.chart)
            print(f"Wrote chart {chart_path}")
        return 0

    conn = get_connection(args.db)
    try:
        if args.init:
            init_schema(conn)
            print("Schema applied.")
        if args.seed:
            seed(conn)
            print("Seed data loaded.")
        if args.cmd == "list":
            for row in list_items(conn):
                print(dict(row))
        elif args.cmd == "add":
            item_id = add_item(conn, args.name, args.quantity)
            print(f"Added item id={item_id}")
        elif not args.init and not args.seed and args.cmd is None:
            parser.print_help()
            return 1
    finally:
        conn.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
