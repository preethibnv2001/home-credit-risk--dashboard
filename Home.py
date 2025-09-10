import streamlit as st
import pandas as pd

# Import pages
from Pages.page1_overview import render_page1
from Pages.page2_segmentation import render_page2
from Pages.page3_demographics import render_page3
from Pages.page4_financials import render_page4
from Pages.page5_correlations import render_page5

# Import loader
from utils.load_data import load_application_data

# -------------------------
# Sidebar Filters
# -------------------------
def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    # -------------------------
    # 1️⃣ Page Navigation — Top of Sidebar
    # -------------------------
    st.sidebar.title("📊 Home Credit Dashboard")
    st.sidebar.markdown("### 🧭 Select Page")
    page = st.sidebar.radio(
        "Navigate to:",
        (
            "Home",
            "Overview & Data Quality",
            "Target & Risk Segmentation",
            "Demographics & Household",
            "Financial Health & Affordability",
            "Correlations & Drivers"
        )
    )

    # -------------------------
    # 2️⃣ Global Filters — Below Navigation
    # -------------------------
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🌍 Global Filters")

    # Gender
    genders = df["CODE_GENDER"].dropna().unique().tolist()
    gender_sel = st.sidebar.multiselect("Gender", options=genders, default=genders)
    df = df[df["CODE_GENDER"].isin(gender_sel)]

    # Education
    edu_opts = df["NAME_EDUCATION_TYPE"].dropna().unique().tolist()
    edu_sel = st.sidebar.multiselect("Education", options=edu_opts, default=edu_opts)
    df = df[df["NAME_EDUCATION_TYPE"].isin(edu_sel)]

    # Family Status
    fam_opts = df["NAME_FAMILY_STATUS"].dropna().unique().tolist()
    fam_sel = st.sidebar.multiselect("Family Status", options=fam_opts, default=fam_opts)
    df = df[df["NAME_FAMILY_STATUS"].isin(fam_sel)]

    # Housing
    house_opts = df["NAME_HOUSING_TYPE"].dropna().unique().tolist()
    house_sel = st.sidebar.multiselect("Housing Type", options=house_opts, default=house_opts)
    df = df[df["NAME_HOUSING_TYPE"].isin(house_sel)]

    # Age Range
    if "AGE_YEARS" in df.columns:
        min_age, max_age = int(df["AGE_YEARS"].min()), int(df["AGE_YEARS"].max())
        age_range = st.sidebar.slider("Age Range", min_value=min_age, max_value=max_age,
                                      value=(min_age, max_age))
        df = df[(df["AGE_YEARS"] >= age_range[0]) & (df["AGE_YEARS"] <= age_range[1])]

    # Income Bracket
    if "INCOME_BRACKET" in df.columns:
        brackets = df["INCOME_BRACKET"].dropna().unique().tolist()
        bracket_sel = st.sidebar.multiselect("Income Bracket", options=brackets, default=brackets)
        df = df[df["INCOME_BRACKET"].isin(bracket_sel)]

    # Employment Years
    if "EMPLOYMENT_YEARS" in df.columns:
        min_emp, max_emp = int(df["EMPLOYMENT_YEARS"].min()), int(df["EMPLOYMENT_YEARS"].max())
        emp_range = st.sidebar.slider("Employment Years", min_value=min_emp, max_value=max_emp,
                                      value=(min_emp, max_emp))
        df = df[(df["EMPLOYMENT_YEARS"] >= emp_range[0]) & (df["EMPLOYMENT_YEARS"] <= emp_range[1])]

    return df, page

# -------------------------
# Creative Home Page
# -------------------------

