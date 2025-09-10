# page2_risk_segmentation.py
# Streamlit Page 2 — Target & Risk Segmentation

import streamlit as st
import pandas as pd
import plotly.express as px


def render_page2(df: pd.DataFrame):
    st.title("🎯 Target & Risk Segmentation")

    # --- KPIs ---
    st.subheader("Key Risk Metrics")
    col1, col2, col3, col4, col5 = st.columns(5)
    col6, col7, col8, col9, col10 = st.columns(5)

    total_defaults = df["TARGET"].sum()
    default_rate = df["TARGET"].mean() * 100

    def_rate_gender = df.groupby("CODE_GENDER")["TARGET"].mean().mean() * 100
    def_rate_edu = df.groupby("NAME_EDUCATION_TYPE")["TARGET"].mean().mean() * 100
    def_rate_family = df.groupby("NAME_FAMILY_STATUS")["TARGET"].mean().mean() * 100
    def_rate_housing = df.groupby("NAME_HOUSING_TYPE")["TARGET"].mean().mean() * 100

    avg_income_def = df.loc[df["TARGET"] == 1, "AMT_INCOME_TOTAL"].mean()
    avg_credit_def = df.loc[df["TARGET"] == 1, "AMT_CREDIT"].mean()
    avg_annuity_def = df.loc[df["TARGET"] == 1, "AMT_ANNUITY"].mean()
    avg_emp_def = df.loc[df["TARGET"] == 1, "EMPLOYMENT_YEARS"].mean()

    col1.metric("Total Defaults", f"{total_defaults:,}")
    col2.metric("Default Rate (%)", f"{default_rate:.2f}")
    col3.metric("Default Rate by Gender", f"{def_rate_gender:.2f}")
    col4.metric("Default Rate by Education", f"{def_rate_edu:.2f}")
    col5.metric("Default Rate by Family", f"{def_rate_family:.2f}")

    col6.metric("Avg Income (Defaulters)", f"${avg_income_def:,.0f}")
    col7.metric("Avg Credit (Defaulters)", f"${avg_credit_def:,.0f}")
    col8.metric("Avg Annuity (Defaulters)", f"${avg_annuity_def:,.0f}")
    col9.metric("Avg Employment (yrs)", f"{avg_emp_def:.1f}")
    col10.metric("Default Rate by Housing", f"{def_rate_housing:.2f}")

    st.markdown("---")

    # --- Charts ---
    st.subheader("Default Patterns by Segment")

    # Row 1
    c1, c2 = st.columns(2)
    with c1:
        df_counts = df["TARGET"].value_counts().reset_index()
        df_counts.columns = ["TARGET", "Count"]  # rename index + count columns

        fig = px.bar(
             df_counts,
             x="TARGET",  # now this exists
             y="Count",   # now this exists
             title="Counts: Default vs Repaid",
             labels={"TARGET": "Target", "Count": "Count"},
             color="TARGET"
)

        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.bar(df.groupby("CODE_GENDER")["TARGET"].mean().reset_index(),
                     x="CODE_GENDER", y="TARGET",
                     title="Default % by Gender",
                     labels={"TARGET":"Default Rate"},
                     color="TARGET", color_continuous_scale="Reds")
        st.plotly_chart(fig, use_container_width=True)

    # Row 2
    c3, c4, c5 = st.columns(3)
    with c3:
        fig = px.bar(df.groupby("NAME_EDUCATION_TYPE")["TARGET"].mean().reset_index(),
                     x="NAME_EDUCATION_TYPE", y="TARGET",
                     title="Default % by Education", labels={"TARGET":"Default Rate"},
                     color="TARGET", color_continuous_scale="Reds")
        fig.update_layout(xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)
    with c4:
        fig = px.bar(df.groupby("NAME_FAMILY_STATUS")["TARGET"].mean().reset_index(),
                     x="NAME_FAMILY_STATUS", y="TARGET",
                     title="Default % by Family Status", labels={"TARGET":"Default Rate"},
                     color="TARGET", color_continuous_scale="Reds")
        fig.update_layout(xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)
    with c5:
        fig = px.bar(df.groupby("NAME_HOUSING_TYPE")["TARGET"].mean().reset_index(),
                     x="NAME_HOUSING_TYPE", y="TARGET",
                     title="Default % by Housing Type", labels={"TARGET":"Default Rate"},
                     color="TARGET", color_continuous_scale="Reds")
        fig.update_layout(xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)

    # Row 3
    c6, c7 = st.columns(2)
    with c6:
        fig = px.box(df, x="TARGET", y="AMT_INCOME_TOTAL",
                     title="Income by Target",
                     labels={"TARGET":"Default", "AMT_INCOME_TOTAL":"Income"})
        st.plotly_chart(fig, use_container_width=True)
    with c7:
        fig = px.box(df, x="TARGET", y="AMT_CREDIT",
                     title="Credit by Target",
                     labels={"TARGET":"Default", "AMT_CREDIT":"Credit"})
        st.plotly_chart(fig, use_container_width=True)

    # Row 4
    c8, c9, c10 = st.columns(3)
    with c8:
        fig = px.violin(df, x="TARGET", y="AGE_YEARS",
                        box=True, points="all",
                        title="Age vs Target")
        st.plotly_chart(fig, use_container_width=True)
    with c9:
        fig = px.histogram(df, x="EMPLOYMENT_YEARS", color="TARGET", barmode="overlay",
                           nbins=40, title="Employment Years by Target",
                           labels={"EMPLOYMENT_YEARS":"Employment Years"})
        st.plotly_chart(fig, use_container_width=True)
    with c10:
        fig = px.histogram(df, x="NAME_CONTRACT_TYPE", color="TARGET", barmode="stack",
                           title="Contract Type vs Target",
                           labels={"TARGET":"Default"})
        st.plotly_chart(fig, use_container_width=True)

    # --- Insights ---
    st.markdown("### 📝 Narrative Insights")
    st.write(""") 
    - 🔴 **High risk segments:** Younger applicants, lower education, and some housing categories show materially higher default rates.  
    - 🟢 **Safer profiles:** Married applicants and those with academic degrees have significantly lower default risk.  
    - ⚡ **Hypothesis:** Low income combined with high loan-to-income (LTI) appears as a potential driver — to be validated in Page 3 (Financial Health).  
    """)

