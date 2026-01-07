import streamlit as st
import pandas as pd
import plotly.express as px
from src.data_processor import process_billing_data, get_summary_metrics, predict_denial_risk

# --- PAGE CONFIG ---
st.set_page_config(page_title="HealthBill AI Auditor", layout="wide", page_icon="🏥")

# --- IMPROVED CSS ---
st.markdown("""
    <style>
    .stMetric {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.1);
        border-left: 5px solid #007bff;
    }
    [data-testid="stMetricValue"] { color: #1f2d3d !important; font-size: 28px; }
    [data-testid="stMetricLabel"] { color: #5f6c7b !important; font-size: 16px; }
    .main-header { font-size: 32px; font-weight: bold; color: #007bff; margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<div class="main-header">🏥 Hospital Billing AI Auditor</div>', unsafe_allow_html=True)

# --- SAMPLE DATA GENERATOR ---
@st.cache_data
def load_data():
    data = {
        'Patient_ID': ['P101', 'P102', 'P103', 'P104', 'P101', 'P105', 'P106', 'P107', 'P108', 'P109'],
        'Patient_Name': ['Arun', 'Bala', 'Chitra', 'Deepak', 'Arun', 'Fahad', 'Gita', 'Hari', 'Isha', 'Jaya'],
        'Service_Date': ['2023-10-01', '2023-10-01', '2023-10-02', '2023-10-03', '2023-10-01', '2023-10-04', '2023-10-05', '2023-10-06', '2023-10-07', '2023-10-08'],
        'Billing_Code': ['99213', '99214', '11042', '99213', '99213', '11042', '99214', '99213', '45378', '99213'],
        'Insurance_Provider': ['Cigna', 'BlueCross', 'None', 'Aetna', 'Cigna', 'BlueCross', 'None', 'Aetna', 'Cigna', 'Aetna'],
        'Amount': [150, 200, 350, 150, 150, 350, 200, 150, 1200, 150],
        'Status': ['Paid', 'Pending', 'Denied', 'Paid', 'Paid', 'Paid', 'Denied', 'Pending', 'Paid', 'Paid'],
        'Department': ['OPD', 'ER', 'Surgery', 'OPD', 'OPD', 'Surgery', 'ER', 'OPD', 'Diagnostics', 'OPD']
    }
    return pd.DataFrame(data)

# Sidebar Logic
st.sidebar.title("🛠️ Audit Controls")
uploaded_file = st.sidebar.file_uploader("Upload Hospital CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
else:
    df = load_data()

# --- RUN ANALYSIS ---
duplicates, leakage_df, total_leakage, mismatches = process_billing_data(df)
metrics = get_summary_metrics(df)
df_with_risk = predict_denial_risk(df)

# --- METRIC CARDS ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"${metrics['total_billed']:,}")
c2.metric("Billing Errors", metrics['error_count'])
c3.metric("Revenue Leakage", f"${total_leakage}")
c4.metric("Denial Rate", f"{metrics['denial_rate']:.1f}%")

st.divider()

# --- VISUALS ---
col_left, col_right = st.columns([6, 4])

with col_left:
    st.subheader("📋 Audit Investigation Table")
    tab1, tab2, tab3 = st.tabs(["Duplicate Check", "Insurance Audit", "Denial Risk Prediction"])
    
    with tab1:
        st.dataframe(duplicates, use_container_width=True)
    with tab2:
        st.dataframe(mismatches, use_container_width=True)
    with tab3:
        st.dataframe(df_with_risk[['Patient_Name', 'Department', 'Amount', 'Risk_Score']], use_container_width=True)

with col_right:
    st.subheader("📊 Analytics")
    fig = px.bar(df, x='Department', y='Amount', color='Status', barmode='group')
    st.plotly_chart(fig, use_container_width=True)

# --- AI INSIGHTS ---
st.sidebar.success("✅ AI Analysis Complete")
st.sidebar.info(f"**Insight:** Most denials are from the {df['Department'].value_counts().idxmax()} department. Focus training there.")

# Download Button
csv = df.to_csv(index=False).encode('utf-8')
st.download_button("📥 Download Audit Report", data=csv, file_name="audit_report.csv", mime="text/csv")