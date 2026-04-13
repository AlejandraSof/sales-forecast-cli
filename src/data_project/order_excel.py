"""Load the full order worksheet from the Learn Data workbook."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DEFAULT_SHEET = "OrderData"


def load_order_sheet(path: Path | str, *, sheet: str = DEFAULT_SHEET) -> pd.DataFrame:
    """Read every row and column from the given Excel sheet (default ``OrderData``)."""
    p = Path(path).expanduser().resolve()
    if not p.is_file():
        raise FileNotFoundError(f"Excel file not found: {p}")
    return pd.read_excel(p, sheet_name=sheet, engine="openpyxl")
