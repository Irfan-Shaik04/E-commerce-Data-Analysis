# E-commerce Data Analysis

A beginner-friendly Python and Streamlit portfolio project for exploring customer purchase behavior, best-selling categories, average order value, and revenue trends.

## What the dashboard includes

- KPI cards for net revenue, orders, average order value, customers, and repeat customer rate.
- Interactive filters for date range, category, and region.
- Monthly revenue trend, best-selling categories by units, customer order frequency, and order value distribution.
- A category performance table and customer summary.
- A downloadable CSV containing the filtered order lines.
- A synthetic sample dataset with 180 order lines, ready to explore.

## Project structure

```text
ecommerce-data-analysis/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── sample_data/
    └── orders_sample.csv
```

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS or Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install the packages and start the dashboard:

   ```bash
   python -m pip install -r requirements.txt
   streamlit run app.py
   ```

5. The sample dashboard loads automatically. Upload your own CSV from the sidebar to analyze another dataset.

## CSV format

The uploaded CSV must have one row per product line in an order and these columns:

| Column | Meaning | Example |
| --- | --- | --- |
| `order_id` | Unique order identifier | `ORD00001` |
| `customer_id` | Customer identifier | `C0012` |
| `order_date` | Date and optional time | `2025-04-18 14:20:00` |
| `category` | Product category | `Electronics` |
| `product` | Product name | `Wireless Headphones` |
| `quantity` | Units in this line | `2` |
| `unit_price` | Price per unit before discount | `79.99` |
| `discount_pct` | Discount percentage from 0 to 100 | `10` |
| `payment_method` | How the order was paid | `Credit Card` |
| `region` | Customer or delivery region | `North` |

The app calculates line revenue as `quantity × unit_price × (1 − discount_pct / 100)`. Average order value is calculated after grouping all product lines with the same order ID. Orders spanning multiple categories are included in each category's order count, so category order counts may add up to more than total orders.

## Analysis notes

The repeat customer rate is the share of customers with more than one order inside the currently selected filters. It can therefore change when the date range, categories, or region selection changes. The sample data is synthetic; it is useful for demonstrating the dashboard but should not be presented as real business results. Revenue excludes shipping, tax, refunds, and costs.

## Upload to your GitHub repository

1. Create a new empty repository on GitHub, for example `ecommerce-data-analysis`.
2. On the repository page, choose **Add file → Upload files**.
3. Drag the contents of this project folder into the upload area. Include `app.py`, `sample_data/`, `README.md`, `requirements.txt`, and `.gitignore`.
4. Enter a commit message such as `Add e-commerce analysis dashboard` and select **Commit changes**.
5. Confirm the README displays correctly and the sample CSV is visible in `sample_data/`.

This project is prepared locally and has not been published or pushed to GitHub.

## Resume-ready summary

Built an interactive e-commerce analytics dashboard in Python and Streamlit to analyze customer purchasing frequency, best-selling categories, average order value, and revenue trends. Added date, category, and region filters with downloadable filtered data.

## Ideas to extend it

- Add cohort retention analysis by each customer's first purchase month.
- Compare revenue and order counts year over year.
- Add product-level sales ranking and payment-method analysis.
- Add a forecast for monthly revenue and explain its limitations.
- Add tests for revenue calculations and order-level aggregations.
