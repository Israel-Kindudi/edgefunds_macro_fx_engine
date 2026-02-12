import pandas as pd

def growth_momentum(gdp_yoy: pd.Series) -> pd.Series:
    return gdp_yoy.diff(1)

def labor_momentum(unemployment: pd.Series) -> pd.Series:
    return -(unemployment.diff(3))

def sentiment_momentum(pmi: pd.Series) -> pd.Series:
    return pmi.diff(3)

def inflation_momentum(core_cpi_yoy: pd.Series) -> pd.Series:
    return core_cpi_yoy.diff(3)
