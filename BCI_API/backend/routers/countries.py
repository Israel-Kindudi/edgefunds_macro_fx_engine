from fastapi import APIRouter
from backend.schemas import CountryMacro
from backend.services.macro import MacroService
from data.loaders import load_country_data   # ← ADD THIS

router = APIRouter()
macro_service = MacroService()

@router.get("/country/{country}", response_model=CountryMacro)
def get_country_macro(country: str):
    df = load_country_data(country)
    return macro_service.compute_country_macro(country, df)
