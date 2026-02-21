"""
Usecase para listar datos de mercado guardados.
"""
from __future__ import annotations
from typing import Optional
import datetime as dt

from src.core.contracts.market_data.market_data_list_contract import (
    MarketDataListRequest,
    MarketDataListResponse,
    MarketDataPointResponse
)
from src.repositories.market_data.dynamic_repository import DynamicMarketDataRepository


class MarketDataListUseCase:

    def __init__(self, repository: DynamicMarketDataRepository):
        self._repo = repository

    def execute(self, request: MarketDataListRequest) -> MarketDataListResponse:
        records = self._repo.get_asset_data(
            asset=request.asset,
            period=request.period,
            limit=request.limit
        )
        
        data_points = []
        for record in records:
            point = MarketDataPointResponse(
                timestamp=record.timestamp,
                open=record.open,
                high=record.high,
                low=record.low,
                close=record.close,
                volume=record.volume,
                period=record.period,
                month_sin=record.month_sin,
                month_cos=record.month_cos,
                doy_sin=record.doy_sin,
                doy_cos=record.doy_cos
            )
            data_points.append(point)
        
        if request.start_date or request.end_date:
            data_points = self._filter_by_date(data_points, request.start_date, request.end_date)
        
        stats = self._repo.get_asset_stats(request.asset)
        
        return MarketDataListResponse(
            asset=request.asset,
            total_records=len(data_points),
            data=data_points,
            stats=stats
        )
    
    def _filter_by_date(
        self, 
        data_points: list[MarketDataPointResponse], 
        start_date: Optional[dt.datetime] = None,
        end_date: Optional[dt.datetime] = None
    ) -> list[MarketDataPointResponse]:
        """
        Filtra datos por rango de fechas.
        
        Args:
            data_points: Lista de puntos de datos
            start_date: Fecha de inicio (opcional)
            end_date: Fecha de fin (opcional)
            
        Returns:
            Lista filtrada
        """
        filtered_points = data_points
        
        if start_date:
            filtered_points = [
                point for point in filtered_points 
                if point.timestamp >= start_date
            ]
        
        if end_date:
            filtered_points = [
                point for point in filtered_points 
                if point.timestamp <= end_date
            ]
        
        return filtered_points
