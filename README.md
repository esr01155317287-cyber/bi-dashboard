# 📊 Executive BI Dashboard

Interactive Superstore retail sales dashboard built with **Streamlit + Plotly** (BIDM – Section 5, Assignment 3).

🔗 **Live app:** `<https://esraa-bi-dashboard.streamlit.app/>`

## Screenshots

!\[Dashboard](screenshots/dashboard.png)
!\[Drilldown](screenshots/drilldown.png)

## Features

* 4 sidebar filters (date, region, category, segment) with empty-state handling
* 5 KPI cards with deltas vs previous period and a margin target
* 4 interactive Plotly charts: trend, comparison, relationship (discount vs profit), drilldown
* Automated insight + filtered CSV download
* Cached data loading (`@st.cache\_data`) via relative path

## Dataset

[Superstore Dataset (Kaggle)](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) – 9,994 retail order lines (2014–2017) across 4 US regions.
`prepare\_data.py` cleans the raw file (encoding, dates, columns) and writes `data/superstore.csv`.

## Run locally

```bash
python -m venv .venv
.venv\\Scripts\\Activate.ps1        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

## Business Recommendations

1. **Cap discounts at \~20%** – deeper discounts (30%+) push margins toward zero or negative.
2. **Double down on Technology in top regions** – highest profit per order; prioritise stock and promotions there.
3. **Review or reprice loss-making sub-categories** shown in the drilldown (low-margin Furniture lines first).

## Deploy

Push to GitHub → [share.streamlit.io](https://share.streamlit.io) → New app → select repo, branch `main`, file `app.py`.

