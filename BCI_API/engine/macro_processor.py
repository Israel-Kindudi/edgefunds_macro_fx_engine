import pandas as pd
import os

DATA_PATH = "data/processed/macro_snapshot.csv"

REQUIRED_INDICATORS = [
    "GDP Growth Rate",
    "Inflation Rate",
    "Interest Rate",
    "Unemployment Rate",
    "Balance of Trade"
]


# -----------------------------
# Load & Pivot Snapshot
# -----------------------------
def load_macro_snapshot():
    df = pd.read_csv(DATA_PATH)

    df = df[df["Indicator"].isin(REQUIRED_INDICATORS)]

    df_pivot = df.pivot_table(
        index="Country",
        columns="Indicator",
        values="Value",
        aggfunc="first"
    )

    df_pivot = df_pivot.dropna()

    return df_pivot


# -----------------------------
# Business Cycle Index (Snapshot Version)
# -----------------------------
def compute_bci(row):
    return (
        0.4 * row["GDP Growth Rate"] +
        0.2 * row["Balance of Trade"] -
        0.2 * row["Inflation Rate"] -
        0.2 * row["Unemployment Rate"]
    )


def add_bci(df):
    df["BCI"] = df.apply(compute_bci, axis=1)
    return df


# -----------------------------
# Monetary Policy Index
# -----------------------------
def compute_mpi(row):
    real_rate = row["Interest Rate"] - row["Inflation Rate"]
    return real_rate


def add_mpi(df):
    df["MPI"] = df.apply(compute_mpi, axis=1)
    return df


# -----------------------------
# Final Currency Strength
# -----------------------------
def add_currency_strength(df):
    df["Strength"] = 0.6 * df["BCI"] + 0.4 * df["MPI"]
    return df.sort_values("Strength", ascending=False)
