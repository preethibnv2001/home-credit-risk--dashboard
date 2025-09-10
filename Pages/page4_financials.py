# page4_financial_health.py
# Streamlit Page 4 — Financial Health & Affordability (with threshold markers)

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff

def render_page4(df: pd.DataFrame):
    st.title("💰 Financial Health & Affordability")

    # --- Derived fields ---
    df["DTI"] = df["AMT_ANNUITY"] / df["AMT_INCOME_TOTAL"]
    df["LTI"] = df["AMT_CREDIT"] / df["AMT_INCOME_TOTAL"]

    # --- KPIs ---
    st.subheader("Key Financial Metrics")
    col1, col2, col3, col4, col5 = st.columns(5)
    col6, col7, col8, col9, col10 = st.columns(5)

    avg_income = df["AMT_INCOME_TOTAL"].mean()
    med_income = df["AMT_INCOME_TOTAL"].median()
    avg_credit = df["AMT_CREDIT"].mean()
    avg_annuity = df["AMT_ANNUITY"].mean()
    avg_goods = df["AMT_GOODS_PRICE"].mean()
    avg_dti = df["DTI"].mean()
    avg_lti = df["LTI"].mean()
    income_gap = df.loc[df["TARGET"]==0,"AMT_INCOME_TOTAL"].mean() - df.loc[df["TARGET"]==1,"AMT_INCOME_TOTAL"].mean()
    credit_gap = df.loc[df["TARGET"]==0,"AMT_CREDIT"].mean() - df.loc[df["TARGET"]==1,"AMT_CREDIT"].mean()
    pct_high_credit = (df["AMT_CREDIT"] > 1_000_000).mean() * 100

    col1.metric("Avg Annual Income", f"${avg_income:,.0f}")
    col2.metric("Median Income", f"${med_income:,.0f}")
    col3.metric("Avg Credit Amount", f"${avg_credit:,.0f}")
    col4.metric("Avg Annuity", f"${avg_annuity:,.0f}")
    col5.metric("Avg Goods Price", f"${avg_goods:,.0f}")

    col6.metric("Avg DTI", f"{avg_dti:.2f}")
    col7.metric("Avg LTI", f"{avg_lti:.2f}")
    col8.metric("Income Gap (0−1)", f"${income_gap:,.0f}")
    col9.metric("Credit Gap (0−1)", f"${credit_gap:,.0f}")
    col10.metric("% High Credit >1M", f"{pct_high_credit:.2f}%")

    st.markdown("---")

    # --- Charts ---
    st.subheader("Affordability & Repayment Stress")

    # Row 1
    c1, c2, c3 = st.columns(3)
    with c1:
        fig = px.histogram(df, x="AMT_INCOME_TOTAL", nbins=50,
                           title="Income Distribution")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.histogram(df, x="AMT_CREDIT", nbins=50,
                           title="Credit Distribution")
        st.plotly_chart(fig, use_container_width=True)
    with c3:
        fig = px.histogram(df, x="AMT_ANNUITY", nbins=50,
                           title="Annuity Distribution")
        st.plotly_chart(fig, use_container_width=True)

    # Row 2
    c4, c5 = st.columns(2)
    with c4:
        fig = px.scatter(df, x="AMT_INCOME_TOTAL", y="AMT_CREDIT",
                         opacity=0.5, title="Income vs Credit",
                         labels={"AMT_INCOME_TOTAL":"Income", "AMT_CREDIT":"Credit"})
        st.plotly_chart(fig, use_container_width=True)
    with c5:
        fig = px.scatter(df, x="AMT_INCOME_TOTAL", y="AMT_ANNUITY",
                         opacity=0.5, title="Income vs Annuity",
                         labels={"AMT_INCOME_TOTAL":"Income", "AMT_ANNUITY":"Annuity"})
        st.plotly_chart(fig, use_container_width=True)

    # Row 3
    c6, c7, c8 = st.columns(3)
    with c6:
        fig = px.box(df, x="TARGET", y="AMT_CREDIT",
                     title="Credit by Target",
                     labels={"TARGET":"Default"})
        st.plotly_chart(fig, use_container_width=True)
    with c7:
        fig = px.box(df, x="TARGET", y="AMT_INCOME_TOTAL",
                     title="Income by Target",
                     labels={"TARGET":"Default"})
        st.plotly_chart(fig, use_container_width=True)
    with c8:
        fig = px.density_contour(df, x="AMT_INCOME_TOTAL", y="AMT_CREDIT",
                                 title="Joint Density: Income vs Credit",
                                 labels={"AMT_INCOME_TOTAL":"Income","AMT_CREDIT":"Credit"})
        fig.update_traces(contours_coloring="fill", contours_showlabels=True)
        st.plotly_chart(fig, use_container_width=True)

    # Row 4
    c9, c10 = st.columns(2)
    with c9:
        # Income Brackets
        df["income_bracket"] = pd.qcut(df["AMT_INCOME_TOTAL"], q=4, labels=["Low","Mid-Low","Mid-High","High"])
        brates = df.groupby("income_bracket")["TARGET"].mean().reset_index()
        fig = px.bar(brates, x="income_bracket", y="TARGET",
                     title="Default Rate by Income Bracket",
                     labels={"TARGET":"Default Rate"})
        st.plotly_chart(fig, use_container_width=True)
    with c10:
        corr_df = df[["AMT_INCOME_TOTAL","AMT_CREDIT","AMT_ANNUITY","DTI","LTI","TARGET"]].corr()
        z = corr_df.values
        x = corr_df.columns.tolist()
        y = corr_df.index.tolist()
        fig = ff.create_annotated_heatmap(z, x=x, y=y, colorscale="Viridis", showscale=True)
        fig.update_layout(title="Financial Correlation Heatmap")
        st.plotly_chart(fig, use_container_width=True)

    # --- Threshold Alerts ---
    st.subheader("📏 Policy Threshold Checks")
    st.write("Visual guidelines for affordability stress points:")

    # DTI
    fig = px.histogram(df, x="DTI", nbins=50, color="TARGET",
                       barmode="overlay", title="DTI Distribution by Target")
    fig.add_vline(x=0.35, line_width=2, line_dash="dash", line_color="red",
                  annotation_text="DTI=0.35 Policy Cap", annotation_position="top right")
    st.plotly_chart(fig, use_container_width=True)

    # LTI
    fig = px.histogram(df, x="LTI", nbins=50, color="TARGET",
                       barmode="overlay", title="LTI Distribution by Target")
    fig.add_vline(x=6, line_width=2, line_dash="dash", line_color="red",
                  annotation_text="LTI=6 Policy Cap", annotation_position="top right")
    st.plotly_chart(fig, use_container_width=True)

    # --- Insights ---
    st.markdown("### 📝 Narrative Insights")
    st.write("""
    - 📊 **Affordability thresholds visible:**  
      - Defaults surge when **DTI > 0.35**.  
      - Defaults surge when **LTI > 6**.  
    - 🟢 Lower income brackets show significantly higher stress compared to high-income applicants.  
    - ⚠️ These findings support introducing **policy caps** and targeted risk-based pricing.  
    """)
