# Odoo 17 Sales Forecasting

Custom Odoo 17 module that forecasts next month's sales for each product and tells you whether to reorder. ERP lab mini-project, Industrial Engineering & Mechatronics.

![BPMN diagram](Bpmn/process1.png)

The diagram shows two processes: order to delivery, and the sales forecasting done by the module. They exchange two messages: "Confirmed Sales Orders" and "Reorder Suggestion".

## Files

- `bpmn/` – the BPMN diagram (`process.bpmn` and `process1.png`)
- `sales_prediction/` – the Odoo module
- `odoo.conf.example` – sample configuration

## How it works

For each product, the module takes the monthly sales of the last 8 months and forecasts the next month with three methods: moving average, exponential smoothing and linear regression. It tests each method on past months (backtesting) and keeps the most accurate one.

Then it checks the stock:

```
needed = forecast + safety stock - available stock
```

If `needed` is above 0, the module recommends reordering that quantity. Otherwise the stock is sufficient. Safety stock is 1.65 × the standard deviation of monthly sales.

## Setup

1. Install Odoo 17 Community on Windows (PostgreSQL is included).
2. Create the folders `C:\odoo-data` and `C:\odoo-custom-addons`.
3. Copy `sales_prediction/` into `C:\odoo-custom-addons\`.
4. Copy `odoo.conf.example` to `C:\odoo-custom-addons\odoo.conf` and set your Odoo folder in `addons_path`.
5. Start Odoo (replace `<ODOO17>` with your install folder name):
   ```
   "C:\Program Files\<ODOO17>\python\python.exe" "C:\Program Files\<ODOO17>\server\odoo-bin" -c "C:\odoo-custom-addons\odoo.conf" -d test -i base --without-demo=all
   ```
   On the next starts, remove `-i base --without-demo=all`. After changing the code, start once with `-u sales_prediction`.
6. Open http://localhost:8070, log in with `admin` / `admin`, install **Sales** and **Inventory**, and activate developer mode.
7. Go to Apps, click **Update Apps List**, and install **Prévision des Ventes & Réapprovisionnement**.

## Usage

Go to **Sales → Reporting → Prévision des ventes**, click **Générer des données de test** (once), then **Calculer les prévisions**. Open a line to see the backtest.

## Results (test data)

| Product | Method | Forecast | Safety stock | Stock | To order | Backtest error | Decision |
|---|---|---|---|---|---|---|---|
| Pompe hydraulique P100 | Linear regression | 19.71 | 4.79 | 20 | 5 | 7.68 % | Reorder |
| Vérin pneumatique V20 | Linear regression | 43.39 | 7.41 | 150 | 0 | 5.39 % | Stock sufficient |
| Capteur de position C5 | Moving average | 59.33 | 7.91 | 400 | 0 | 7.93 % | Stock sufficient |

The backtest error is the average gap between the predicted and the real sales over the past months. All three are below 8 %.

Example for P100: 19.71 + 4.79 − 20 = 4.50, so 5 units are ordered.
