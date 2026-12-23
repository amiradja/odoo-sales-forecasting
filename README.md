# Odoo 17 – Sales Forecasting & Reorder Assistant

ERP lab mini-project (5th year Industrial Engineering & Mechatronics).
Custom Odoo 17 Community module `sales_prediction`: it forecasts next month's demand per
product from historical sales orders, validates the forecast by backtesting, and tells the
planner whether to reorder.

## BPMN 2.0 diagram

![BPMN 2.0 diagram](bpmn/process.svg)

Two interconnected processes: the operational flow (order to delivery) and the decision /
analytics flow (sales forecasting, implemented by the Odoo module). Two message flows
exchange data between them: *Confirmed Sales Orders* and *Reorder Suggestion*.

## Repository content

| Path | Content |
|---|---|
| `bpmn/process.svg` | BPMN 2.0 diagram (image) |
| `bpmn/process.bpmn` | BPMN 2.0 source file of the same diagram (opens at https://demo.bpmn.io/) |
| `sales_prediction/` | The custom Odoo module (manifest, Python models, XML views, security) |
| `odoo.conf.example` | Sample Odoo configuration for the Windows on-premise setup |

## What the module does

1. Reads confirmed sales order lines (`sale.order.line`) of the last N full months and
   aggregates them by product and month.
2. Runs three forecasting methods: moving average (3 months), exponential smoothing
   (alpha = 0.5) and linear regression.
3. **Backtests** each method (rolling one-step-ahead validation) and keeps the one with the
   lowest error (MAE and error %).
4. Computes the safety stock (1.65 × standard deviation of monthly demand, about 95 % service level).
5. Decision rule: `needed = forecast + safety stock − forecasted stock`.
   If `needed > 0` the result is **Réapprovisionner** (order `needed`, rounded up),
   otherwise **Stock suffisant**.

## Requirements

- Windows, Odoo 17.0 Community (on-premise installer, which includes Python)
- PostgreSQL running on port 5432 with the user `openpg` / `openpgpwd` (installer default)
- Odoo apps **Sales** and **Inventory**

## Setup

1. Install Odoo 17 Community and make sure the PostgreSQL service is running.
2. Create `C:\odoo-data` and `C:\odoo-custom-addons`.
3. Copy the folder `sales_prediction/` into `C:\odoo-custom-addons\`.
4. Copy `odoo.conf.example` to `C:\odoo-custom-addons\odoo.conf` and set your Odoo install folder in `addons_path`.
5. Start Odoo (replace `<ODOO17>` with your folder name):
   ```
   "C:\Program Files\<ODOO17>\python\python.exe" "C:\Program Files\<ODOO17>\server\odoo-bin" -c "C:\odoo-custom-addons\odoo.conf" -d test -i base --without-demo=all
   ```
   After the first start, remove `-i base --without-demo=all`.
6. Open http://localhost:8070 and log in with `admin` / `admin`.
7. Install the apps **Sales** and **Inventory**, then activate the developer mode
   (Settings → Activate the developer mode).
8. Apps → **Update Apps List**, search for "Prévision" and install
   **Prévision des Ventes & Réapprovisionnement**.
   To reload after a code change, start Odoo once with `-u sales_prediction`.

## Usage

1. **Sales → Reporting → Prévision des ventes**.
2. Click **Générer des données de test** (once): creates 1 customer, 3 storable products
   with initial stock and 8 monthly confirmed orders.
3. Click **Calculer les prévisions**: one result line per product, red = reorder, green = sufficient stock.
4. Open a line to see the backtest detail (predicted vs actual per month).
   Saved results are also under **Sales → Reporting → Résultats des prévisions**.

## Validation (test data)

| Product | Method chosen | Forecast | Backtest error | Decision |
|---|---|---|---|---|
| Pompe hydraulique P100 | Linear regression | 19.7 | 7.7 % | Reorder (about 5 units) |
| Vérin pneumatique V20 | Linear regression | 43.4 | 5.4 % | Sufficient stock |
| Capteur de position C5 | Moving average | 59.3 | 7.9 % | Sufficient stock |

## Module structure

```
sales_prediction/
├── __manifest__.py
├── models/
│   ├── algorithms.py     # forecasting methods, backtest, safety stock (pure Python)
│   ├── prediction.py     # wizard: data extraction, method selection, decision, test data
│   └── forecast.py       # stored results (sales.forecast)
├── security/ir.model.access.csv
└── views/sale_dashboard.xml   # wizard form, results list/form, menus
```
