#macro 
import pandas as pd

from core.bci import BusinessCycleIndex
from core.rate_cycle import MonetaryPolicyIndex
from core.fx_scoring import FXMacroScorer


class MacroService:
    def __init__(self):
        self.bci_engine = BusinessCycleIndex()
        self.mpi_engine = MonetaryPolicyIndex()
        self.fx_engine = FXMacroScorer()

    def compute_country_macro(self, country: str, df: pd.DataFrame) -> dict:
        df = self.bci_engine.compute(df)
        df = self.mpi_engine.compute(df)

        latest = df.iloc[-1]

        return {
            "country": country,
            "bci": round(latest["bci"], 2),
            "phase": latest["phase"],
            "mpi": round(latest["mpi"], 2),
            "rate_regime": latest["rate_regime"],
        }

    def compute_fx_signal(
        self,
        pair: str,
        df_a: pd.DataFrame,
        df_b: pd.DataFrame
    ) -> dict:
        scored = self.fx_engine.score_pair(df_a, df_b, pair)
        latest = scored.iloc[-1]

        return {
            "pair": pair,
            "fx_score": round(latest["fx_score"], 2),
            "bias": latest["bias"],
        }
