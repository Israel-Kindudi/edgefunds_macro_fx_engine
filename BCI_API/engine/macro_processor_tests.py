import pandas as pd

# Path to your CSV (update if necessary)
DATA_PATH = "data/processed/macro_snapshot.csv"

# Indicators we care about
REQUIRED_INDICATORS = [
    "GDP Growth Rate",
    "Inflation Rate",
    "Interest Rate",
    "Unemployment Rate",
    "Balance of Trade"
]

# -----------------------------
# Load macro snapshot with previous values
# -----------------------------
def load_macro_snapshot():
    df = pd.read_csv(DATA_PATH)

    # Keep only required indicators
    df = df[df["Indicator"].isin(REQUIRED_INDICATORS)]

    # Pivot to have both Value and Previous
    df_pivot = df.pivot_table(
        index="Country",
        columns="Indicator",
        values=["Value", "Previous"],
        aggfunc="first"
    )

    # Flatten multi-level columns
    df_pivot.columns = [f"{val}_{ind}" for val, ind in df_pivot.columns]
    
    # Drop rows missing current values
    df_pivot = df_pivot.dropna(subset=[f"Value_{ind}" for ind in REQUIRED_INDICATORS])
    
    df_pivot.reset_index(inplace=True)
    return df_pivot

# -----------------------------
# Add momentum layer (MOMI)
# -----------------------------
def add_momentum(df):
    for ind in REQUIRED_INDICATORS:
        df[f"{ind}_Delta"] = df[f"Value_{ind}"] - df[f"Previous_{ind}"]
    return df

# -----------------------------
# Add BCI score and cycle phase
# -----------------------------
def add_bci(df):
    df_z = df.copy()

    # Compute z-scores
    for ind in REQUIRED_INDICATORS:
        df_z[f"{ind}_z"] = (df_z[f"Value_{ind}"] - df_z[f"Value_{ind}"].mean()) / df_z[f"Value_{ind}"].std()

    # Compute BCI using weights (example)
    df_z["BCI"] = (
        0.4*df_z["GDP Growth Rate_z"]
        - 0.25*df_z["Inflation Rate_z"]
        + 0.2*df_z["Interest Rate_z"]
        - 0.1*df_z["Unemployment Rate_z"]
        + 0.05*df_z["Balance of Trade_z"]
    )

    # Assign economic phase based on GDP growth
    df_z["Phase"] = df_z["Value_GDP Growth Rate"].apply(
        lambda x: "Expansion" if x > 2 else ("Peak" if x > 0 else ("Contraction" if x > -2 else "Trough"))
    )

    return df_z
