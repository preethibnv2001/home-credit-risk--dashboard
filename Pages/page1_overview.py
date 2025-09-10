# page1_overview.py
# Streamlit Page 1 — Overview & Data Quality

import streamlit as st
import pandas as pd
import plotly.express as px


def render_page1(df: pd.DataFrame):
    st.title("📊 Overview & Data Quality")

    # --- KPIs ---
    st.subheader("Key Portfolio Metrics")
    col1, col2, col3, col4, col5 = st.columns(5)
    col6, col7, col8, col9, col10 = st.columns(5)

    total_applicants = df["SK_ID_CURR"].nunique()
    default_rate = df["TARGET"].mean() * 100
    repaid_rate = (1 - df["TARGET"].mean()) * 100
    total_features = df.shape[1]
    avg_missing = df.isnull().mean().mean() * 100
    n_num = df.select_dtypes(include=["int64","float64"]).shape[1]
    n_cat = df.select_dtypes(exclude=["int64","float64"]).shape[1]
    median_age = df["AGE_YEARS"].median()
    median_income = df["AMT_INCOME_TOTAL"].median()
    avg_credit = df["AMT_CREDIT"].mean()

    col1.metric("Total Applicants", f"{total_applicants:,}")
    col2.metric("Default Rate (%)", f"{default_rate:.2f}")
    col3.metric("Repaid Rate (%)", f"{repaid_rate:.2f}")
    col4.metric("Total Features", total_features)
    col5.metric("Avg Missing (%)", f"{avg_missing:.1f}")

    col6.metric("# Numerical Features", n_num)
    col7.metric("# Categorical Features", n_cat)
    col8.metric("Median Age", f"{median_age:.1f} yrs")
    col9.metric("Median Income", f"${median_income:,.0f}")
    col10.metric("Avg Credit Amt", f"${avg_credit:,.0f}")

    st.markdown("---")

    # --- Charts ---
    st.subheader("Distributions & Data Quality")

    # Row 1
    c1, c2 = st.columns(2)
    with c1:
        fig = px.pie(df, names="TARGET", title="Target Distribution (0=Repaid, 1=Default)",
                     color="TARGET", color_discrete_map={0:"green", 1:"red"})
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        miss = df.isnull().mean().sort_values(ascending=False).head(20) * 100
        miss_df = miss.reset_index().rename(columns={"index":"Feature",0:"Missing%"})
        fig = px.bar(miss_df, x="Feature", y="Missing%", title="Top 20 Features by Missing %",
                     color="Missing%", color_continuous_scale="Reds")
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    # Row 2
    c3, c4, c5 = st.columns(3)
    with c3:
        fig = px.histogram(df, x="AGE_YEARS", nbins=40, title="Age Distribution (Years)")
        st.plotly_chart(fig, use_container_width=True)
    with c4:
        fig = px.histogram(df, x="AMT_INCOME_TOTAL", nbins=50, title="Annual Income Distribution")
        st.plotly_chart(fig, use_container_width=True)
    with c5:
        fig = px.histogram(df, x="AMT_CREDIT", nbins=50, title="Credit Amount Distribution")
        st.plotly_chart(fig, use_container_width=True)

    # Row 3
    c6, c7 = st.columns(2)
    with c6:
        fig = px.box(df, y="AMT_INCOME_TOTAL", title="Income Boxplot (Outliers Highlighted)")
        st.plotly_chart(fig, use_container_width=True)
    with c7:
        fig = px.box(df, y="AMT_CREDIT", title="Credit Amount Boxplot")
        st.plotly_chart(fig, use_container_width=True)

    # Row 4
    c8, c9, c10 = st.columns(3)
    with c8:
        fig = px.histogram(df, x="CODE_GENDER", title="Applicants by Gender")
        st.plotly_chart(fig, use_container_width=True)
    with c9:
        fig = px.histogram(df, x="NAME_FAMILY_STATUS", title="Applicants by Family Status")
        st.plotly_chart(fig, use_container_width=True)
    with c10:
        fig = px.histogram(df, x="NAME_EDUCATION_TYPE", title="Applicants by Education")
        st.plotly_chart(fig, use_container_width=True)

    # --- Insights ---
    st.markdown("### 📝 Narrative Insights")
    st.write("""
    - 🔴 **Imbalance:** Only a small fraction of applicants default, which indicates strong class imbalance.  
    - 🟢 **Demographics:** Median applicant age ~40s, normal spread; however, income and credit distributions are highly skewed.  
    - 🔴 **Data quality:** Several features have >50% missing values; categorical levels like 'XNA' need cleaning.  
    """)

