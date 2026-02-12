#smoothing 
import pandas as pd

def ema(series: pd.Series, span: int = 3) -> pd.Series:
    """
    Exponential moving average smoothing
    """
    return series.ewm(span=span, adjust=False).mean()
