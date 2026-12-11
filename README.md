
# AI Inventory Intelligence System

A portfolio project for inventory analytics, replenishment planning and operational decision support.

## Features
- Upload an inventory CSV or use the synthetic sample data.
- Calculate closing stock and inventory value.
- Flag products at/below reorder levels.
- Estimate days of stock cover.
- Suggest replenishment quantities.
- Visualise demand trends and download a report.
- Generate a rule-based inventory briefing.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## CSV format
Required columns: `date, product, category, opening_stock, received, sold, unit_cost, reorder_level`.

## Important
The included data is synthetic and intended for demonstration. Replace it only with data you are authorised to use. Validate supplier lead times, safety stock and business rules before operational use.

## Suggested future enhancements
Add PostgreSQL, supplier lead-time modelling, seasonal forecasting, user authentication and an LLM-generated explanation layer.
