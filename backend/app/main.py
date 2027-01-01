
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.routes import router as stock_router
from app.api.websocket import router as websocket_router

app = FastAPI(
    title="Live Stock Ingestion API",
    description="Backend API for the Live Stock Price Ingestion System",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all API routers
app.include_router(health_router)
app.include_router(stock_router)
app.include_router(websocket_router)


@app.get("/")
def root():
    return {
        "message": "Live Stock Ingestion API is running",
        "version": "0.1.0",
    }
