"""
مجمع بيانات المشتقات
Futures, Options, Funding Rates, Open Interest
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Optional, List
import requests


class DerivativesCollector:
    """جمع بيانات المشتقات"""

    def __init__(self):
        # نقاط نهاية APIs
        self.coinglass_url = "https://open-api.coinglass.com/public/v2"
        self.binance_url = "https://fapi.binance.com/fapi/v1"
        self.deribit_url = "https://www.deribit.com/api/v2/public"

    def collect_funding_rates(self) -> Dict[str, float]:
        """جلب معدلات التمويل"""
        funding_rates = {}

        # Binance Funding Rate
        try:
            response = requests.get(
                f"{self.binance_url}/fundingRate",
                params={'symbol': 'BTCUSDT', 'limit': 100}
            )

            if response.status_code == 200:
                data = response.json()
                if data:
                    rates = [float(d['fundingRate']) for d in data]
                    funding_rates['binance_current'] = rates[-1] if rates else 0
                    funding_rates['binance_avg_24h'] = np.mean(rates[-3:]) if len(rates) >= 3 else rates[-1]
                    funding_rates['binance_avg_7d'] = np.mean(rates[-21:]) if len(rates) >= 21 else np.mean(rates)

        except Exception as e:
            print(f"خطأ في جلب funding rate: {e}")

        return funding_rates

    def collect_open_interest(self) -> Dict[str, float]:
        """جلب Open Interest"""
        oi_data = {}

        try:
            response = requests.get(
                f"{self.binance_url}/openInterest",
                params={'symbol': 'BTCUSDT'}
            )

            if response.status_code == 200:
                data = response.json()
                oi_data['binance_oi'] = float(data.get('openInterest', 0))

            # Open Interest التاريخي
            response = requests.get(
                f"{self.binance_url}/openInterestHist",
                params={'symbol': 'BTCUSDT', 'period': '1d', 'limit': 30}
            )

            if response.status_code == 200:
                data = response.json()
                if data:
                    oi_values = [float(d['sumOpenInterest']) for d in data]
                    oi_data['oi_change_24h'] = (oi_values[-1] / oi_values[-2] - 1) if len(oi_values) >= 2 else 0
                    oi_data['oi_change_7d'] = (oi_values[-1] / oi_values[-7] - 1) if len(oi_values) >= 7 else 0

        except Exception as e:
            print(f"خطأ في جلب OI: {e}")

        return oi_data

    def collect_long_short_ratio(self) -> Dict[str, float]:
        """جلب نسبة Long/Short"""
        ls_data = {}

        try:
            # نسبة الحسابات
            response = requests.get(
                f"{self.binance_url}/globalLongShortAccountRatio",
                params={'symbol': 'BTCUSDT', 'period': '1h', 'limit': 24}
            )

            if response.status_code == 200:
                data = response.json()
                if data:
                    ls_data['long_ratio'] = float(data[-1].get('longAccount', 0.5))
                    ls_data['short_ratio'] = float(data[-1].get('shortAccount', 0.5))
                    ls_data['long_short_ratio'] = ls_data['long_ratio'] / ls_data['short_ratio'] if ls_data[
                                                                                                        'short_ratio'] > 0 else 1

            # نسبة Top Traders
            response = requests.get(
                f"{self.binance_url}/topLongShortAccountRatio",
                params={'symbol': 'BTCUSDT', 'period': '1h', 'limit': 24}
            )

            if response.status_code == 200:
                data = response.json()
                if data:
                    ls_data['top_traders_long'] = float(data[-1].get('longAccount', 0.5))
                    ls_data['top_traders_short'] = float(data[-1].get('shortAccount', 0.5))

        except Exception as e:
            print(f"خطأ في جلب L/S ratio: {e}")

        return ls_data

    def collect_liquidations(self) -> Dict[str, float]:
        """جلب بيانات التصفيات"""
        liquidations = {}

        try:
            # Binance لا توفر API عام للتصفيات
            # يمكن استخدام Coinglass أو مصادر أخرى
            response = requests.get(
                f"{self.binance_url}/forceOrders",
                params={'symbol': 'BTCUSDT', 'limit': 100}
            )

            if response.status_code == 200:
                data = response.json()
                if data:
                    long_liqs = sum(float(d['origQty']) * float(d['price'])
                                    for d in data if d.get('side') == 'SELL')
                    short_liqs = sum(float(d['origQty']) * float(d['price'])
                                     for d in data if d.get('side') == 'BUY')

                    liquidations['long_liquidations'] = long_liqs
                    liquidations['short_liquidations'] = short_liqs
                    liquidations['liquidation_ratio'] = long_liqs / short_liqs if short_liqs > 0 else 1

        except Exception as e:
            print(f"خطأ في جلب التصفيات: {e}")

        return liquidations

    def collect_options_data(self) -> Dict[str, float]:
        """جلب بيانات الخيارات من Deribit"""
        options_data = {}

        try:
            # Implied Volatility
            response = requests.get(
                f"{self.deribit_url}/get_historical_volatility",
                params={'currency': 'BTC'}
            )

            if response.status_code == 200:
                data = response.json()
                if 'result' in data:
                    options_data['historical_volatility'] = data['result'][-1][1] if data['result'] else 0

            # Put/Call Ratio - يحتاج حساب من بيانات الخيارات
            response = requests.get(
                f"{self.deribit_url}/get_book_summary_by_currency",
                params={'currency': 'BTC', 'kind': 'option'}
            )

            if response.status_code == 200:
                data = response.json()
                if 'result' in data:
                    puts = sum(1 for opt in data['result'] if 'P' in opt.get('instrument_name', ''))
                    calls = sum(1 for opt in data['result'] if 'C' in opt.get('instrument_name', ''))
                    options_data['put_call_ratio'] = puts / calls if calls > 0 else 1

        except Exception as e:
            print(f"خطأ في جلب بيانات الخيارات: {e}")

        return options_data

    def collect_all(self) -> Dict:
        """جمع جميع بيانات المشتقات"""
        return {
            'funding_rates': self.collect_funding_rates(),
            'open_interest': self.collect_open_interest(),
            'long_short_ratio': self.collect_long_short_ratio(),
            'liquidations': self.collect_liquidations(),
            'options': self.collect_options_data()
        }

    def analyze_derivatives(self, data: Dict) -> Dict[str, float]:
        """تحليل بيانات المشتقات"""
        analysis = {
            'funding_signal': 0,
            'oi_signal': 0,
            'sentiment_signal': 0,
            'volatility_signal': 0,
            'derivatives_signal': 0
        }

        try:
            # تحليل Funding Rate
            funding = data.get('funding_rates', {})
            if funding:
                rate = funding.get('binance_current', 0)
                # Funding سالب = shorts تدفع longs = إيجابي
                # Funding موجب جداً = سوق محموم = حذر
                if rate < -0.001:
                    analysis['funding_signal'] = 0.5
                elif rate > 0.001:
                    analysis['funding_signal'] = -0.5
                else:
                    analysis['funding_signal'] = 0

            # تحليل OI
            oi = data.get('open_interest', {})
            if oi:
                oi_change = oi.get('oi_change_24h', 0)
                # زيادة OI مع ارتفاع السعر = صعودي
                analysis['oi_signal'] = min(1, max(-1, oi_change * 10))

            # تحليل Long/Short
            ls = data.get('long_short_ratio', {})
            if ls:
                ratio = ls.get('long_short_ratio', 1)
                # نسبة shorts عالية = فرصة شراء (short squeeze)
                if ratio < 0.9:
                    analysis['sentiment_signal'] = 0.3
                elif ratio > 1.5:
                    analysis['sentiment_signal'] = -0.3

            # تحليل الخيارات
            options = data.get('options', {})
            if options:
                pcr = options.get('put_call_ratio', 1)
                # Put/Call ratio عالي = خوف = فرصة شراء
                if pcr > 1.2:
                    analysis['volatility_signal'] = 0.3
                elif pcr < 0.7:
                    analysis['volatility_signal'] = -0.3

            # الإشارة النهائية
            analysis['derivatives_signal'] = (
                    analysis['funding_signal'] * 0.3 +
                    analysis['oi_signal'] * 0.25 +
                    analysis['sentiment_signal'] * 0.25 +
                    analysis['volatility_signal'] * 0.2
            )

        except Exception as e:
            print(f"خطأ في تحليل المشتقات: {e}")

        return analysis