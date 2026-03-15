"""
مجمع بيانات الاقتصاد الكلي
Fed, التضخم, أسعار الفائدة, DXY
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Optional
import requests
import yfinance as yf


class MacroCollector:
    """جمع بيانات الاقتصاد الكلي"""

    def __init__(self, fred_api_key: str = "79d75f596a23eb52508d57a631ed16b1"):
        self.fred_api_key = fred_api_key
        self.fred_base_url = "https://api.stlouisfed.org/fred/series/observations"

        # سلاسل FRED المهمة
        self.fred_series = {
            'federal_funds_rate': 'FEDFUNDS',  # سعر الفائدة
            'inflation_cpi': 'CPIAUCSL',  # مؤشر أسعار المستهلك
            'inflation_expectation': 'T10YIE',  # توقعات التضخم
            'm2_money_supply': 'M2SL',  # المعروض النقدي M2
            'treasury_10y': 'DGS10',  # عائد السندات 10 سنوات
            'treasury_2y': 'DGS2',  # عائد السندات 2 سنة
            'unemployment': 'UNRATE',  # معدل البطالة
            'gdp_growth': 'A191RL1Q225SBEA',  # نمو GDP
        }

        # أصول للمقارنة
        self.comparison_assets = {
            'gold': 'GC=F',
            'sp500': '^GSPC',
            'dxy': 'DX-Y.NYB',  # مؤشر الدولار
            'nasdaq': '^IXIC',
            'vix': '^VIX',  # مؤشر التقلب
        }

    def collect_fred_data(self) -> Dict[str, pd.DataFrame]:
        """جلب بيانات من FRED"""
        if not self.fred_api_key:
            print("مفتاح FRED غير متوفر")
            return {}

        results = {}
        start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

        for name, series_id in self.fred_series.items():
            try:
                params = {
                    'series_id': series_id,
                    'api_key': self.fred_api_key,
                    'file_type': 'json',
                    'observation_start': start_date
                }

                response = requests.get(self.fred_base_url, params=params)

                if response.status_code == 200:
                    data = response.json()
                    observations = data.get('observations', [])

                    if observations:
                        df = pd.DataFrame(observations)
                        df['date'] = pd.to_datetime(df['date'])
                        df['value'] = pd.to_numeric(df['value'], errors='coerce')
                        df.set_index('date', inplace=True)
                        df = df[['value']].dropna()
                        df.columns = [name]
                        results[name] = df

            except Exception as e:
                print(f"خطأ في جلب {name}: {e}")

        return results

    def collect_market_data(self) -> Dict[str, pd.DataFrame]:
        """جلب بيانات الأسواق المقارنة"""
        results = {}

        for name, ticker in self.comparison_assets.items():
            try:
                asset = yf.Ticker(ticker)
                df = asset.history(period="1y")

                if not df.empty:
                    df = df[['Close']].copy()
                    df.columns = [name]
                    df.index = df.index.tz_localize(None)
                    results[name] = df

            except Exception as e:
                print(f"خطأ في جلب {name}: {e}")

        return results

    def analyze_macro(self, fred_data: Dict, market_data: Dict) -> Dict[str, float]:
        """تحليل البيانات الاقتصادية"""
        analysis = {
            'rate_environment': 0,  # بيئة أسعار الفائدة
            'inflation_pressure': 0,  # ضغط التضخم
            'liquidity_score': 0,  # السيولة
            'risk_appetite': 0,  # شهية المخاطرة
            'dollar_strength': 0,  # قوة الدولار
            'correlation_gold': 0,  # ارتباط مع الذهب
            'macro_signal': 0  # الإشارة النهائية
        }

        try:
            # تحليل أسعار الفائدة
            if 'federal_funds_rate' in fred_data:
                rate_df = fred_data['federal_funds_rate']
                if len(rate_df) > 1:
                    rate_change = rate_df.iloc[-1].values[0] - rate_df.iloc[-30].values[0] if len(rate_df) > 30 else 0
                    # أسعار فائدة مرتفعة/مرتفعة = سلبي للبيتكوين
                    analysis['rate_environment'] = -rate_change / 5  # تطبيع

            # تحليل التضخم
            if 'inflation_cpi' in fred_data:
                cpi_df = fred_data['inflation_cpi']
                if len(cpi_df) > 12:
                    yoy_change = (cpi_df.iloc[-1].values[0] / cpi_df.iloc[-12].values[0] - 1) * 100
                    # تضخم مرتفع = إيجابي للبيتكوين كتحوط
                    analysis['inflation_pressure'] = min(yoy_change / 10, 1)

            # تحليل M2
            if 'm2_money_supply' in fred_data:
                m2_df = fred_data['m2_money_supply']
                if len(m2_df) > 1:
                    m2_growth = m2_df.pct_change(periods=30).iloc[-1].values[0] if len(m2_df) > 30 else 0
                    # نمو M2 = إيجابي للبيتكوين
                    analysis['liquidity_score'] = m2_growth * 10

            # تحليل VIX
            if 'vix' in market_data:
                vix_df = market_data['vix']
                if not vix_df.empty:
                    vix_level = vix_df.iloc[-1].values[0]
                    # VIX منخفض = شهية مخاطرة عالية = إيجابي
                    analysis['risk_appetite'] = (30 - vix_level) / 30

            # تحليل الدولار
            if 'dxy' in market_data:
                dxy_df = market_data['dxy']
                if len(dxy_df) > 30:
                    dxy_change = dxy_df.pct_change(periods=30).iloc[-1].values[0]
                    # دولار قوي = سلبي للبيتكوين
                    analysis['dollar_strength'] = -dxy_change * 10

            # حساب الإشارة النهائية
            analysis['macro_signal'] = (
                    analysis['rate_environment'] * 0.25 +
                    analysis['inflation_pressure'] * 0.25 +
                    analysis['liquidity_score'] * 0.20 +
                    analysis['risk_appetite'] * 0.15 +
                    analysis['dollar_strength'] * 0.15
            )

            # تطبيع بين -1 و 1
            analysis['macro_signal'] = max(-1, min(1, analysis['macro_signal']))

        except Exception as e:
            print(f"خطأ في تحليل الاقتصاد الكلي: {e}")

        return analysis

    def get_fed_calendar(self) -> Dict:
        """الحصول على تواريخ اجتماعات Fed القادمة"""
        # هذه مواعيد ثابتة تقريباً لعام 2024-2025
        # في التطبيق الفعلي يجب جلبها من مصدر موثوق
        return {
            'next_meeting': 'Check FOMC calendar',
            'note': 'High volatility expected around FOMC meetings'
        }