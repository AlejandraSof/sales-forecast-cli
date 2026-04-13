"""Seasonal daily revenue forecast: train 2015–2017, predict Q1 2018 (OLS + annual harmonics)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from data_project.order_excel import load_order_sheet

ORDER_DATE = "Order Date"
QTY = "Quantity"
PRICE = "Price (SRP)"

ORIGIN = pd.Timestamp("2015-01-01")
PERIOD = 365.25
TRAIN_START = pd.Timestamp("2015-01-01")
TRAIN_END = pd.Timestamp("2017-12-31")
FORECAST_START = pd.Timestamp("2018-01-01")
FORECAST_END = pd.Timestamp("2018-03-31")


def prepare_daily_revenue(df: pd.DataFrame) -> pd.Series:
    """Daily total revenue (Quantity × Price) indexed by calendar date."""
    need = [ORDER_DATE, QTY, PRICE]
    missing = [c for c in need if c not in df.columns]
    if missing:
        raise KeyError(f"Missing columns: {missing}. Found: {list(df.columns)}")

    d = df.loc[:, need].copy()
    d[ORDER_DATE] = pd.to_datetime(d[ORDER_DATE], errors="coerce")
    d[QTY] = pd.to_numeric(d[QTY], errors="coerce")
    d[PRICE] = pd.to_numeric(d[PRICE], errors="coerce")
    d = d.dropna(subset=[ORDER_DATE, QTY, PRICE])
    d["_day"] = d[ORDER_DATE].dt.normalize()
    d["revenue"] = d[QTY] * d[PRICE]
    daily = d.groupby("_day", as_index=True)["revenue"].sum()
    daily.index = pd.DatetimeIndex(daily.index).normalize()
    daily.name = "revenue"
    return daily


def _feature_matrix(dates: pd.DatetimeIndex | pd.Index) -> np.ndarray:
    t = np.array(
        [(pd.Timestamp(x).normalize() - ORIGIN).days for x in dates],
        dtype=float,
    )
    ang = 2 * math.pi * t / PERIOD
    return np.column_stack([t, np.sin(ang), np.cos(ang)])


@dataclass
class SeasonalForecastResult:
    model: LinearRegression
    forecast: pd.Series
    train_days: int
    metrics: dict[str, float] | None
    daily: pd.Series


def fit_forecast_q1_2018(daily: pd.Series) -> SeasonalForecastResult:
    """Fit on full daily grid 2015–2017 (zero-fill); predict Q1 2018."""
    train_idx = pd.date_range(TRAIN_START, TRAIN_END, freq="D")
    y_train = daily.reindex(train_idx, fill_value=0.0).astype(float)
    X_train = _feature_matrix(y_train.index)

    model = LinearRegression()
    model.fit(X_train, y_train.values)

    forecast_idx = pd.date_range(FORECAST_START, FORECAST_END, freq="D")
    X_fc = _feature_matrix(forecast_idx)
    pred = model.predict(X_fc)
    forecast = pd.Series(pred, index=forecast_idx, name="predicted_revenue")

    metrics: dict[str, float] | None = None
    actual = daily.reindex(forecast_idx, fill_value=0.0).astype(float)
    if float(actual.sum()) > 0:
        err = forecast.values - actual.values
        metrics = {
            "mae": float(np.mean(np.abs(err))),
            "rmse": float(np.sqrt(np.mean(err**2))),
        }

    return SeasonalForecastResult(
        model=model,
        forecast=forecast,
        train_days=len(train_idx),
        metrics=metrics,
        daily=daily,
    )


def run_seasonal_forecast(
    path: str | Path,
    *,
    sheet: str = "OrderData",
) -> SeasonalForecastResult:
    """Load workbook, build daily revenue, fit model, return Q1 2018 forecast."""
    df = load_order_sheet(path, sheet=sheet)
    daily = prepare_daily_revenue(df)
    return fit_forecast_q1_2018(daily)


def save_forecast_chart(
    result: SeasonalForecastResult,
    output_path: str | Path,
    *,
    dpi: int = 120,
) -> Path:
    """Save a PNG: daily actual revenue (2015–2017) and Q1 2018 predicted revenue."""
    import os

    # Writable config dir if ~/.matplotlib is unavailable (CI, sandbox).
    _root = Path(__file__).resolve().parents[2]
    _mpl_dir = _root / "data" / ".mplconfig"
    _mpl_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(_mpl_dir))

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt

    out = Path(output_path).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    train_idx = pd.date_range(TRAIN_START, TRAIN_END, freq="D")
    actual_train = result.daily.reindex(train_idx, fill_value=0.0).astype(float)

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(
        actual_train.index,
        actual_train.values,
        color="steelblue",
        linewidth=0.8,
        alpha=0.9,
        label="Actual daily revenue (train: 2015–2017)",
    )
    ax.plot(
        result.forecast.index,
        result.forecast.values,
        color="darkorange",
        linewidth=1.5,
        label="Predicted daily revenue (Q1 2018)",
    )
    ax.axvline(
        x=FORECAST_START,
        color="gray",
        linestyle="--",
        linewidth=1,
        alpha=0.7,
    )
    ax.set_title("Seasonal linear forecast: daily revenue")
    ax.set_xlabel("Date")
    ax.set_ylabel("Revenue")
    ax.legend(loc="upper left")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
    fig.autofmt_xdate()
    fig.tight_layout()

    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    return out
