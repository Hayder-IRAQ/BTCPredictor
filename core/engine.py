"""
المحرك الرئيسي - طبقة المنطق
يجمع كل المكونات ويحسب التنبؤ النهائي
"""
import numpy as np
from datetime import datetime
from typing import Dict, Optional
from dataclasses import dataclass

from config import Config, config
from collectors import (
    PriceCollector, NewsCollector, OnChainCollector, FearGreedCollector,
    TwitterCollector, RedditCollector, GoogleTrendsCollector,
    MacroCollector, DerivativesCollector
)
from analyzers import SentimentEngine, TechnicalAnalyzer, OnChainAnalyzer
from models import DeepLearningEngine


@dataclass
class PredictionResult:
    """نتيجة التنبؤ"""
    current_price: float
    predicted_price: float
    price_change_pct: float

    signals: Dict[str, float]
    final_signal: float
    confidence: float
    recommendation: str

    details: Dict
    timestamp: str


class PredictionEngine:
    """محرك التنبؤ الرئيسي"""

    def __init__(self, config: Config = config):
        self.config = config

        # المجمعات
        self.price_collector = PriceCollector(config.data.PRICE_HISTORY_DAYS)
        self.news_collector = NewsCollector(config.api_keys.NEWS_API, config.data.NEWS_DAYS)
        self.onchain_collector = OnChainCollector(config.api_keys.CRYPTOCOMPARE)
        self.fear_greed_collector = FearGreedCollector()
        self.twitter_collector = TwitterCollector(config.api_keys.TWITTER_BEARER)
        self.reddit_collector = RedditCollector(config.api_keys.REDDIT_CLIENT_ID, config.api_keys.REDDIT_SECRET)
        self.trends_collector = GoogleTrendsCollector()
        self.macro_collector = MacroCollector(config.api_keys.FRED_API)
        self.derivatives_collector = DerivativesCollector()

        # المحللات
        self.sentiment_engine = SentimentEngine()
        self.technical_analyzer = TechnicalAnalyzer()
        self.onchain_analyzer = OnChainAnalyzer()

        # نموذج التعلم العميق
        self.dl_engine = DeepLearningEngine(
            sequence_length=config.model.SEQUENCE_LENGTH,
            epochs=config.model.EPOCHS,
            batch_size=config.model.BATCH_SIZE
        )

        # نتائج وسيطة
        self._results_cache = {}

    def collect_all_data(self) -> Dict:
        """جمع جميع البيانات"""
        data = {}

        print("جمع بيانات السعر...")
        data['price'] = self.price_collector.collect()

        print("جمع الأخبار...")
        data['news'] = self.news_collector.collect()

        print("جمع بيانات السلسلة...")
        data['onchain'] = self.onchain_collector.collect()

        print("جمع مؤشر الخوف والطمع...")
        data['fear_greed'] = self.fear_greed_collector.collect()

        print("جمع تغريدات Twitter...")
        data['twitter'] = self.twitter_collector.collect()

        print("جمع منشورات Reddit...")
        data['reddit'] = self.reddit_collector.collect()

        print("جمع Google Trends...")
        data['trends'] = self.trends_collector.collect()

        print("جمع البيانات الاقتصادية...")
        data['macro_fred'] = self.macro_collector.collect_fred_data()
        data['macro_market'] = self.macro_collector.collect_market_data()

        print("جمع بيانات المشتقات...")
        data['derivatives'] = self.derivatives_collector.collect_all()

        return data

    def analyze_all(self, data: Dict) -> Dict[str, float]:
        """تحليل جميع البيانات"""
        signals = {}
        details = {}

        # 1. التحليل الفني
        print("التحليل الفني...")
        if not data['price'].empty:
            df_technical = self.technical_analyzer.calculate_indicators(data['price'])
            tech_result = self.technical_analyzer.get_signals(df_technical)
            signals['technical'] = tech_result['technical_signal']
            details['technical'] = tech_result
            self._results_cache['df_technical'] = df_technical
        else:
            signals['technical'] = 0

        # 2. تحليل مشاعر الأخبار
        print("تحليل مشاعر الأخبار...")
        if data['news']:
            news_sentiment = self.sentiment_engine.analyze_news(data['news'])
            signals['sentiment_news'] = news_sentiment['news_sentiment']
            details['news_sentiment'] = news_sentiment
        else:
            signals['sentiment_news'] = 0

        # 3. تحليل Twitter
        print("تحليل مشاعر Twitter...")
        if data['twitter']:
            twitter_sentiment = self.sentiment_engine.analyze_twitter(data['twitter'])
            signals['sentiment_twitter'] = twitter_sentiment['twitter_sentiment']
            details['twitter_sentiment'] = twitter_sentiment
        else:
            signals['sentiment_twitter'] = 0

        # 4. تحليل Reddit
        print("تحليل مشاعر Reddit...")
        if data['reddit']:
            reddit_sentiment = self.sentiment_engine.analyze_reddit(data['reddit'])
            signals['sentiment_reddit'] = reddit_sentiment['reddit_sentiment']
            details['reddit_sentiment'] = reddit_sentiment
        else:
            signals['sentiment_reddit'] = 0

        # 5. تحليل السلسلة
        print("تحليل بيانات السلسلة...")
        onchain_result = self.onchain_analyzer.analyze(data['onchain'], data['price'])
        signals['onchain'] = onchain_result['onchain_signal']
        details['onchain'] = onchain_result

        # 6. تحليل الاقتصاد الكلي
        print("تحليل الاقتصاد الكلي...")
        macro_result = self.macro_collector.analyze_macro(data['macro_fred'], data['macro_market'])
        signals['macro'] = macro_result['macro_signal']
        details['macro'] = macro_result

        # 7. تحليل المشتقات
        print("تحليل المشتقات...")
        derivatives_result = self.derivatives_collector.analyze_derivatives(data['derivatives'])
        signals['derivatives'] = derivatives_result['derivatives_signal']
        details['derivatives'] = derivatives_result

        # 8. Google Trends
        print("تحليل Google Trends...")
        trends_result = self.trends_collector.analyze_trends(data['trends'])
        signals['google_trends'] = trends_result['signal']
        details['trends'] = trends_result

        # 9. مؤشر الخوف والطمع
        if not data['fear_greed'].empty:
            fng_value = data['fear_greed']['value'].iloc[0]
            signals['fear_greed'] = (fng_value - 50) / 50  # تحويل 0-100 إلى -1 إلى 1
            details['fear_greed'] = {
                'value': fng_value,
                'classification': data['fear_greed']['value_classification'].iloc[0] if 'value_classification' in data[
                    'fear_greed'].columns else ''
            }
        else:
            signals['fear_greed'] = 0

        return signals, details

    def train_and_predict(self, df_technical) -> Dict:
        """تدريب النموذج والتنبؤ"""
        print("تدريب نموذج التعلم العميق...")

        try:
            self.dl_engine.train(df_technical)
            prediction = self.dl_engine.predict(df_technical)
            return prediction
        except Exception as e:
            print(f"خطأ في التعلم العميق: {e}")
            return {
                'predicted_price': df_technical['close'].iloc[-1],
                'price_change_pct': 0,
                'dl_signal': 0,
                'predicted_direction': 'neutral',
                'direction_confidence': 0
            }

    def calculate_final_signal(self, signals: Dict[str, float]) -> tuple:
        """حساب الإشارة النهائية"""
        weights = self.config.weights.as_dict()

        final_signal = 0
        total_weight = 0

        for name, weight in weights.items():
            if name in signals and signals[name] != 0:
                final_signal += signals[name] * weight
                total_weight += weight

        if total_weight > 0:
            final_signal /= total_weight

        # حساب الثقة
        signal_strengths = [abs(s) for s in signals.values() if s != 0]
        agreement = np.std(list(signals.values())) if len(signals) > 1 else 1
        confidence = (1 - agreement) * 100 * (len(signal_strengths) / len(signals))

        return final_signal, confidence

    def get_recommendation(self, final_signal: float) -> str:
        """تحديد التوصية"""
        if final_signal > 0.3:
            return "شراء قوي 🟢🟢"
        elif final_signal > 0.1:
            return "شراء 🟢"
        elif final_signal > -0.1:
            return "انتظار 🟡"
        elif final_signal > -0.3:
            return "بيع 🔴"
        else:
            return "بيع قوي 🔴🔴"

    def run(self) -> PredictionResult:
        """تشغيل التنبؤ الكامل"""
        print("=" * 60)
        print("نظام التنبؤ بسعر البيتكوين v2.0")
        print("=" * 60)

        # جمع البيانات
        data = self.collect_all_data()

        if data['price'].empty:
            raise ValueError("فشل في جلب بيانات السعر")

        current_price = data['price']['close'].iloc[-1]

        # التحليل
        signals, details = self.analyze_all(data)

        # التعلم العميق
        df_technical = self._results_cache.get('df_technical')
        if df_technical is not None and not df_technical.empty:
            dl_result = self.train_and_predict(df_technical)
            signals['deep_learning'] = dl_result['dl_signal']
            details['deep_learning'] = dl_result
            predicted_price = dl_result['predicted_price']
        else:
            signals['deep_learning'] = 0
            predicted_price = current_price

        # الحساب النهائي
        final_signal, confidence = self.calculate_final_signal(signals)
        recommendation = self.get_recommendation(final_signal)

        price_change_pct = (predicted_price - current_price) / current_price * 100

        result = PredictionResult(
            current_price=current_price,
            predicted_price=predicted_price,
            price_change_pct=price_change_pct,
            signals=signals,
            final_signal=final_signal,
            confidence=confidence,
            recommendation=recommendation,
            details=details,
            timestamp=datetime.now().isoformat()
        )

        return result