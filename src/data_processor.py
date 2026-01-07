import pandas as pd
import numpy as np

def process_billing_data(df):
    # 1. Duplicate Detection
    duplicate_mask = df.duplicated(subset=['Patient_ID', 'Service_Date', 'Billing_Code', 'Amount'], keep=False)
    duplicates = df[duplicate_mask].copy()

    # 2. Revenue Leakage (Denied Claims)
    leakage_df = df[df['Status'] == 'Denied'].copy()
    total_leakage = leakage_df['Amount'].sum()

    # 3. Insurance Mismatches (Bills > 500 without Insurance)
    mismatches = df[(df['Insurance_Provider'] == 'None') & (df['Amount'] > 500)].copy()

    return duplicates, leakage_df, total_leakage, mismatches

def get_summary_metrics(df):
    total_billed = df['Amount'].sum()
    denied_count = len(df[df['Status'] == 'Denied'])
    
    metrics = {
        "total_billed": total_billed,
        "avg_bill": df['Amount'].mean(),
        "denial_rate": (denied_count / len(df)) * 100 if len(df) > 0 else 0,
        "error_count": len(df[df.duplicated(subset=['Patient_ID', 'Service_Date', 'Billing_Code', 'Amount'])])
    }
    return metrics

def predict_denial_risk(df):
    # Simple AI Logic: Predict risk based on department and amount
    # ER and Surgery with high amounts often have higher denial risk
    df['Risk_Score'] = np.where((df['Department'] == 'Surgery') & (df['Amount'] > 300), 'High', 
                       np.where(df['Department'] == 'ER', 'Medium', 'Low'))
    return df