"""
Provider Protocol/Interface para obtener datos de mercado.
"""
from __future__ import annotations
from typing import Protocol
import yfinance as yf
import datetime as dt
import pandas as pd
from typing import List

from src.core.contracts.market_data import MarketDataRequest, MarketDataResponse, MarketDataPoint


class MarketDataProvider(Protocol):

    def fetch(self, request: MarketDataRequest) -> MarketDataResponse:
        ...


class YahooFinanceProvider:
    """Market data provider using Yahoo Finance API via yfinance."""

    def fetch(self, request: MarketDataRequest) -> MarketDataResponse:
        try:
            ticker = yf.Ticker(request.asset)
            
            if request.period == "d":
                interval = "1d"
            elif request.period == "1h":
                interval = "1h"
            elif request.period == "1m":
                interval = "1m"
            elif request.period == "1wk":
                interval = "1wk"
            elif request.period == "15m":
                interval = "15m"
            else:
                interval = "1d"
            
            if request.datetime:
                period = "1d"
                hist = ticker.history(period=period, interval=interval)
            elif request.start_date:
                end_date = request.end_date or dt.datetime.utcnow()
                start_str = request.start_date.strftime("%Y-%m-%d")
                end_str = end_date.strftime("%Y-%m-%d")
                hist = ticker.history(start=start_str, end=end_str, interval=interval)
            else:
                period = "30d"
                hist = ticker.history(period=period, interval=interval)
            
            if hist.empty:
                return MarketDataResponse(
                    asset=request.asset,
                    period=request.period,
                    data=[]
                )
            
            df = pd.DataFrame(hist)
            
            if df.index.name is not None or len(df.index) > 0:
                df.reset_index(inplace=True)
            
            column_mapping = {
                'Date': 'timestamp',
                'date': 'timestamp',
                'Datetime': 'timestamp',
                'datetime': 'timestamp',
                'index': 'timestamp',
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume',
                'Adj Close': 'adj_close'
            }
            
            df.rename(columns=column_mapping, inplace=True)
            
            if 'timestamp' not in df.columns:
                for col in df.columns:
                    if df[col].dtype == 'datetime64[ns]' or 'date' in col.lower():
                        df.rename(columns={col: 'timestamp'}, inplace=True)
                        break
                else:
                    df.rename(columns={df.columns[0]: 'timestamp'}, inplace=True)
            
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            required_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in required_columns:
                if col not in df.columns:
                    df[col] = 0
            
            data_points: List[MarketDataPoint] = []
            
            for _, row in df.iterrows():
                data_point = MarketDataPoint(
                    timestamp=row['timestamp'].to_pydatetime(),
                    open=float(row['open']),
                    high=float(row['high']),
                    low=float(row['low']),
                    close=float(row['close']),
                    volume=int(row['volume'])
                )
                data_points.append(data_point)
            
            return MarketDataResponse(
                asset=request.asset,
                period=request.period,
                data=data_points
            )
            
        except Exception as e:
            raise RuntimeError(f"Failed to fetch data from Yahoo Finance: {str(e)}")
