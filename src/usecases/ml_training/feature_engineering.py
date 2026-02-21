"""
Ingeniería de atributos con one-hot encoding para clasificación.
"""
from __future__ import annotations
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple

from .technical_indicators import TechnicalIndicators


class FeatureEngineering:

    @staticmethod
    def one_hot_encode_percentile(values: pd.Series, feature_name: str) -> pd.DataFrame:
        """
        Aplica one-hot encoding a valores percentiles en rangos específicos.
        
        Rangos: [0-10], [11-30], [31-50], [51-70], [71-80], [81-90], [91-100]
        """
        # Definir rangos
        bins = [0, 10, 30, 50, 70, 80, 90, 100]
        labels = ['0_10', '11_30', '31_50', '51_70', '71_80', '81_90', '91_100']
        
        # Categorizar valores
        categories = pd.cut(values, bins=bins, labels=labels, include_lowest=True)
        
        # One-hot encoding
        one_hot = pd.get_dummies(categories, prefix=feature_name)
        
        # Asegurar que todas las columnas existan (rellenar con 0 si no)
        for label in labels:
            col_name = f"{feature_name}_{label}"
            if col_name not in one_hot.columns:
                one_hot[col_name] = 0
        
        return one_hot

    @staticmethod
    def create_classification_target(data: pd.Series, period: int = 1) -> pd.Series:
        """
        Crea variable target para clasificación binaria.
        1 = Subida de precio, 0 = Bajada de precio
        """
        future_return = data.pct_change(period).shift(-period)
        target = (future_return > 0).astype(int)
        return target

    @staticmethod
    def generate_features(df: pd.DataFrame, features_config: List[Dict]) -> Tuple[pd.DataFrame, List[str]]:
        """
        Genera todas las features para el modelo de clasificación.
        Usa los indicadores del proyecto finance_AI.
        
        Args:
            df: DataFrame con datos OHLCV
            features_config: Lista de configuraciones de features
            
        Returns:
            Tuple con (DataFrame de features, lista de nombres de features)
        """
        features_df = pd.DataFrame(index=df.index)
        feature_names = []
        
        # Procesar cada configuración de feature
        for config in features_config:
            indicator = config['indicator']
            params = config.get('parameters', {})
            
            if indicator == 'dema':
                period = params.get('period', 200)
                dema_pct = TechnicalIndicators.dema_percentile(df['close'], period)
                one_hot = FeatureEngineering.one_hot_encode_percentile(dema_pct, f'dema_{period}')
                features_df = pd.concat([features_df, one_hot], axis=1)
                feature_names.extend(one_hot.columns.tolist())
                
            elif indicator == 'rsi':
                period = params.get('period', 14)
                rsi_values = TechnicalIndicators.rsi(df['close'], period)
                # RSI ya está en escala 0-100, aplicamos one-hot directamente
                one_hot = FeatureEngineering.one_hot_encode_percentile(rsi_values, f'rsi_{period}')
                features_df = pd.concat([features_df, one_hot], axis=1)
                feature_names.extend(one_hot.columns.tolist())
                
            elif indicator == 'bb':
                ventana = params.get('ventana', 20)
                desviacion_estandar = params.get('desviacion_estandar', 2)
                bb_dict = TechnicalIndicators.bollinger_bands_percentile(
                    df['close'], ventana, desviacion_estandar
                )
                
                for key, values in bb_dict.items():
                    one_hot = FeatureEngineering.one_hot_encode_percentile(values, f'bb_{key}_{ventana}')
                    features_df = pd.concat([features_df, one_hot], axis=1)
                    feature_names.extend(one_hot.columns.tolist())
                    
            elif indicator == 'adx':
                periodo = params.get('periodo', 14)
                adx_pct = TechnicalIndicators.adx_percentile(
                    df['high'], df['low'], df['close'], periodo
                )
                one_hot = FeatureEngineering.one_hot_encode_percentile(adx_pct, f'adx_{periodo}')
                features_df = pd.concat([features_df, one_hot], axis=1)
                feature_names.extend(one_hot.columns.tolist())
                
            elif indicator == 'hull':
                length = params.get('length', 150)
                hull_pct = TechnicalIndicators.hull_moving_average_percentile(df['close'], length)
                one_hot = FeatureEngineering.one_hot_encode_percentile(hull_pct, f'hull_{length}')
                features_df = pd.concat([features_df, one_hot], axis=1)
                feature_names.extend(one_hot.columns.tolist())
                
            elif indicator == 'supertrend':
                multiplier = params.get('multiplier', 0.5)
                period = params.get('period', 10)
                supertrend_pct = TechnicalIndicators.supertrend_percentile(
                    df['high'], df['low'], df['close'], multiplier, period
                )
                one_hot = FeatureEngineering.one_hot_encode_percentile(supertrend_pct, f'supertrend_{multiplier}_{period}')
                features_df = pd.concat([features_df, one_hot], axis=1)
                feature_names.extend(one_hot.columns.tolist())
                
            elif indicator == 'signal':
                escala = params.get('escala', 100)
                signal_pct = TechnicalIndicators.artificial_signals_percentile(df['close'], escala)
                one_hot = FeatureEngineering.one_hot_encode_percentile(signal_pct, f'signal_{escala}')
                features_df = pd.concat([features_df, one_hot], axis=1)
                feature_names.extend(one_hot.columns.tolist())
        
        return features_df, feature_names

    @staticmethod
    def prepare_classification_dataset(df: pd.DataFrame, features_config: List[Dict], target_period: int = 1) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Prepara el dataset completo para clasificación.
        
        Args:
            df: DataFrame con datos OHLCV
            features_config: Configuración de features
            target_period: Período para target de clasificación
            
        Returns:
            Tuple con (X, y, feature_names)
        """
        # Generar features
        features_df, feature_names = FeatureEngineering.generate_features(df, features_config)
        
        # Crear target usando artificial_signals_percentile como salida
        target_values = TechnicalIndicators.artificial_signals_percentile(df['close'], 100)
        
        # Convertir a clasificación binaria (1 si señal > 50, 0 si señal <= 50)
        target = (target_values > 50).astype(int)
        
        # Eliminar filas con NaN (tanto en features como en target)
        valid_indices = ~(features_df.isna().any(axis=1) | target.isna())
        
        X = features_df[valid_indices].values
        y = target[valid_indices].values
        
        return X, y, feature_names
