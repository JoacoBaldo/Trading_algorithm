"""
Router para endpoints de entrenamiento de modelos ML.
"""
from fastapi import APIRouter

from .handler import train_model

router = APIRouter(prefix="/ml-training", tags=["ML Training"])

# Endpoint POST para entrenar un modelo
router.add_api_route(
    path="/train",
    methods=["POST"],
    endpoint=train_model,
    summary="Train a ML model",
    description="Train a machine learning model (Neural Network, Logistic Regression, etc.) with specified features"
)
