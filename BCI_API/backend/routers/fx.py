#fx 
from fastapi import APIRouter
from backend.schemas import FXSignal
from backend.services.macro import MacroService

router = APIRouter()
macro_service = MacroService()

@router.get("/fx/{pair}", response_model=FXSignal)
def get_fx_signal(pair: str):
    base, quote = pair.split("_")
    df_a = load_country_data(base)
    df_b = load_country_data(quote)

    return macro_service.compute_fx_signal(pair, df_a, df_b)