def render_home_page(df: pd.DataFrame):
    st.title("🏠 Welcome to Home Credit Risk Dashboard")
    st.markdown("""
    Welcome! Explore Home Credit loan applications, understand risk patterns, 
    and discover insights to improve credit policy and risk management.
    """)

    # -------------------------
    # Portfolio Overview KPIs
    # -------------------------
    st.markdown("### 🚀 Portfolio Overview")
    total_applicants = df["SK_ID_CURR"].nunique()
    default_rate = df["TARGET"].mean() * 100
    repaid_rate = (1 - df["TARGET"].mean()) * 100
    avg_income = df["AMT_INCOME_TOTAL"].mean()
    avg_credit = df["AMT_CREDIT"].mean()

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Applicants", f"{total_applicants:,}")
    col2.metric("Default Rate", f"{default_rate:.2f}%")
    col3.metric("Repaid Rate", f"{repaid_rate:.2f}%")
    col4.metric("Avg Income", f"${avg_income:,.0f}")
    col5.metric("Avg Credit", f"${avg_credit:,.0f}")

    # -------------------------
    # Donut Chart: Portfolio Repaid vs Default
    # -------------------------
    import plotly.express as px
    df_summary = df["TARGET"].value_counts().reset_index()
    df_summary.columns = ["TARGET","count"]
    df_summary["TARGET"] = df_summary["TARGET"].map({0:"Repaid",1:"Default"})
    fig = px.pie(df_summary, names="TARGET", values="count", hole=0.5,
                 title="Portfolio: Repaid vs Default", color="TARGET",
                 color_discrete_map={"Repaid":"green","Default":"red"})
    st.plotly_chart(fig, use_container_width=True)

    # -------------------------
    # Mini Risk Hotspot Charts
    # -------------------------
    st.markdown("### 📊 Risk Hotspots")
    r1, r2 = st.columns(2)

    # Default Rate by Income Bracket
    if "INCOME_BRACKET" in df.columns:
        income_df = df.groupby("INCOME_BRACKET")["TARGET"].mean().reset_index()
        income_df["DefaultRate"] = income_df["TARGET"] * 100
        fig1 = px.bar(income_df, x="INCOME_BRACKET", y="DefaultRate", 
                      title="Default Rate by Income Bracket",
                      labels={"DefaultRate":"Default Rate (%)","INCOME_BRACKET":"Income Bracket"},
                      color="DefaultRate", color_continuous_scale="reds")
        r1.plotly_chart(fig1, use_container_width=True)
    else:
        r1.info("Income Bracket not available.")

    # Default Rate by Age Group
    if "AGE_YEARS" in df.columns:
        df["AGE_GROUP"] = pd.cut(df["AGE_YEARS"], bins=[18,30,40,50,60,70,100],
                                 labels=["18-29","30-39","40-49","50-59","60-69","70+"] )
        age_df = df.groupby("AGE_GROUP")["TARGET"].mean().reset_index()
        age_df["DefaultRate"] = age_df["TARGET"] * 100
        fig2 = px.bar(age_df, x="AGE_GROUP", y="DefaultRate", 
                      title="Default Rate by Age Group",
                      labels={"DefaultRate":"Default Rate (%)","AGE_GROUP":"Age Group"},
                      color="DefaultRate", color_continuous_scale="reds")
        r2.plotly_chart(fig2, use_container_width=True)
    else:
        r2.info("Age data not available.")

    # -----------------------------
    # Top 3 Risk Segments KPIs (Color-Coded)
    # -----------------------------
    st.markdown("### ⚠️ Top 3 High-Risk Segments")
    top1, top2, top3 = st.columns(3)

    def color_metric(rate):
        return "inverse" if rate < 15 else "normal"  # green if low, red if high

    # High LTI Segment
    if "LTI" in df.columns:
        lti_threshold = df["LTI"].median()
        high_lti = df[df["LTI"] > lti_threshold]
        seg1_rate = high_lti["TARGET"].mean() * 100
        top1.metric("High LTI Segment", f"{seg1_rate:.2f}%", f"LTI > {lti_threshold:.2f}", delta_color=color_metric(seg1_rate))

    # Low Income Segment
    if "INCOME_BRACKET" in df.columns:
        low_income = df[df["INCOME_BRACKET"]=="Low"]
        seg2_rate = low_income["TARGET"].mean() * 100
        top2.metric("Low Income Segment", f"{seg2_rate:.2f}%", "Income = Low", delta_color=color_metric(seg2_rate))

    # Young Applicants Segment
    if "AGE_YEARS" in df.columns:
        young = df[df["AGE_YEARS"] < 30]
        seg3_rate = young["TARGET"].mean() * 100
        top3.metric("Young Applicants", f"{seg3_rate:.2f}%", "Age < 30", delta_color=color_metric(seg3_rate))

    # -----------------------------
    # Quick Navigation Instructions
    # -----------------------------
    st.markdown("### 📌 Quick Navigation")
    st.markdown("""
    Use the sidebar to select a page and explore detailed metrics and graphs:
    1. Overview & Data Quality  
    2. Target & Risk Segmentation  
    3. Demographics & Household  
    4. Financial Health & Affordability  
    5. Correlations & Drivers
    """)

# -------------------------
# Main App
# -------------------------
def main():
    st.set_page_config(page_title="Home Credit Risk Dashboard", layout="wide")

    # Load data
    df = load_application_data()
    filtered_df, page = apply_filters(df)

    # Page routing
    if page == "Home":
        render_home_page(filtered_df)
    elif page == "Overview & Data Quality":
        render_page1(filtered_df)
    elif page == "Target & Risk Segmentation":
        render_page2(filtered_df)
    elif page == "Demographics & Household":
        render_page3(filtered_df)
    elif page == "Financial Health & Affordability":
        render_page4(filtered_df)
    elif page == "Correlations & Drivers":
        render_page5(filtered_df)

if __name__ == "__main__":
    main()
