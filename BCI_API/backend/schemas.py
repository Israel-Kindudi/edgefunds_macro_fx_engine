#schema.py 
from pydantic import BaseModel
from typing import Optional


class CountryMacro(BaseModel):
    country: str
    bci: float
    phase: str
    mpi: float
    rate_regime: str


class FXSignal(BaseModel):
    pair: str
    fx_score: float
    bias: str
