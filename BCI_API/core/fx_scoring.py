#fx_scoring 
import pandas as pd


class FXMacroScorer:
    def __init__(self, rate_weight: float = 1.5):
        self.rate_weight = rate_weight

    def score_pair(
        self,
        df_a: pd.DataFrame,
        df_b: pd.DataFrame,
        pair_name: str = "A/B"
    ) -> pd.DataFrame:
        """
        df_a and df_b must contain:
        - bci
        - mpi
        """

        df = pd.DataFrame(index=df_a.index)
        df["pair"] = pair_name

        # Relative scores
        df["bci_diff"] = df_a["bci"] - df_b["bci"]
        df["mpi_diff"] = df_a["mpi"] - df_b["mpi"]

        df["fx_score"] = df["bci_diff"] + self.rate_weight * df["mpi_diff"]

        df["bias"] = df["fx_score"].apply(self._classify_bias)

        return df

    @staticmethod
    def _classify_bias(score: float) -> str:
        if score >= 2:
            return "Strong Bullish"
        elif score >= 1:
            return "Bullish"
        elif score <= -2:
            return "Strong Bearish"
        elif score <= -1:
            return "Bearish"
        else:
            return "Neutral"
