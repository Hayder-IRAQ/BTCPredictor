"""
مجمع بيانات Google Trends
"""
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Optional
import time


class GoogleTrendsCollector:
    """جمع بيانات اتجاهات البحث"""

    def __init__(self):
        self.pytrends = None
        self._init_pytrends()

        # كلمات البحث المستهدفة
        self.keywords = {
            'primary': ['bitcoin', 'BTC'],
            'buy_intent': ['buy bitcoin', 'bitcoin price'],
            'fear_indicators': ['bitcoin crash', 'bitcoin dead'],
            'adoption': ['bitcoin wallet', 'bitcoin exchange']
        }

    def _init_pytrends(self):
        """تهيئة pytrends"""
        try:
            from pytrends.request import TrendReq
            self.pytrends = TrendReq(hl='en-US', tz=360)
        except ImportError:
            print("يرجى تثبيت pytrends: pip install pytrends")
        except Exception as e:
            print(f"خطأ في تهيئة pytrends: {e}")

    def collect(self, timeframe: str = 'today 3-m') -> Dict[str, pd.DataFrame]:
        """جلب بيانات الاتجاهات"""
        if not self.pytrends:
            return {}

        results = {}

        for category, keywords in self.keywords.items():
            try:
                self.pytrends.build_payload(
                    keywords,
                    cat=0,
                    timeframe=timeframe,
                    geo='',
                    gprop=''
                )

                # بيانات الاهتمام عبر الوقت
                interest_over_time = self.pytrends.interest_over_time()
                if not interest_over_time.empty:
                    results[category] = interest_over_time

                # تأخير لتجنب حظر API
                time.sleep(1)

            except Exception as e:
                print(f"خطأ في جلب {category}: {e}")

        return results

    def get_related_queries(self, keyword: str = 'bitcoin') -> Dict:
        """جلب الاستعلامات المرتبطة"""
        if not self.pytrends:
            return {}

        try:
            self.pytrends.build_payload([keyword], timeframe='today 1-m')
            return self.pytrends.related_queries()
        except Exception as e:
            print(f"خطأ في الاستعلامات المرتبطة: {e}")
            return {}

    def analyze_trends(self, data: Dict[str, pd.DataFrame]) -> Dict[str, float]:
        """تحليل الاتجاهات"""
        analysis = {
            'overall_interest': 0,
            'buy_intent_score': 0,
            'fear_score': 0,
            'adoption_score': 0,
            'momentum': 0,
            'signal': 0
        }

        if not data:
            return analysis

        try:
            # الاهتمام العام
            if 'primary' in data and not data['primary'].empty:
                df = data['primary']
                recent = df.iloc[-7:].mean().mean()  # متوسط آخر 7 أيام
                overall = df.mean().mean()
                analysis['overall_interest'] = recent / 100
                analysis['momentum'] = (recent - overall) / overall if overall > 0 else 0

            # نية الشراء
            if 'buy_intent' in data and not data['buy_intent'].empty:
                analysis['buy_intent_score'] = data['buy_intent'].iloc[-7:].mean().mean() / 100

            # مؤشرات الخوف
            if 'fear_indicators' in data and not data['fear_indicators'].empty:
                analysis['fear_score'] = data['fear_indicators'].iloc[-7:].mean().mean() / 100

            # التبني
            if 'adoption' in data and not data['adoption'].empty:
                analysis['adoption_score'] = data['adoption'].iloc[-7:].mean().mean() / 100

            # حساب الإشارة النهائية
            # اهتمام مرتفع + نية شراء = إيجابي
            # خوف مرتفع = سلبي (لكن قد يكون فرصة شراء)
            analysis['signal'] = (
                    analysis['buy_intent_score'] * 0.4 +
                    analysis['adoption_score'] * 0.3 +
                    analysis['momentum'] * 0.2 -
                    analysis['fear_score'] * 0.1
            )

            # تطبيع الإشارة بين -1 و 1
            analysis['signal'] = max(-1, min(1, analysis['signal'] * 2 - 0.5))

        except Exception as e:
            print(f"خطأ في تحليل الاتجاهات: {e}")

        return analysis