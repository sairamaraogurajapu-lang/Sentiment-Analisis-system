# app/api/api_router.py

from fastapi import APIRouter

api_router = APIRouter()

# Import routes (we'll add these gradually)
from app.api.routes import predict, health

api_router.include_router(predict.router, prefix="/predict", tags=["Prediction"])
api_router.include_router(health.router, prefix="/health", tags=["Health"])