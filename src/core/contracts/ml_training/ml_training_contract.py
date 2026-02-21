"""
Contratos para el entrenamiento de modelos de Machine Learning.
"""
from __future__ import annotations
from typing import List, Optional, Dict, Any
from enum import Enum
import datetime as dt
from pydantic import BaseModel, Field


class MLModelType(str, Enum):
    """Tipos de modelos de ML disponibles."""
    NEURAL_NETWORK = "neural_network"
    LOGISTIC_REGRESSION = "logistic_regression"
    RANDOM_FOREST = "random_forest"
    XGBOOST = "xgboost"
    LSTM = "lstm"


class TechnicalIndicator(str, Enum):
    """Indicadores técnicos disponibles del proyecto finance_AI."""
    DEMA = "dema"  # Double Exponential Moving Average
    RSI = "rsi"  # Relative Strength Index
    BB = "bb"    # Bollinger Bands
    ADX = "adx"  # Average Directional Index
    HULL = "hull"  # Hull Moving Average
    SUPERTREND = "supertrend"  # Supertrend
    SIGNAL = "signal"  # Artificial Signals


class FeatureConfig(BaseModel):
    """Configuración para un indicador técnico específico."""
    indicator: TechnicalIndicator
    parameters: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    class Config:
        use_enum_values = True


class MLTrainingRequest(BaseModel):
    """Solicitud de entrenamiento de modelo ML."""
    model: MLModelType = Field(..., description="Tipo de modelo a entrenar")
    asset: str = Field(..., description="Símbolo del activo (ej: BTC-USD)")
    features: List[FeatureConfig] = Field(..., description="Lista de indicadores técnicos")
    target_period: int = Field(default=1, description="Período de predicción (días)")
    train_split: float = Field(default=0.8, ge=0.1, le=0.9, description="Proporción de datos de entrenamiento")
    start_date: Optional[dt.datetime] = Field(None, description="Fecha de inicio para datos")
    end_date: Optional[dt.datetime] = Field(None, description="Fecha de fin para datos")
    
    class Config:
        use_enum_values = True


class TrainingMetrics(BaseModel):
    """Métricas de evaluación del modelo de clasificación."""
    accuracy: float = Field(..., description="Accuracy Score")
    precision: float = Field(..., description="Precision Score")
    recall: float = Field(..., description="Recall Score")
    f1_score: float = Field(..., description="F1 Score")
    auc_roc: float = Field(..., description="AUC-ROC Score")
    confusion_matrix: Optional[List[List[int]]] = Field(None, description="Confusion Matrix")


class ModelInfo(BaseModel):
    """Información del modelo entrenado."""
    model_type: MLModelType
    model_path: str
    feature_count: int
    training_samples: int
    created_at: dt.datetime
    hyperparameters: Dict[str, Any]


class MLTrainingResponse(BaseModel):
    """Respuesta del entrenamiento de modelo ML."""
    success: bool
    message: str
    model_info: Optional[ModelInfo] = None
    metrics: Optional[TrainingMetrics] = None
    feature_importance: Optional[Dict[str, float]] = None
    training_time_seconds: Optional[float] = None
