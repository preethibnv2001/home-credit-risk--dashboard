import pandas as pd
import numpy as np
import streamlit as st


@st.cache_data
def load_application_data(path: str = r"D:\streamlit\application_train.csv") -> pd.DataFrame:
    """Load and preprocess the application_train.csv dataset."""
    df = pd.read_csv(path)

    # -------------------------
    # Feature Engineering
    # -------------------------
    # Age in years
    if "DAYS_BIRTH" in df.columns:
        df["AGE_YEARS"] = (-df["DAYS_BIRTH"] / 365.25).astype(int)

    # Employment years
    if "DAYS_EMPLOYED" in df.columns:
        df["EMPLOYMENT_YEARS"] = df["DAYS_EMPLOYED"].apply(
            lambda x: np.nan if x > 365000 else -x / 365.25
        )

    # Ratios
    df["DTI"] = df["AMT_ANNUITY"] / df["AMT_INCOME_TOTAL"]
    df["LTI"] = df["AMT_CREDIT"] / df["AMT_INCOME_TOTAL"]
    df["ANNUITY_TO_CREDIT"] = df["AMT_ANNUITY"] / df["AMT_CREDIT"]

    # Income brackets (quartiles)
    df["INCOME_BRACKET"] = pd.qcut(
        df["AMT_INCOME_TOTAL"],
        q=4,
        labels=["Low", "Mid-Low", "Mid-High", "High"]
    )

    # High credit flag
    df["HIGH_CREDIT"] = (df["AMT_CREDIT"] > 1_000_000).astype(int)

    # -------------------------
    # Missing value handling
    # -------------------------
    missing_pct = df.isnull().mean()
    drop_cols = missing_pct[missing_pct > 0.6].index
    df = df.drop(columns=drop_cols)

    # Impute remaining numerics with median, categoricals with mode
    for col in df.columns:
        if df[col].isnull().any():
            if df[col].dtype in ("float64", "int64"):
                df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna(df[col].mode()[0])

    # -------------------------
    # Outlier handling (Winsorize top/bottom 1%)
    # -------------------------
    for col in ["AMT_INCOME_TOTAL", "AMT_CREDIT", "AMT_ANNUITY"]:
        if col in df.columns:
            lower = df[col].quantile(0.01)
            upper = df[col].quantile(0.99)
            df[col] = df[col].clip(lower, upper)

    # -------------------------
    # Rare label handling
    # -------------------------
    cat_cols = df.select_dtypes(include=["object"]).columns
    for col in cat_cols:
        freqs = df[col].value_counts(normalize=True)
        rare_cats = freqs[freqs < 0.01].index
        df[col] = df[col].replace(rare_cats, "Other")

    return df
