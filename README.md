# OmniRisk — Transaction Risk & Drift Monitoring

OmniRisk is an educational, API-first project that demonstrates a practical analytics workflow for transaction screening. It combines user-history features, robust statistical checks, an Isolation Forest anomaly model, and feature-distribution drift tests behind a FastAPI service.

## What it does
- Generates a reproducible synthetic transaction dataset.
- Explores transaction amounts and categorical patterns.
- Builds simple velocity, user-history, new-device, and cross-border features.
- Uses Modified Z-scores and IQR bounds as statistical signals.
- Provides an Isolation Forest model for unsupervised anomaly scoring.
- Compares reference and current feature distributions with PSI and a two-sample KS test.
- Exposes ingestion, scoring, drift, and health endpoints.

## Important scope notes
This is a portfolio/research prototype, not a production fraud platform. The generated data is synthetic. The score is a screening score, not a calibrated probability of fraud. No confirmed fraud labels are available, so model evaluation should focus on anomaly-ranking behaviour and controlled synthetic scenarios. PSI and KS detect changes in feature distributions; they do not prove concept drift.

The API's sliding-window history is in memory and resets on restart. DuckDB stores ingested records locally. Redis is intentionally not required in this reproducible starter; it can be added later as a deployment extension.

## Setup in JupyterLab
1. Extract the ZIP.
2. Open the extracted `OmniRisk` folder in JupyterLab.
3. Open a terminal in JupyterLab and run:
   ```bash
   python -m venv .venv
   ```
   Activate the environment, then:
   ```bash
   pip install -r requirements.txt
   ```
4. Start JupyterLab from this folder:
   ```bash
   jupyter lab
   ```
5. Run the notebooks in numerical order. Each notebook is self-contained about the step it demonstrates and uses the project root as its working directory.

## Run the API
From the project root:
```bash
uvicorn app.main:app --reload
```
Open `http://127.0.0.1:8000/docs` for interactive API documentation and `http://127.0.0.1:8000/health` for a health check.

## API endpoints
- `POST /api/v1/transactions/ingest` — persist a batch of transactions and update in-memory user history.
- `POST /api/v1/risk/score` — create a feature snapshot and return a screening score.
- `POST /api/v1/monitoring/drift` — compare two numeric samples using PSI and KS.

## Repository guide
- `app/engine/`: feature, statistical, anomaly, and drift logic.
- `app/api/`: FastAPI routes.
- `app/db/`: in-memory state and DuckDB persistence.
- `data/`: synthetic data generator and generated local data.
- `notebooks/`: seven focused analysis notebooks.
- `tests/`: basic unit and API checks.

## Suggested portfolio discussion
Explain the end-to-end flow, why robust statistics complement an unsupervised model, how PSI/KS are interpreted, the limits of synthetic data, and what would be required before using a risk score in a real payment workflow.


## Streamlit dashboard

The project includes a Streamlit interface in `dashboard.py`. It talks to the FastAPI service for risk scoring and drift checks, and reads the local DuckDB transaction table for the overview and explorer pages.

Install the full requirements from the project root:
```bash
pip install -r requirements.txt
```

Open **two terminals** in the `OmniRisk` project folder.

Terminal 1 — start the API:
```bash
uvicorn app.main:app --reload
```

Terminal 2 — start the dashboard:
```bash
streamlit run dashboard.py
```

Streamlit will print a local URL, usually `http://localhost:8501`. Keep the API terminal running while using the dashboard.

Dashboard sections:
- Overview: stored transaction counts, amount summaries, activity and recent records.
- Risk Checker: submits a transaction to the existing scoring endpoint.
- Anomaly Monitor: shows an amount-based IQR review list from stored transactions.
- Drift Monitoring: submits reference/current samples to the drift endpoint.
- Transaction Explorer: filters stored records and exports the filtered view to CSV.

The dashboard is an educational interface. It does not make payment decisions or label transactions as confirmed fraud. The API's Isolation Forest is not fitted automatically at startup in this starter, so its anomaly contribution remains zero until a model-training/loading workflow is added.
