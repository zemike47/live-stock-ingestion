from fastapi import FastAPI

from app.api.health import router as health_router

app = FastAPI(
    title="Live Stock Ingestion API",
    description="Backend API for the Live Stock Price Ingestion System",
    version="0.1.0",
)

app.include_router(health_router)

from app.api.routes import router as stock_router

app.include_router(stock_router)

app = FastAPI()

app.include_router(stock_router)

@app.get("/")
def root():
    return {
        "message": "Live Stock Ingestion API is running",
        "version": "0.1.0",
    }
    
    