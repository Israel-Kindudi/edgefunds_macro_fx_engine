#core bci 
import pandas as pd

from core.indicators import (
    growth_momentum,
    labor_momentum,
    sentiment_momentum,
    inflation_momentum
)

from utils.normalization import zscore
from utils.smoothing import ema


class BusinessCycleIndex:
    def __init__(self, window: int = 60):
        self.window = window

    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        df must contain:
        gdp_yoy, unemployment, pmi, core_cpi_yoy
        """

        df = df.copy()

        # Momentum
        df["growth_mom"] = growth_momentum(df["gdp_yoy"])
        df["labor_mom"] = labor_momentum(df["unemployment"])
        df["sentiment_mom"] = sentiment_momentum(df["pmi"])
        df["inflation_mom"] = inflation_momentum(df["core_cpi_yoy"])

        # Z-scores
        df["z_growth"] = zscore(df["growth_mom"], self.window)
        df["z_labor"] = zscore(df["labor_mom"], self.window)
        df["z_sentiment"] = zscore(df["sentiment_mom"], self.window)
        df["z_inflation"] = zscore(df["inflation_mom"], self.window)

        # Raw BCI
        df["bci_raw"] = (
            0.30 * df["z_growth"]
            + 0.25 * df["z_labor"]
            + 0.25 * df["z_sentiment"]
            + 0.20 * df["z_inflation"]
        )

        # Smoothed BCI
        df["bci"] = ema(df["bci_raw"], span=3)

        # Trend
        df["bci_trend"] = df["bci"].diff(3)

        # Phase classification
        df["phase"] = self.classify_phase(df["bci"], df["bci_trend"])

        return df

    @staticmethod
    def classify_phase(bci: pd.Series, trend: pd.Series) -> pd.Series:
        phase = []

        for b, t in zip(bci, trend):
            if b > 1 and t > 0:
                phase.append("Expansion")
            elif b > 1 and t < 0:
                phase.append("Peak")
            elif b < -1 and t < 0:
                phase.append("Contraction")
            elif b < -1 and t > 0:
                phase.append("Trough")
            else:
                phase.append("Transition")

        return pd.Series(phase, index=bci.index)
