# Odoo 17 – Sales Forecasting & Reorder Assistant

**ERP Lab Mini-Project — 5th Year Industrial Engineering & Mechatronics**

Custom Odoo 17 Community module (`sales_prediction`) that forecasts next month's demand per product using historical sales orders, validates forecasts through backtesting, and helps planners decide whether stock replenishment is required.

## BPMN 2.0 Diagram

![BPMN 2.0 diagram](Bpmn/process1.png)

The project involves two interconnected processes:

- **Operational process:** Order to Delivery.
- **Decision and Analytics process:** Sales Forecasting, implemented by the custom Odoo module.

The two processes exchange information through two message flows: **Confirmed Sales Orders** and **Reorder Suggestion**.

Editable BPMN source: [bpmn/process.bpmn](bpmn/process.bpmn).

## Repository Content

| Path | Description |
|---|---|
| `bpmn/process.bpmn` | Editable BPMN 2.0 diagram |
| `bpmn/process1.png` | BPMN diagram exported as an image |
| `sales_prediction/` | Custom Odoo forecasting module |
| `odoo.conf.example` | Sample Odoo configuration for Windows |

## What the Module Does

1. **Sales data extraction:** Reads confirmed sales order lines (`sale.order.line`) from the last N full months and aggregates quantities by product and month.
2. **Demand forecasting:** Applies three forecasting methods:
   - Moving Average (3 months)
   - Exponential Smoothing (α = 0.5)
   - Linear Regression
3. **Backtesting:** Evaluates each forecasting method through rolling one-step-ahead validation, calculating Mean Absolute Error (MAE) and error percentage.
4. **Automatic method selection:** Selects the method with the lowest backtesting error for each product.
5. **Safety stock calculation:** Computes safety stock using 1.65 × the standard deviation of monthly demand, corresponding approximately to a 95% service level under the usual normality assumptions.
6. **Replenishment decision:** Compares forecast demand plus safety stock against available stock.

The decision rule is:

```python
needed = forecast + safety_stock - available_stock
```

- If `needed > 0`: **Réapprovisionner** — recommends replenishing the calculated quantity, rounded up to the next whole unit.
- Otherwise: **Stock suffisant**.

## Requirements

- Windows
- Odoo 17.0 Community Edition (on-premise installation)
- PostgreSQL
- Odoo Sales application
- Odoo Inventory application

## Installation and Setup

### 1. Install Odoo

Install Odoo 17 Community Edition for Windows and make sure the PostgreSQL service is running.

### 2. Create the directories

Create the following directories:

```text
C:\odoo-data
C:\odoo-custom-addons
```

### 3. Copy the custom module

Copy the `sales_prediction/` folder into:

```text
C:\odoo-custom-addons\
```

### 4. Configure Odoo

Copy `odoo.conf.example` to:

```text
C:\odoo-custom-addons\odoo.conf
```

Configure the paths and database connection parameters according to your local Odoo installation.

### 5. Start Odoo

Open a terminal and execute the following command, replacing `<ODOO17>` with your actual Odoo installation directory:

```powershell
& "C:\Program Files\<ODOO17>\python\python.exe" "C:\Program Files\<ODOO17>\server\odoo-bin" -c "C:\odoo-custom-addons\odoo.conf" -d test -i base --without-demo=all
```

After the initial database setup, subsequent starts do not require `-i base --without-demo=all`.

To upgrade the custom module after modifying its code:

```powershell
& "C:\Program Files\<ODOO17>\python\python.exe" "C:\Program Files\<ODOO17>\server\odoo-bin" -c "C:\odoo-custom-addons\odoo.conf" -d test -u sales_prediction
```

### 6. Access Odoo

Open:

`http://localhost:8070`

Log in using the administrator credentials configured during database creation.

### 7. Install the required applications

Install **Sales** and **Inventory** from the Odoo Apps menu.

Activate Developer Mode through Settings.

### 8. Install the forecasting module

1. Open Apps.
2. Click **Update Apps List**.
3. Search for `Prévision`.
4. Install **Prévision des Ventes & Réapprovisionnement**.

## Usage

1. Navigate to **Sales → Reporting → Prévision des ventes**.
2. Click **Générer des données de test** once. This creates:
   - One demonstration customer.
   - Three storable products with initial stock.
   - Eight monthly confirmed sales orders.
3. Click **Calculer les prévisions**.
4. The module generates one forecasting result per product.
5. Open a result to inspect the backtesting details, including predicted and actual quantities for each validation period.

Saved results are also accessible through:

**Sales → Reporting → Résultats des prévisions**.

## Validation Results

The following results were obtained inside Odoo using the generated test dataset.

| Product | Selected Method | Forecast | Backtest Error | Decision |
|---|---|---:|---:|---|
| Pompe hydraulique P100 | Linear Regression | 19.71 | 7.68% | Reorder (5 units) |
| Vérin pneumatique V20 | Linear Regression | 43.39 | 7.41% | Sufficient Stock |
| Capteur de position C5 | Moving Average | 59.33 | 7.93% | Sufficient Stock |

All three products achieved a backtesting error below 10% on this test dataset.

### Example: Pompe hydraulique P100

- Forecast demand: 19.71 units
- Safety stock: 4.79 units
- Available stock: 20 units

Required replenishment:

```text
19.71 + 4.79 - 20 = 4.50
```

The recommended replenishment quantity is therefore **5 units**.

## Module Structure

```text
sales_prediction/
│
├── __manifest__.py
├── __init__.py
│
├── models/
│   ├── algorithms.py
│   ├── prediction.py
│   └── forecast.py
│
├── security/
│   └── ir.model.access.csv
│
└── views/
    └── sale_dashboard.xml
```

| File | Responsibility |
|---|---|
| `__manifest__.py` | Module metadata, dependencies and data files |
| `models/algorithms.py` | Forecasting methods, backtesting and safety stock calculations |
| `models/prediction.py` | Data extraction, forecasting execution, method selection and replenishment decisions |
| `models/forecast.py` | Persistent forecasting result model |
| `security/ir.model.access.csv` | Model access permissions |
| `views/sale_dashboard.xml` | Forecasting wizard, results views and reporting menus |

## Limitations

- The demonstration dataset contains only eight months of historical sales.
- Seasonal demand patterns are not explicitly modelled.
- Forecast accuracy depends on the quality and quantity of historical sales data.
- Replenishment suggestions support the planner's decision; they do not automatically create purchase orders.

## Project Objective

The objective is to integrate a demand forecasting and replenishment decision-support system into an ERP environment.

By combining historical sales analysis, forecasting algorithms, backtesting and inventory data, the module helps planners anticipate future demand and identify potential replenishment requirements.
