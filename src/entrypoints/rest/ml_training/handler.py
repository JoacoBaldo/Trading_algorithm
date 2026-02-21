from fastapi import Depends, HTTPException
from typing import Optional

from src.core.contracts.ml_training.ml_training_contract import MLTrainingRequest, MLTrainingResponse
from src.core.wire import Container

async def train_model(
    request: MLTrainingRequest,
    graph: bool = False
) -> MLTrainingResponse:
    """
    Handler para entrenar un modelo de ML.
    """
    usecase = Container.get_ml_training_usecase()
    
    try:
        resp = usecase.execute(request, graph=graph)
        return resp
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
