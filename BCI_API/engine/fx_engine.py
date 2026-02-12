#fx engine 
from macro_processor_tests import load_macro_snapshot, add_bci, add_mpi, add_currency_strength,add_momentum

TRADE_THRESHOLD = 0.5

def generate_fx_signal(base, quote, df):
    base_strength = df.loc[base, "Strength"]
    quote_strength = df.loc[quote, "Strength"]

    signal_value = base_strength - quote_strength

    if signal_value > TRADE_THRESHOLD:
        direction = "BUY"
    elif signal_value < -TRADE_THRESHOLD:
        direction = "SELL"
    else:
        direction = "NEUTRAL"

    return {
        "pair": f"{base}/{quote}",
        "signal_value": round(signal_value, 3),
        "direction": direction
    }


if __name__ == "__main__":
    df = load_macro_snapshot()
    df = add_bci(df)
    df = add_mpi(df)
    df = add_momentum(df)
    df = add_currency_strength(df)
    df = classify_cycle(df)

    print("\n===== MACRO SCORING DASHBOARD =====\n")
    print(
    df[[
        "BCI",
        "MPI",
        "MOMI",
        "Strength",
        "Cycle_Phase"
    ]].round(3)
)

