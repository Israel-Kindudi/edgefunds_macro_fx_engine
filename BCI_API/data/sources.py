#sources 
from fredapi import Fred
import pandas as pd
import os


class FREDConnector:
    
    def __init__(self, api_key: str):
        self.fred = Fred(api_key=api_key)

    def get_series(self, series_id: str) -> pd.Series:
        data = self.fred.get_series(series_id)
        return data
