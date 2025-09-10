# page5_correlations.py
# Streamlit Page 5 — Correlations, Drivers & Interactive Slice-and-Dice
#
# Usage:
# from page5_correlations import render_page5
# render_page5(filtered_df)

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.figure_factory as ff

def safe_corr(series_a, series_b):
    try:
        return float(series_a.corr(series_b))
    except Exception:
        return np.nan

def top_corr_lists(corr_ser, top_n=5):
    """Return top + and - correlations as lists of (feature, value)."""
    corr_ser = corr_ser.dropna()
    pos = corr_ser.sort_values(ascending=False).head(top_n)
    neg = corr_ser.sort_values().head(top_n)
    return list(pos.items()), list(neg.items())

def render_page5(df: pd.DataFrame):
    st.title("🔍 Correlations, Drivers & Interactive Slice-and-Dice")

    st.subheader("Key Correlation KPIs")
    # Ensure numeric candidates exist
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    # Remove ID if present
    numeric_cols = [c for c in numeric_cols if c not in ("SK_ID_CURR",)]
    if "TARGET" not in df.columns or df["TARGET"].nunique() <= 1:
        st.error("TARGET column missing or constant — correlations require TARGET.")
        return

    # Compute correlation matrix (pearson) on numeric columns (pairwise)
    corr_df = df[numeric_cols].corr(method="pearson")

    # KPIs (10)
    # 1 & 2: Top 5 + / - corr with TARGET
    corr_with_target = corr_df["TARGET"].drop(labels=["TARGET"], errors="ignore")
    pos_list, neg_list = top_corr_lists(corr_with_target, top_n=5)

    # 3 & 4: Most correlated with Income, Credit
    most_corr_income = corr_df["AMT_INCOME_TOTAL"].dropna().abs().sort_values(ascending=False).index.tolist()
    most_corr_income_feat = most_corr_income[1] if len(most_corr_income) > 1 else (most_corr_income[0] if most_corr_income else None)
    most_corr_credit = corr_df["AMT_CREDIT"].dropna().abs().sort_values(ascending=False).index.tolist()
    most_corr_credit_feat = most_corr_credit[1] if len(most_corr_credit) > 1 else (most_corr_credit[0] if most_corr_credit else None)

    # individual correlations
    corr_income_credit = safe_corr(df.get("AMT_INCOME_TOTAL"), df.get("AMT_CREDIT"))
    corr_age_target = safe_corr(df.get("AGE_YEARS"), df.get("TARGET"))
    corr_emp_target = safe_corr(df.get("EMPLOYMENT_YEARS"), df.get("TARGET"))
    corr_family_target = safe_corr(df.get("CNT_FAM_MEMBERS"), df.get("TARGET"))

    # Variance explained proxy: sum of squared (|corr|) of top5 features vs TARGET
    top5_abs = corr_with_target.abs().sort_values(ascending=False).head(5)
    var_explained_proxy = (top5_abs ** 2).sum()

    n_features_high_corr = (corr_with_target.abs() > 0.5).sum()

    # Display KPIs in 2 rows of 5
    c1, c2, c3, c4, c5 = st.columns(5)
    c6, c7, c8, c9, c10 = st.columns(5)

    c1.metric("Top +Corr w/ TARGET (top 5)", ", ".join([f"{f}:{corr_with_target[f]:.2f}" for f in corr_with_target.abs().sort_values(ascending=False).head(5).index]))
    c2.metric("Top -Corr w/ TARGET (top 5)", ", ".join([f"{f}:{corr_with_target[f]:.2f}" for f in corr_with_target.sort_values().head(5).index]))
    c3.metric("Most correlated w/ Income", str(most_corr_income_feat))
    c4.metric("Most correlated w/ Credit", str(most_corr_credit_feat))
    c5.metric("Corr(Income, Credit)", f"{corr_income_credit:.2f}" if not np.isnan(corr_income_credit) else "NA")

    c6.metric("Corr(Age, TARGET)", f"{corr_age_target:.2f}" if not np.isnan(corr_age_target) else "NA")
    c7.metric("Corr(EmpYears, TARGET)", f"{corr_emp_target:.2f}" if not np.isnan(corr_emp_target) else "NA")
    c8.metric("Corr(FamSize, TARGET)", f"{corr_family_target:.2f}" if not np.isnan(corr_family_target) else "NA")
    c9.metric("Variance proxy (top5)", f"{var_explained_proxy:.3f}")
    c10.metric("# Features |corr|>0.5", f"{int(n_features_high_corr)}")

    st.markdown("---")
    st.subheader("Interactive correlation exploration")

    # Controls for heatmap and bar chart
    st.sidebar.markdown("### Page 5 controls")
    num_select = st.sidebar.multiselect("Numeric columns (heatmap & pairplot)", options=numeric_cols,
                                        default=["AMT_INCOME_TOTAL","AMT_CREDIT","AMT_ANNUITY","DTI","LTI","AGE_YEARS","EMPLOYMENT_YEARS"] if set(["AMT_INCOME_TOTAL","AMT_CREDIT","AMT_ANNUITY"]).issubset(set(numeric_cols)) else numeric_cols[:6])
    top_n = st.sidebar.slider("Top N features by |corr| vs TARGET (bar chart)", min_value=5, max_value=min(30, len(corr_with_target)), value=10)

    # Row 1: Heatmap (selected numerics) and absolute corr bar
    r1c1, r1c2 = st.columns([1.2, 1])
    with r1c1:
        if len(num_select) >= 2:
            subcorr = df[num_select].corr()
            z = subcorr.values
            x = subcorr.columns.tolist()
            y = subcorr.index.tolist()
            fig = ff.create_annotated_heatmap(z, x=x, y=y, colorscale="RdBu", showscale=True, zmin=-1, zmax=1)
            fig.update_layout(title="Correlation Heatmap (selected numerics)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Select at least 2 numeric columns for the heatmap.")

    with r1c2:
        # Bar: |Correlation| of features vs TARGET (top N)
        abs_corr = corr_with_target.abs().sort_values(ascending=False)
        top_feats = abs_corr.head(top_n).reset_index()
        top_feats.columns = ["feature", "abs_corr"]
        fig = px.bar(top_feats, x="feature", y="abs_corr", title=f"Top {top_n} features by |corr| vs TARGET",
                     labels={"abs_corr":"|corr|"})
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Row 2: Scatter plots (Age vs Credit, Age vs Income)
    r2c1, r2c2, r2c3 = st.columns(3)
    with r2c1:
        if "AGE_YEARS" in df.columns and "AMT_CREDIT" in df.columns:
            fig = px.scatter(df.sample(min(5000, len(df))), x="AGE_YEARS", y="AMT_CREDIT",
                             color="TARGET", title="Age vs Credit (sampled)",
                             labels={"AGE_YEARS":"Age (yrs)", "AMT_CREDIT":"Credit Amt"},
                             opacity=0.4)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("AGE_YEARS or AMT_CREDIT missing.")
    with r2c2:
        if "AGE_YEARS" in df.columns and "AMT_INCOME_TOTAL" in df.columns:
            fig = px.scatter(df.sample(min(5000, len(df))), x="AGE_YEARS", y="AMT_INCOME_TOTAL",
                             color="TARGET", title="Age vs Income (sampled)",
                             labels={"AGE_YEARS":"Age (yrs)", "AMT_INCOME_TOTAL":"Income"},
                             opacity=0.4)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("AGE_YEARS or AMT_INCOME_TOTAL missing.")
    with r2c3:
        # Employment years vs TARGET (jittered)
        if "EMPLOYMENT_YEARS" in df.columns:
            sample = df.sample(min(5000, len(df)))
            fig = px.strip(sample, x="TARGET", y="EMPLOYMENT_YEARS", title="Employment Years vs TARGET (jittered)",
                           labels={"TARGET":"Default", "EMPLOYMENT_YEARS":"Employment Years"}, hover_data=["SK_ID_CURR"])
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("EMPLOYMENT_YEARS missing.")

    st.markdown("---")

    # Row 3: Boxplots and pairplot
    r3c1, r3c2 = st.columns(2)
    with r3c1:
        if "AMT_CREDIT" in df.columns and "NAME_EDUCATION_TYPE" in df.columns:
            top_edu = df.groupby("NAME_EDUCATION_TYPE")["AMT_CREDIT"].count().sort_values(ascending=False).head(10).index.tolist()
            plot_df = df[df["NAME_EDUCATION_TYPE"].isin(top_edu)]
            fig = px.box(plot_df, x="NAME_EDUCATION_TYPE", y="AMT_CREDIT", title="Credit by Education (top education groups)")
            fig.update_layout(xaxis_tickangle=-30)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("AMT_CREDIT or NAME_EDUCATION_TYPE missing.")
    with r3c2:
        if "AMT_INCOME_TOTAL" in df.columns and "NAME_FAMILY_STATUS" in df.columns:
            top_fam = df.groupby("NAME_FAMILY_STATUS")["AMT_INCOME_TOTAL"].count().sort_values(ascending=False).head(10).index.tolist()
            plot_df = df[df["NAME_FAMILY_STATUS"].isin(top_fam)]
            fig = px.box(plot_df, x="NAME_FAMILY_STATUS", y="AMT_INCOME_TOTAL", title="Income by Family Status (top groups)")
            fig.update_layout(xaxis_tickangle=-30)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("AMT_INCOME_TOTAL or NAME_FAMILY_STATUS missing.")

    st.markdown("---")

    # Row 4: Pair plot and filtered responsive bars
    r4c1, r4c2 = st.columns(2)
    with r4c1:
        # Pair plot (scatter_matrix) for a small set
        pair_fields = [f for f in ["AMT_INCOME_TOTAL","AMT_CREDIT","AMT_ANNUITY","DTI","LTI","AGE_YEARS","TARGET"] if f in df.columns]
        if len(pair_fields) >= 3:
            sample = df[pair_fields].sample(min(2000, len(df)))
            fig = px.scatter_matrix(sample, dimensions=[c for c in pair_fields if c != "TARGET"], color="TARGET" if "TARGET" in sample.columns else None,
                                    title="Pair Plot: Income, Credit, Annuity, DTI, LTI (sample)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Not enough numeric columns for pair plot.")
    with r4c2:
        # Filtered bars: responsive to sidebar (since page receives filtered df already)
        if "CODE_GENDER" in df.columns:
            gr = df.groupby("CODE_GENDER")["TARGET"].mean().reset_index()
            gr["DefaultRate"] = gr["TARGET"] * 100
            fig = px.bar(gr, x="CODE_GENDER", y="DefaultRate", title="Default Rate by Gender (filtered)",
                         labels={"DefaultRate":"Default Rate (%)"})
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("CODE_GENDER missing.")

        if "NAME_EDUCATION_TYPE" in df.columns:
            ed = df.groupby("NAME_EDUCATION_TYPE")["TARGET"].mean().reset_index()
            ed["DefaultRate"] = ed["TARGET"] * 100
            fig2 = px.bar(ed.sort_values("DefaultRate", ascending=False).head(20), x="NAME_EDUCATION_TYPE", y="DefaultRate",
                          title="Default Rate by Education (filtered, top 20)", labels={"DefaultRate":"Default Rate (%)"})
            fig2.update_layout(xaxis_tickangle=-30)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("NAME_EDUCATION_TYPE missing.")

    st.markdown("---")
    st.subheader("📝 Narrative & Policy Suggestions")
    st.write("""
    - 🔎 Use top correlated features (shown above) as candidate inputs for scorecards or rule-based screens.  
    - ⚠️ If LTI or DTI shows strong positive correlation with TARGET, consider caps by income band (e.g., LTI cap for Q1 applicants).  
    - ✅ Translate high-correlation buckets into A/B policy tests (e.g., minimum income floor, higher manual review for occupation X).  
    """)

    # Small export: top correlated features table
    if st.button("Show correlation table (TARGET)"):
        st.dataframe(corr_with_target.sort_values(ascending=False).to_frame(name="corr_with_target"))

