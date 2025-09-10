# page3_demographics.py
# Streamlit Page 3 — Demographics & Household Profile

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff

def render_page3(df: pd.DataFrame):
    st.title("👨‍👩‍👧 Demographics & Household Profile")

    # --- KPIs ---
    st.subheader("Key Demographic Metrics")
    col1, col2, col3, col4, col5 = st.columns(5)
    col6, col7, col8, col9, col10 = st.columns(5)

    pct_male = (df["CODE_GENDER"].eq("M").mean()) * 100
    pct_female = (df["CODE_GENDER"].eq("F").mean()) * 100
    avg_age_def = df.loc[df["TARGET"] == 1, "AGE_YEARS"].mean()
    avg_age_nondef = df.loc[df["TARGET"] == 0, "AGE_YEARS"].mean()
    pct_with_children = (df["CNT_CHILDREN"] > 0).mean() * 100
    avg_family_size = df["CNT_FAM_MEMBERS"].mean()
    pct_married = df["NAME_FAMILY_STATUS"].str.contains("Married").mean() * 100
    pct_higher_edu = df["NAME_EDUCATION_TYPE"].isin(
        ["Higher education", "Academic degree"]
    ).mean() * 100
    pct_with_parents = (df["NAME_HOUSING_TYPE"] == "With parents").mean() * 100
    avg_emp_years = df["EMPLOYMENT_YEARS"].mean()

    col1.metric("% Male", f"{pct_male:.1f}%")
    col2.metric("% Female", f"{pct_female:.1f}%")
    col3.metric("Avg Age (Defaulters)", f"{avg_age_def:.1f}")
    col4.metric("Avg Age (Repaid)", f"{avg_age_nondef:.1f}")
    col5.metric("% With Children", f"{pct_with_children:.1f}%")

    col6.metric("Avg Family Size", f"{avg_family_size:.2f}")
    col7.metric("% Married", f"{pct_married:.1f}%")
    col8.metric("% Higher Education", f"{pct_higher_edu:.1f}%")
    col9.metric("% Living w/ Parents", f"{pct_with_parents:.1f}%")
    col10.metric("Avg Employment Years", f"{avg_emp_years:.1f}")

    st.markdown("---")

    # --- Charts ---
    st.subheader("Household & Demographic Distributions")

    # Row 1
    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(df, x="AGE_YEARS", nbins=40,
                           title="Age Distribution (All Applicants)")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.histogram(df, x="AGE_YEARS", color="TARGET",
                           nbins=40, barmode="overlay",
                           title="Age Distribution by Target")
        st.plotly_chart(fig, use_container_width=True)

    # Row 2
    c3, c4, c5 = st.columns(3)
    with c3:
        df_counts = df["CODE_GENDER"].value_counts().reset_index()
        df_counts.columns = ["Gender", "Count"]
        fig = px.bar(
            df_counts,
            x="Gender",
            y="Count",
            color="Gender",
            title="Gender Distribution"
            )

        st.plotly_chart(fig, use_container_width=True)
    with c4:
        # Step 1: Get counts and reset index
        df_counts = df["NAME_FAMILY_STATUS"].value_counts().reset_index()

        # Step 2: Rename columns explicitly
        df_counts.columns = ["FamilyStatus", "Count"]

        # Step 3: Plot bar chart
        fig = px.bar(
            df_counts,
            x="FamilyStatus",
            y="Count",
            color="FamilyStatus",
            title="Family Status Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)
    with c5:
        # Step 1: Compute counts and reset index
        df_counts = df["NAME_EDUCATION_TYPE"].value_counts().reset_index()

        # Step 2: Rename columns explicitly
        df_counts.columns = ["Education", "Count"]

        # Step 3: Create bar chart
        fig = px.bar(
            df_counts,
            x="Education",
            y="Count",
            color="Education",
            title="Education Distribution"
            )

        fig.update_layout(xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)

    # Row 3
    c6, c7 = st.columns(2)
    with c6:
        # Step 1: Get top 10 occupations counts
        top_occ = df["OCCUPATION_TYPE"].value_counts().head(10).reset_index()

        # Step 2: Rename columns safely
        top_occ.columns = ["Occupation", "Count"]

        # Step 3: Plot bar chart
        fig = px.bar(
            top_occ,
            x="Occupation",
            y="Count",
            color="Occupation",
            title="Top 10 Occupations"
            )

        st.plotly_chart(fig, use_container_width=True)
    with c7:
        fig = px.pie(df, names="NAME_HOUSING_TYPE",
                     title="Housing Type Distribution")
        st.plotly_chart(fig, use_container_width=True)

    # Row 4
    c8, c9, c10 = st.columns(3)
    with c8:
        fig = px.histogram(df, x="CNT_CHILDREN",
                           title="Number of Children Distribution")
        st.plotly_chart(fig, use_container_width=True)
    with c9:
        fig = px.box(df, x="TARGET", y="AGE_YEARS",
                     title="Age vs Default Status",
                     labels={"TARGET":"Default"})
        st.plotly_chart(fig, use_container_width=True)
    with c10:
        corr_df = df[["AGE_YEARS", "CNT_CHILDREN", "CNT_FAM_MEMBERS", "TARGET"]].corr()
        z = corr_df.values
        x = corr_df.columns.tolist()
        y = corr_df.index.tolist()
        fig = ff.create_annotated_heatmap(z, x=x, y=y, colorscale="RdBu", showscale=True)
        fig.update_layout(title="Correlation Heatmap (Age, Children, Family, Target)")
        st.plotly_chart(fig, use_container_width=True)

    # --- Insights ---
    st.markdown("### 📝 Narrative Insights")
    st.write("""
    - 👶 **Younger applicants** tend to show higher default rates, confirming life-stage risk exposure.  
    - 👨‍👩‍👧 Larger **family sizes and more children** correlate with modestly higher risk, likely due to increased financial strain.  
    - 🎓 Applicants with **higher education** and those who are **married** generally display safer repayment behavior.  
    """)
