"""
طبقة جمع البيانات - المجمعات الأساسية
"""
import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
import yfinance as yf


class BaseCollector(ABC):
    """الفئة الأساسية لجمع البيانات"""

    @abstractmethod
    def collect(self) -> Any:
        pass

    def _safe_request(self, url: str, params: dict = None, headers: dict = None) -> Optional[dict]:
        """طلب HTTP آمن"""
        try:
            response = requests.get(url, params=params, headers=headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"خطأ في الطلب: {e}")
            return None


class PriceCollector(BaseCollector):
    """جمع بيانات السعر"""

    def __init__(self, days: int = 1095):
        self.days = days

    def collect(self) -> pd.DataFrame:
        """جلب بيانات السعر التاريخية"""
        try:
            btc = yf.Ticker("BTC-USD")
            df = btc.history(period=f"{self.days}d")
            df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
            df.columns = ['open', 'high', 'low', 'close', 'volume']
            df.index = pd.to_datetime(df.index).tz_localize(None)
            return df
        except Exception as e:
            print(f"خطأ في جلب بيانات السعر: {e}")
            return pd.DataFrame()


class NewsCollector(BaseCollector):
    """جمع الأخبار المالية"""

    def __init__(self, api_key: str, days: int = 7):
        self.api_key = api_key
        self.days = days

    def collect(self, query: str = "bitcoin OR cryptocurrency OR BTC") -> List[Dict]:
        """جلب الأخبار"""
        if not self.api_key:
            return []

        try:
            from newsapi import NewsApiClient
            newsapi = NewsApiClient(api_key=self.api_key)

            from_date = (datetime.now() - timedelta(days=self.days)).strftime('%Y-%m-%d')
            articles = newsapi.get_everything(
                q=query,
                from_param=from_date,
                language='en',
                sort_by='relevancy',
                page_size=100
            )
            return articles.get('articles', [])
        except Exception as e:
            print(f"خطأ في جلب الأخبار: {e}")
            return []


class OnChainCollector(BaseCollector):
    """جمع بيانات السلسلة"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://min-api.cryptocompare.com/data"

    def collect(self) -> pd.DataFrame:
        """جلب بيانات السلسلة"""
        data = self._safe_request(
            f"{self.base_url}/blockchain/histo/day",
            params={'fsym': 'BTC', 'limit': 365, 'cbe3a57a962eed81cbcc3183d1d42b89e0936d357a63d0df472549489697dd89': self.api_key}
        )

        if data and data.get('Response') == 'Success':
            df = pd.DataFrame(data['Data']['Data'])
            df['time'] = pd.to_datetime(df['time'], unit='s')
            df.set_index('time', inplace=True)
            return df
        return pd.DataFrame()


class FearGreedCollector(BaseCollector):
    """جمع مؤشر الخوف والطمع"""

    def collect(self) -> pd.DataFrame:
        """جلب المؤشر"""
        data = self._safe_request("https://api.alternative.me/fng/?limit=365")

        if data:
            df = pd.DataFrame(data['data'])
            df['timestamp'] = pd.to_datetime(df['timestamp'].astype(int), unit='s')
            df['value'] = df['value'].astype(int)
            df.set_index('timestamp', inplace=True)
            return df
        return pd.DataFrame()