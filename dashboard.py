from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd
import requests
import streamlit as st

from app.core.config import DB_PATH

API_BASE = "http://127.0.0.1:8000"
st.set_page_config(page_title="OmniRisk | Risk Intelligence", page_icon="🛡️", layout="wide")

# A small amount of CSS gives the app a consistent fintech-style visual identity.
st.markdown("""
<style>
.stApp { background: #08111f; color: #e8eef8; }
[data-testid="stHeader"] { background: rgba(8,17,31,0.9); }
[data-testid="stSidebar"] { background: #0d1a2b; }
[data-testid="stMetric"] {
    background: #101f33; border: 1px solid #203650;
    padding: 15px 17px; border-radius: 12px;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #203650 !important; border-radius: 12px;
}
h1, h2, h3 { color: #f3f7ff; }
.small-muted { color: #9fb0c7; font-size: 0.9rem; }
div.stButton > button {
    background: #2477e8; color: white; border: 0; border-radius: 8px;
    min-height: 2.6rem; font-weight: 600;
}
div.stButton > button:hover { background: #3989f5; color: white; }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ OmniRisk")
st.caption("Transaction risk intelligence · anomaly screening · distribution drift")

with st.sidebar:
    st.markdown("## OMNIRISK")
    st.caption("RISK INTELLIGENCE PLATFORM")
    page = st.radio(
        "Navigation",
        ["Overview", "Risk Checker", "Anomaly Monitor", "Drift Monitoring", "Transaction Explorer"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Backend status**")
    try:
        health = requests.get(f"{API_BASE}/health", timeout=2)
        health.raise_for_status()
        st.success("API connected")
        st.caption(f"Stored transactions: {health.json().get('stored_transactions', 0)}")
    except requests.RequestException:
        st.error("API not connected")
        st.caption("Start the FastAPI server in a terminal first.")
    st.caption("Educational prototype · synthetic data")

def api_post(path, payload):
    try:
        response = requests.post(f"{API_BASE}{path}", json=payload, timeout=15)
        response.raise_for_status()
        return response.json(), None
    except requests.RequestException as exc:
        detail = getattr(getattr(exc, "response", None), "text", None)
        return None, detail or str(exc)

def read_transactions():
    if not Path(DB_PATH).exists():
        return pd.DataFrame()
    try:
        with duckdb.connect(str(DB_PATH), read_only=True) as con:
            return con.execute("SELECT * FROM transactions ORDER BY timestamp DESC").df()
    except Exception:
        return pd.DataFrame()

def risk_color(band):
    return {"high": "🔴", "medium": "🟠", "low": "🟢"}.get(str(band).lower(), "⚪")

if page == "Overview":
    st.subheader("Overview")
    st.markdown('<p class="small-muted">A live snapshot of the transactions stored by the OmniRisk API.</p>', unsafe_allow_html=True)
    df = read_transactions()
    total = len(df)
    if total and "amount" in df:
        avg_amount = float(df["amount"].mean())
        largest = float(df["amount"].max())
    else:
        avg_amount, largest = 0.0, 0.0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Transactions stored", f"{total:,}")
    c2.metric("Average amount", f"₹{avg_amount:,.2f}")
    c3.metric("Largest transaction", f"₹{largest:,.2f}")
    c4.metric("Data source", "DuckDB")

    st.divider()
    left, right = st.columns([1.2, 1])
    with left:
        st.markdown("### Transaction activity")
        if total and "timestamp" in df:
            activity = df.copy()
            activity["timestamp"] = pd.to_datetime(activity["timestamp"], errors="coerce")
            activity = activity.dropna(subset=["timestamp"]).set_index("timestamp").resample("D").size()
            st.line_chart(activity.rename("Transactions"))
        else:
            st.info("No transactions have been ingested yet. Use the Risk Checker or API docs to add sample transactions.")
    with right:
        st.markdown("### Transaction amounts")
        if total and "amount" in df:
            st.bar_chart(df["amount"].head(20).reset_index(drop=True))
        else:
            st.info("Amount distribution will appear after transactions are stored.")

    st.markdown("### Latest transactions")
    if total:
        st.dataframe(df.head(10), use_container_width=True, hide_index=True)
    else:
        st.info("Your transaction table is currently empty.")

elif page == "Risk Checker":
    st.subheader("Transaction Risk Checker")
    st.write("Submit a transaction to the FastAPI scoring endpoint and review its screening result.")
    with st.form("risk_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            transaction_id = st.text_input("Transaction ID", value=f"TX-{datetime.now().strftime('%H%M%S')}")
            user_id = st.text_input("User ID", value="USER-1001")
            amount = st.number_input("Amount (INR)", min_value=1.0, value=2500.0, step=100.0)
        with col2:
            currency = st.selectbox("Currency", ["INR", "USD", "EUR", "GBP"])
            mcc = st.selectbox("Merchant category code", ["5411", "5812", "5999", "5311", "4111", "7011", "UNKNOWN"])
            card_present = st.selectbox("Card present?", [False, True], format_func=lambda x: "Yes" if x else "No")
        with col3:
            country_code = st.selectbox("Transaction country", ["IN", "US", "GB", "AE", "SG", "CA"])
            device_id = st.text_input("Device ID", value="DEVICE-NEW")
            ip = st.text_input("IP address", value="192.0.2.10")
        submitted = st.form_submit_button("Analyse transaction", use_container_width=True)

    if submitted:
        payload = {"transaction": {
            "transaction_id": transaction_id,
            "user_id": user_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "amount": amount,
            "currency": currency,
            "mcc": mcc,
            "card_present": card_present,
            "ip": ip,
            "device_id": device_id,
            "country_code": country_code,
        }}
        result, error = api_post("/api/v1/risk/score", payload)
        if error:
            st.error(f"Could not score transaction: {error}")
        else:
            st.success("Transaction analysed")
            a, b, c = st.columns(3)
            a.metric("Risk score", f"{result['risk_score']}/100")
            b.metric("Risk band", f"{risk_color(result['risk_band'])} {result['risk_band'].upper()}")
            b.metric("Modified Z-score", f"{result.get('modified_z_score', 0):.2f}")
            c.metric("Anomaly score", f"{result.get('anomaly_score', 0):.4f}")
            st.markdown("### Why was this score assigned?")
            reasons = result.get("reason_codes", [])
            if reasons:
                for reason in reasons:
                    st.write(f"• {reason.replace('_', ' ').capitalize()}")
            else:
                st.info("No configured screening reason was triggered for this transaction.")
            st.markdown("### Feature snapshot")
            st.json(result.get("features", {}))
            st.caption(result.get("disclaimer", ""))

elif page == "Anomaly Monitor":
    st.subheader("Anomaly Monitor")
    st.write("Review the latest stored transactions and identify records that deserve further investigation.")
    df = read_transactions()
    if df.empty:
        st.info("No stored transactions yet. Score transactions or ingest a batch first.")
    else:
        if "amount" in df:
            q1, q3 = df["amount"].quantile([0.25, 0.75])
            spread = q3 - q1
            low, high = q1 - 1.5 * spread, q3 + 1.5 * spread
            df["IQR review flag"] = (df["amount"] < low) | (df["amount"] > high)
            st.caption("The IQR flag is a simple amount-based review aid, not a fraud verdict.")
            flagged = df[df["IQR review flag"]]
            x, y = st.columns(2)
            x.metric("Records shown", f"{len(df):,}")
            y.metric("IQR review flags", f"{len(flagged):,}")
            st.markdown("### Transactions outside the IQR range")
            st.dataframe(flagged, use_container_width=True, hide_index=True)
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)

elif page == "Drift Monitoring":
    st.subheader("Feature Drift Monitoring")
    st.write("Compare a reference sample with a current sample using the project's PSI and two-sample KS checks.")
    with st.form("drift_form"):
        feature_name = st.text_input("Feature name", value="amount")
        col1, col2 = st.columns(2)
        with col1:
            reference_text = st.text_area("Reference values (comma-separated)", "10, 11, 12, 9, 10, 13, 12, 11, 9, 10")
        with col2:
            current_text = st.text_area("Current values (comma-separated)", "10, 11, 12, 9, 10, 13, 12, 11, 9, 10")
        run_drift = st.form_submit_button("Run drift check", use_container_width=True)

    if run_drift:
        try:
            reference = [float(v.strip()) for v in reference_text.split(",") if v.strip()]
            current = [float(v.strip()) for v in current_text.split(",") if v.strip()]
            result, error = api_post("/api/v1/monitoring/drift", {
                "feature_name": feature_name, "reference": reference, "current": current
            })
            if error:
                st.error(error)
            else:
                x, y, z = st.columns(3)
                x.metric("PSI", f"{result['psi']:.4f}")
                y.metric("PSI interpretation", result["psi_interpretation"].upper())
                z.metric("KS p-value", f"{result['ks_p_value']:.4f}")
                st.write("KS statistically significant at 0.05:", result["ks_significant_at_0_05"])
                st.info(result["note"])
        except ValueError:
            st.error("Enter numeric values separated by commas. Each sample needs at least five values.")

elif page == "Transaction Explorer":
    st.subheader("Transaction Explorer")
    df = read_transactions()
    if df.empty:
        st.info("No transactions are stored yet. Use the Risk Checker or ingestion endpoint first.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            user_filter = st.text_input("Filter by user ID")
        with col2:
            country_options = ["All"] + sorted(df["country_code"].dropna().astype(str).unique().tolist()) if "country_code" in df else ["All"]
            country_filter = st.selectbox("Filter by country", country_options)
        filtered = df.copy()
        if user_filter and "user_id" in filtered:
            filtered = filtered[filtered["user_id"].astype(str).str.contains(user_filter, case=False, na=False)]
        if country_filter != "All" and "country_code" in filtered:
            filtered = filtered[filtered["country_code"].astype(str) == country_filter]
        st.caption(f"Showing {len(filtered):,} of {len(df):,} stored transactions")
        st.dataframe(filtered, use_container_width=True, hide_index=True)
        csv = filtered.to_csv(index=False).encode("utf-8")
        st.download_button("Download filtered CSV", csv, "omnirisk_transactions.csv", "text/csv")
