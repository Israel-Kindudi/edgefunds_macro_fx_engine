#main 
from fastapi import FastAPI
from backend.routers import countries, fx

app = FastAPI(title="FX Macro Cycle Engine")

app.include_router(countries.router, prefix="/api")
app.include_router(fx.router, prefix="/api")

@app.get("/")
def root():
    return {"status": "FX Macro Engine Running"}
