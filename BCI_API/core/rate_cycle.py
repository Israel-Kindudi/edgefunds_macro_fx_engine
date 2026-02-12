#rate_cycle 
import pandas as pd
import numpy as np


class MonetaryPolicyIndex:
    def __init__(self, lookback: int = 12):
        self.lookback = lookback

    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        df must contain:
        policy_rate, yield_2y, yield_10y
        """

        df = df.copy()

        # Policy rate change (bps)
        df["rate_change"] = (
            df["policy_rate"] - df["policy_rate"].shift(self.lookback)
        ) * 100

        df["policy_score"] = df["rate_change"].apply(self._policy_score)

        # Yield curve slope
        df["curve_slope"] = df["yield_10y"] - df["yield_2y"]
        df["curve_change"] = df["curve_slope"].diff(3)

        df["curve_score"] = df["curve_change"].apply(self._curve_score)

        # Final MPI
        df["mpi_raw"] = df["policy_score"] + df["curve_score"]
        df["mpi"] = df["mpi_raw"].clip(-2, 2)

        # Regime label
        df["rate_regime"] = df["mpi"].apply(self._label_regime)

        return df

    @staticmethod
    def _policy_score(rate_change_bps: float) -> int:
        if rate_change_bps >= 100:
            return 2
        elif rate_change_bps >= 25:
            return 1
        elif rate_change_bps <= -100:
            return -2
        elif rate_change_bps <= -25:
            return -1
        else:
            return 0

    @staticmethod
    def _curve_score(curve_change: float) -> float:
        if curve_change > 0.25:
            return 0.5
        elif curve_change < -0.25:
            return -0.5
        else:
            return 0.0

    @staticmethod
    def _label_regime(mpi: float) -> str:
        if mpi >= 1.5:
            return "Aggressive Hiking"
        elif mpi >= 0.5:
            return "Hiking"
        elif mpi <= -1.5:
            return "Aggressive Easing"
        elif mpi <= -0.5:
            return "Easing"
        else:
            return "Neutral"
