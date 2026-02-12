#dashboard 
import pandas as pd
from rich.console import Console
from rich.table import Table
from macro_processor_tests import load_macro_snapshot, add_momentum, add_bci

# -----------------------------
# Load and process macro data
# -----------------------------
df = load_macro_snapshot()
df = add_momentum(df)
df = add_bci(df)

REQUIRED_INDICATORS = [
    "GDP Growth Rate",
    "Inflation Rate",
    "Interest Rate",
    "Unemployment Rate",
    "Balance of Trade"
]
# -----------------------------
# Compute MOMI as sum of deltas (do this first!)
# -----------------------------
df["MOMI"] = df[[f"{ind}_Delta" for ind in REQUIRED_INDICATORS]].sum(axis=1)

# -----------------------------
# Example FX signals (now MOMI exists!)
# -----------------------------
fx_signals = []
countries = df["Country"].tolist()
for i in range(len(countries)-1):
    pair = f"{countries[i]}/{countries[i+1]}"
    momi_diff = df.loc[i, "MOMI"] - df.loc[i+1, "MOMI"]
    direction = "BUY" if momi_diff > 0 else "SELL"
    fx_signals.append({
        "pair": pair,
        "signal_value": round(momi_diff, 3),
        "direction": direction
    })

# -----------------------------
# Example FX signals (placeholder, replace with your engine output)
# -----------------------------
# Here we generate signals from MOMI or BCI differences
# For simplicity, BUY if MOMI positive, SELL if negative
fx_signals = []
countries = df["Country"].tolist()
for i in range(len(countries)-1):
    pair = f"{countries[i]}/{countries[i+1]}"
    momi_diff = df.loc[i, "MOMI"] - df.loc[i+1, "MOMI"]
    direction = "BUY" if momi_diff > 0 else "SELL"
    fx_signals.append({
        "pair": pair,
        "signal_value": round(momi_diff, 3),
        "direction": direction
    })

# -----------------------------
# Build rich table
# -----------------------------
console = Console()
table = Table(title="📊 Macro / BCI / FX Dashboard")

# Columns
table.add_column("Country", style="bold cyan")
table.add_column("BCI", justify="right")
table.add_column("Phase", style="bold magenta")
table.add_column("MOMI", justify="right")
table.add_column("FX Signal", justify="center")

# Populate rows
for idx, row in df.iterrows():
    # Color BCI
    bci_color = "green" if row["BCI"] > 0.5 else "yellow" if row["BCI"] > 0 else "red"
    # Color MOMI
    momi_color = "green" if row["MOMI"] > 0 else "red"

    # Find FX signal for this country (simplified)
    fx_signal_text = ""
    for sig in fx_signals:
        if row["Country"] in sig["pair"]:
            fx_signal_text = f"{sig['pair']} {sig['direction']} ({sig['signal_value']})"

    table.add_row(
        row["Country"],
        f"[{bci_color}]{row['BCI']:.3f}[/{bci_color}]",
        f"[bold magenta]{row['Phase']}[/bold magenta]",
        f"[{momi_color}]{row['MOMI']:.3f}[/{momi_color}]",
        fx_signal_text
    )

# Print dashboard
console.print(table)
