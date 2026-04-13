# Sales-Forecast Analysis 

**Python + SQLite** sample application that loads order data from Excel, maintains a small **SQLite** database, and runs a **seasonal linear regression** to forecast **daily revenue** for **Q1 2018** using **2015–2017** history—with optional **CSV** export and **PNG** charts.

**Suggested GitHub repository description (paste when creating the repo):**

> Python CLI with SQLite; Excel order import; OLS trend + seasonal harmonics to forecast Q1 2018 daily revenue; matplotlib charts.

## Features

- **SQLite** schema and CLI for `items` (name, quantity, timestamps).
- **Excel** (`.xlsx`): load the full **OrderData** sheet with pandas/openpyxl.
- **Seasonal forecaster**: daily revenue = `Quantity × Price (SRP)` by **Order Date**; train on **2015-01-01 … 2017-12-31**; predict **2018-01-01 … 2018-03-31** using `sklearn.linear_model.LinearRegression` with trend + annual **sin/cos** features.
- **Charts**: save a time-series figure (training actuals + Q1 forecast).

## Visual: seasonal forecast

The chart below shows **actual daily revenue** during the training window (blue) and **predicted daily revenue** for Q1 2018 (orange), with a vertical marker at the start of the forecast period.

![Seasonal linear forecast: daily revenue (training vs Q1 2018 prediction)](assets/seasonal_forecast.png)

## Requirements

- Python **3.9+**
- Dependencies: see [`pyproject.toml`](pyproject.toml) (pandas, openpyxl, scikit-learn, matplotlib).

## Setup

```bash
cd Data-Project
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
# or: pip install pandas openpyxl scikit-learn matplotlib
```

Run modules with `PYTHONPATH=src` if the package is not installed in editable mode:

```bash
export PYTHONPATH=src   # Windows: set PYTHONPATH=src
```

## Usage

Initialize the database and (optionally) seed:

```bash
python -m data_project --init --seed
```

List items / add an item:

```bash
python -m data_project list
python -m data_project add "Widget" -q 3
```

Load an Excel workbook (default sheet `OrderData`):

```bash
python -m data_project load-orders /path/to/orders.xlsx
python -m data_project load-orders /path/to/orders.xlsx --csv data/export.csv
```

Seasonal forecast + optional CSV and chart:

```bash
python -m data_project forecast-seasonal /path/to/orders.xlsx
python -m data_project forecast-seasonal /path/to/orders.xlsx --output data/q1_2018_forecast.csv
python -m data_project forecast-seasonal /path/to/orders.xlsx --chart assets/seasonal_forecast.png
```

`--chart` with no path writes `data/seasonal_forecast.png` by default. Regenerate the README figure with:

```bash
python -m data_project forecast-seasonal /path/to/orders.xlsx --chart assets/seasonal_forecast.png
```

## Project layout

| Path | Purpose |
|------|---------|
| `sql/schema.sql` | SQLite tables |
| `sql/seed.sql` | Sample seed data |
| `src/data_project/` | Package: `db`, `order_excel`, `seasonal_forecast`, CLI |
| `assets/seasonal_forecast.png` | Example forecast chart (for this README) |

## Publish to GitHub

1. Create a **new repository** on [GitHub](https://github.com/new) (no README/license if this repo already has them).
2. From this project directory:

```bash
git add .
git status
git commit -m "Add README, seasonal forecast, Excel loader, and chart assets"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

Replace `YOUR_USERNAME` and `YOUR_REPO` with your account and repository name. Use SSH if you prefer: `git@github.com:YOUR_USERNAME/YOUR_REPO.git`.

## License

Add a `LICENSE` file if you plan to distribute the project.
