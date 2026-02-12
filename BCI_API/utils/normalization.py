#normalization 
import pandas as pd
import numpy as np

def zscore(series : pd.Series, window : int = 60) -> pd.Series:
    """
     Rolling Z-score normalization
     
    """
    mean = series.rolling(window).mean()
    std = (series -mean) /std
    return z.clip(-3,3)
    