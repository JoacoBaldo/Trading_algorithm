"""
Funciones de indicadores técnicos con cálculo de percentiles.
"""
from __future__ import annotations
import pandas as pd
import numpy as np


class TechnicalIndicators:

    @staticmethod
    def dema_percentile(data: pd.Series, period: int = 200) -> pd.Series:
        """Double Exponential Moving Average calculada como percentil."""
        values = data.values
        alpha = 2.0 / (period + 1)
        
        # Primera EMA
        ema1 = np.zeros_like(values)
        ema1[0] = values[0]
        for i in range(1, len(values)):
            ema1[i] = alpha * values[i] + (1 - alpha) * ema1[i-1]
        
        # EMA de la EMA
        ema2 = np.zeros_like(ema1)
        ema2[0] = ema1[0]
        for i in range(1, len(ema1)):
            ema2[i] = alpha * ema1[i] + (1 - alpha) * ema2[i-1]
        
        # DEMA = 2 * EMA1 - EMA2
        dema = 2 * ema1 - ema2
        
        dema_series = pd.Series(dema, index=data.index)
        return dema_series.rank(pct=True) * 100

    @staticmethod
    def rsi(data: pd.Series, period: int = 14) -> pd.Series:
        """RSI (valores de 0 a 100, no necesita percentil)."""
        values = data.values
        delta = np.diff(values, prepend=values[0])
        
        # Separar ganancias y pérdidas
        gain = np.where(delta > 0, delta, 0)
        loss = np.where(delta < 0, -delta, 0)
        
        # Media móvil de ganancias y pérdidas
        avg_gain = np.convolve(gain, np.ones(period)/period, mode='valid')
        avg_loss = np.convolve(loss, np.ones(period)/period, mode='valid')
        
        # Pad para mantener mismo tamaño
        avg_gain = np.pad(avg_gain, (period-1, 0), mode='constant', constant_values=np.nan)
        avg_loss = np.pad(avg_loss, (period-1, 0), mode='constant', constant_values=np.nan)
        
        # Evitar división por cero
        rs = np.divide(avg_gain, avg_loss, out=np.zeros_like(avg_gain), where=avg_loss!=0)
        rsi = 100 - (100 / (1 + rs))
        
        return pd.Series(rsi, index=data.index)

    @staticmethod
    def bollinger_bands_percentile(data: pd.Series, ventana: int = 20, desviacion_estandar: float = 2) -> dict:
        """Bollinger Bands calculadas como percentiles del precio."""
        values = data.values
        
        # SMA optimizada
        sma = np.convolve(values, np.ones(ventana)/ventana, mode='valid')
        sma_padded = np.pad(sma, (ventana-1, 0), mode='constant', constant_values=np.nan)
        
        # Desviación estándar optimizada
        rolling_std = np.array([np.std(values[max(0, i-ventana+1):i+1]) for i in range(len(values))])
        
        upper_band = sma_padded + (rolling_std * desviacion_estandar)
        lower_band = sma_padded - (rolling_std * desviacion_estandar)
        middle_band = sma_padded
        
        # Calcular percentiles
        upper_percentile = pd.Series(upper_band, index=data.index).rank(pct=True) * 100
        lower_percentile = pd.Series(lower_band, index=data.index).rank(pct=True) * 100
        middle_percentile = pd.Series(middle_band, index=data.index).rank(pct=True) * 100
        
        width = ((upper_band - lower_band) / middle_band)
        width_percentile = pd.Series(width, index=data.index).rank(pct=True) * 100
        
        return {
            'bb_upper': upper_percentile,
            'bb_middle': middle_percentile,
            'bb_lower': lower_percentile,
            'bb_width': width_percentile
        }

    @staticmethod
    def adx_percentile(high: pd.Series, low: pd.Series, close: pd.Series, periodo: int = 14) -> pd.Series:
        """Average Directional Index calculado como percentil."""
        high_values = high.values
        low_values = low.values
        close_values = close.values
        
        # True Range
        tr1 = high_values - low_values
        tr2 = np.abs(high_values - np.roll(close_values, 1))
        tr3 = np.abs(low_values - np.roll(close_values, 1))
        tr = np.maximum.reduce([tr1, tr2, tr3])
        
        # Directional Movement
        up_move = high_values - np.roll(high_values, 1)
        down_move = np.roll(low_values, 1) - low_values
        
        plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
        minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
        
        # Suavizar con media móvil
        atr_smooth = np.convolve(tr, np.ones(periodo)/periodo, mode='valid')
        plus_di_smooth = np.convolve(plus_dm, np.ones(periodo)/periodo, mode='valid')
        minus_di_smooth = np.convolve(minus_dm, np.ones(periodo)/periodo, mode='valid')
        
        # Pad para mantener tamaño
        atr_smooth = np.pad(atr_smooth, (periodo-1, 0), mode='constant', constant_values=np.nan)
        plus_di_smooth = np.pad(plus_di_smooth, (periodo-1, 0), mode='constant', constant_values=np.nan)
        minus_di_smooth = np.pad(minus_di_smooth, (periodo-1, 0), mode='constant', constant_values=np.nan)
        
        # Calcular ADX
        plus_di = np.divide(100 * plus_di_smooth, atr_smooth, out=np.zeros_like(atr_smooth), where=atr_smooth!=0)
        minus_di = np.divide(100 * minus_di_smooth, atr_smooth, out=np.zeros_like(atr_smooth), where=atr_smooth!=0)
        
        dx = np.divide(100 * np.abs(plus_di - minus_di), plus_di + minus_di, out=np.zeros_like(plus_di), where=(plus_di + minus_di)!=0)
        
        adx = np.convolve(dx, np.ones(periodo)/periodo, mode='valid')
        adx = np.pad(adx, (periodo-1, 0), mode='constant', constant_values=np.nan)
        
        return pd.Series(adx, index=high.index).rank(pct=True) * 100

    @staticmethod
    def hull_moving_average_percentile(data: pd.Series, length: int = 150) -> pd.Series:
        """Hull Moving Average calculado como percentil."""
        values = data.values
        
        # WMA = 2 * src.rolling(window=length // 2).mean() - src.rolling(window=length).mean()
        wma_length2 = np.convolve(values, np.ones(length//2)/(length//2), mode='valid')
        wma_length = np.convolve(values, np.ones(length)/length, mode='valid')
        
        wma_length2 = np.pad(wma_length2, (length//2-1, 0), mode='constant', constant_values=np.nan)
        wma_length_padded = np.pad(wma_length, (length-1, 0), mode='constant', constant_values=np.nan)
        
        weighted_moving_average = 2 * wma_length2 - wma_length_padded
        
        # HMA = WMA(weighted_moving_average, int(np.sqrt(length)))
        sqrt_length = int(np.sqrt(length))
        hma = np.convolve(weighted_moving_average, np.ones(sqrt_length)/sqrt_length, mode='valid')
        hma = np.pad(hma, (sqrt_length-1, 0), mode='constant', constant_values=np.nan)
        
        return pd.Series(hma, index=data.index).rank(pct=True) * 100

    @staticmethod
    def supertrend_percentile(high: pd.Series, low: pd.Series, close: pd.Series, multiplier: float = 0.5, period: int = 10) -> pd.Series:
        """Supertrend calculado como percentil."""
        high_values = high.values
        low_values = low.values
        close_values = close.values
        
        # Calcular Hull Moving Average
        hull_values = TechnicalIndicators.hull_moving_average_percentile(close, 150).values
        
        # Calcular ATR
        tr1 = high_values - low_values
        tr2 = np.abs(high_values - np.roll(close_values, 1))
        tr3 = np.abs(low_values - np.roll(close_values, 1))
        true_range = np.maximum.reduce([tr1, tr2, tr3])
        
        atr = np.convolve(true_range, np.ones(period)/period, mode='valid')
        atr = np.pad(atr, (period-1, 0), mode='constant', constant_values=np.nan)
        
        # Bandas básicas
        basic_upperband = hull_values - (multiplier * atr)
        basic_lowerband = hull_values + (multiplier * atr)
        
        # Calcular percentiles
        upper_percentile = pd.Series(basic_upperband, index=close.index).rank(pct=True) * 100
        lower_percentile = pd.Series(basic_lowerband, index=close.index).rank(pct=True) * 100
        
        # Combinar en un solo indicador (diferencia)
        supertrend = upper_percentile - lower_percentile
        
        return supertrend

    @staticmethod
    def artificial_signals_percentile(data: pd.Series, escala: int = 100) -> pd.Series:
        """Señales artificiales calculadas como percentil."""
        values = data.values
        length = len(values) // escala
        
        if length * escala < len(values):
            # Tomar primera parte
            df1 = values[:length * escala]
            last_values = values[length * escala:]
            
            # Reshape para análisis
            df_reshaped = np.reshape(df1, (length, escala))
            
            # Encontrar máximos y mínimos
            max_values = np.isin(df_reshaped, np.amax(df_reshaped, axis=1))
            min_values = np.isin(df_reshaped, np.amin(df_reshaped, axis=1))
            
            max_signals = np.where(max_values == True, 1, 0)
            min_signals = np.where(min_values == True, 1, 0)
            
            # Procesar valores restantes si existen
            if len(last_values) > 0:
                last_max = np.isin(last_values, np.amax(last_values))
                last_min = np.isin(last_values, np.amin(last_values))
                
                last_max_signals = np.where(last_max == True, 1, 0)
                last_min_signals = np.where(last_min == True, 1, 0)
                
                max_signals = np.append(max_signals, last_max_signals)
                min_signals = np.append(min_signals, last_min_signals)
            
            # Combinar señales
            artificial_signal = min_signals - max_signals
            
            # Pad para mantener tamaño original
            padded_signal = np.pad(artificial_signal, (0, len(values) - len(artificial_signal)), mode='constant', constant_values=0)
        else:
            padded_signal = np.zeros_like(values)
        
        return pd.Series(padded_signal, index=data.index).rank(pct=True) * 100
