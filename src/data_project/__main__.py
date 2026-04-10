"""CLI entry.

From project root: ``PYTHONPATH=src python -m data_project --init --seed``
then ``python -m data_project list`` or ``python -m data_project add NAME -q N``.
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

    args = parser.parse_args(argv)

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
