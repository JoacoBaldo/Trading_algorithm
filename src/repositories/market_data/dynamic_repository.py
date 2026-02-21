"""
Repository dinámico para MarketData usando SQLAlchemy + SQLite.
Crea y maneja tablas específicas por cada activo.
"""
from __future__ import annotations
from sqlalchemy.orm import Session
from sqlalchemy import text
import pandas as pd
import datetime as dt

from src.core.contracts.market_data import MarketDataRequest, MarketDataResponse, MarketDataPoint
from src.repositories.market_data.repository import MarketDataRepository
from src.repositories.market_data.dynamic_dao import create_asset_model, get_asset_model


def cyclic_datetime(dt_obj: dt.datetime) -> dict:
    """
    Calcula atributos cíclicos para una fecha.
    
    Args:
        dt_obj: Objeto datetime
        
    Returns:
        Diccionario con atributos cíclicos
    """
    import math
    
    month = dt_obj.month
    month_angle = 2 * math.pi * (month / 12)
    month_sin = math.sin(month_angle)
    month_cos = math.cos(month_angle)

    day_of_year = dt_obj.timetuple().tm_yday
    doy_angle = 2 * math.pi * (day_of_year / 365)
    doy_sin = math.sin(doy_angle)
    doy_cos = math.cos(doy_angle)

    return {
        "month_sin": month_sin,
        "month_cos": month_cos,
        "doy_sin": doy_sin,
        "doy_cos": doy_cos,
    }


class DynamicMarketDataRepository(MarketDataRepository):
    """
    Repository que crea tablas dinámicas por activo y gestiona los datos.
    """

    def __init__(self, session: Session):
        self._session = session

    def save(self, request: MarketDataRequest, response: MarketDataResponse) -> None:
        AssetModel = get_asset_model(response.asset)
        AssetModel.__table__.create(bind=self._session.bind, checkfirst=True)
        
        data_list = []
        for point in response.data:
            data_list.append({
                'timestamp': point.timestamp,
                'open': point.open,
                'high': point.high,
                'low': point.low,
                'close': point.close,
                'volume': point.volume,
                'period': response.period
            })
        
        if not data_list:
            return
        
        new_df = pd.DataFrame(data_list)
        new_df['timestamp'] = pd.to_datetime(new_df['timestamp'])
        
        if new_df['timestamp'].dt.tz is not None:
            new_df['timestamp'] = new_df['timestamp'].dt.tz_convert('UTC')
            new_df['timestamp'] = new_df['timestamp'].dt.tz_localize(None)
        
        existing_query = self._session.query(AssetModel).filter(
            AssetModel.period == response.period
        )
        existing_data = []
        for record in existing_query:
            existing_data.append({
                'timestamp': record.timestamp,
                'open': record.open,
                'high': record.high,
                'low': record.low,
                'close': record.close,
                'volume': record.volume,
                'period': record.period
            })
        
        if existing_data:
            existing_df = pd.DataFrame(existing_data)
            existing_df['timestamp'] = pd.to_datetime(existing_df['timestamp'])
            
            if existing_df['timestamp'].dt.tz is not None:
                existing_df['timestamp'] = existing_df['timestamp'].dt.tz_convert('UTC')
                existing_df['timestamp'] = existing_df['timestamp'].dt.tz_localize(None)
        else:
            existing_df = pd.DataFrame()
        
        final_df = self._map_and_deduplicate_data(new_df, existing_df, response.asset)
        
        if final_df.empty:
            return
        
        saved_count = 0
        for _, row in final_df.iterrows():
            timestamp = row['timestamp']
            if hasattr(timestamp, 'tz') and timestamp.tz is not None:
                timestamp = timestamp.tz_convert('UTC').tz_localize(None)
            
            cyc_attrs = cyclic_datetime(timestamp)
            
            new_record = AssetModel(
                timestamp=row['timestamp'],
                open=float(row['open']),
                high=float(row['high']),
                low=float(row['low']),
                close=float(row['close']),
                volume=int(row['volume']),
                period=row['period'],
                month_sin=cyc_attrs['month_sin'],
                month_cos=cyc_attrs['month_cos'],
                doy_sin=cyc_attrs['doy_sin'],
                doy_cos=cyc_attrs['doy_cos']
            )
            self._session.add(new_record)
            saved_count += 1
        
        self._session.commit()

    def _map_and_deduplicate_data(self, new_df: pd.DataFrame, existing_df: pd.DataFrame, asset: str) -> pd.DataFrame:
        if existing_df.empty:
            return new_df
        
        combined_df = pd.concat([existing_df, new_df], ignore_index=True)
        combined_df = combined_df.sort_values('timestamp')
        
        deduplicated_df = combined_df.drop_duplicates(
            subset=['timestamp', 'period'], 
            keep='last'
        )
        
        if not existing_df.empty:
            existing_df['unique_key'] = existing_df['timestamp'].astype(str) + '_' + existing_df['period']
            deduplicated_df['unique_key'] = deduplicated_df['timestamp'].astype(str) + '_' + deduplicated_df['period']
            
            new_records_df = deduplicated_df[~deduplicated_df['unique_key'].isin(existing_df['unique_key'])]
            new_records_df = new_records_df.drop('unique_key', axis=1)
            
            return new_records_df
        else:
            return deduplicated_df

    def get_asset_data(self, asset: str, period: str = None, limit: int = None) -> list:
        try:
            AssetModel = get_asset_model(asset)
            
            query = self._session.query(AssetModel)
            
            if period:
                query = query.filter(AssetModel.period == period)
            
            query = query.order_by(AssetModel.timestamp.desc())
            
            if limit:
                query = query.limit(limit)
            
            records = query.all()
            
            return records
            
        except Exception as e:
            return []

    def list_assets(self) -> list:
        """
        Lista todos los activos que tienen tablas creadas.
        
        Returns:
            Lista de nombres de activos
        """
        try:
            # Obtener todas las tablas que empiezan con 'asset_'
            result = self._session.execute(text("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name LIKE 'asset_%'
                ORDER BY name
            """))
            
            assets = []
            for row in result:
                table_name = row[0]
                # Extraer el nombre del activo del nombre de la tabla
                asset_name = table_name.replace('asset_', '').replace('_', '-', 1)
                assets.append(asset_name)
            
            return assets
            
        except Exception as e:
            return []

    def get_asset_stats(self, asset: str) -> dict:
        try:
            AssetModel = get_asset_model(asset)
            
            total_records = self._session.query(AssetModel).count()
            
            if total_records == 0:
                return {'total_records': 0}
            
            last_record = self._session.query(AssetModel).order_by(
                AssetModel.timestamp.desc()
            ).first()
            
            first_record = self._session.query(AssetModel).order_by(
                AssetModel.timestamp.asc()
            ).first()
            
            stats = {
                'total_records': total_records,
                'first_date': first_record.timestamp if first_record else None,
                'last_date': last_record.timestamp if last_record else None,
                'last_price': last_record.close if last_record else None,
                'table_name': AssetModel.__tablename__
            }
            
            return stats
            
        except Exception as e:
            return {'error': str(e)}
