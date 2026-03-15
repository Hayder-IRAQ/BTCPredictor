"""
محلل المشاعر المتقدم
يدعم FinBERT + VADER + تحليل مخصص
"""
import numpy as np
from typing import List, Dict, Optional
from abc import ABC, abstractmethod


class BaseSentimentAnalyzer(ABC):
    """الفئة الأساسية لتحليل المشاعر"""

    @abstractmethod
    def analyze(self, texts: List[str]) -> Dict[str, float]:
        pass


class FinBERTAnalyzer(BaseSentimentAnalyzer):
    """محلل FinBERT للنصوص المالية"""

    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = None
        self._load_model()

    def _load_model(self):
        """تحميل النموذج"""
        try:
            import torch
            from transformers import AutoTokenizer, AutoModelForSequenceClassification

            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
            self.tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
            self.model = AutoModelForSequenceClassification.from_pretrained("ProsusAI/finbert")
            self.model.to(self.device)
            self.model.eval()

        except Exception as e:
            print(f"خطأ في تحميل FinBERT: {e}")

    def analyze(self, texts: List[str]) -> Dict[str, float]:
        """تحليل المشاعر"""
        if not self.model or not texts:
            return {'positive': 0, 'negative': 0, 'neutral': 0, 'score': 0}

        import torch

        scores = {'positive': 0, 'negative': 0, 'neutral': 0}
        valid_count = 0

        for text in texts:
            try:
                inputs = self.tokenizer(
                    text[:512],
                    return_tensors="pt",
                    truncation=True,
                    padding=True
                ).to(self.device)

                with torch.no_grad():
                    outputs = self.model(**inputs)
                    probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()[0]

                # FinBERT: 0=positive, 1=negative, 2=neutral
                scores['positive'] += probs[0]
                scores['negative'] += probs[1]
                scores['neutral'] += probs[2]
                valid_count += 1

            except Exception:
                continue

        if valid_count > 0:
            for key in scores:
                scores[key] /= valid_count

        scores['score'] = scores['positive'] - scores['negative']
        return scores


class VADERAnalyzer(BaseSentimentAnalyzer):
    """محلل VADER للنصوص العامة"""

    def __init__(self):
        self.analyzer = None
        self._load_analyzer()

    def _load_analyzer(self):
        """تحميل VADER"""
        try:
            import nltk
            nltk.download('vader_lexicon', quiet=True)
            from nltk.sentiment.vader import SentimentIntensityAnalyzer
            self.analyzer = SentimentIntensityAnalyzer()
        except Exception as e:
            print(f"خطأ في تحميل VADER: {e}")

    def analyze(self, texts: List[str]) -> Dict[str, float]:
        """تحليل المشاعر"""
        if not self.analyzer or not texts:
            return {'positive': 0, 'negative': 0, 'neutral': 0, 'compound': 0}

        scores = {'positive': 0, 'negative': 0, 'neutral': 0, 'compound': 0}

        for text in texts:
            try:
                result = self.analyzer.polarity_scores(text)
                scores['positive'] += result['pos']
                scores['negative'] += result['neg']
                scores['neutral'] += result['neu']
                scores['compound'] += result['compound']
            except Exception:
                continue

        n = len(texts) if texts else 1
        for key in scores:
            scores[key] /= n

        scores['score'] = scores['compound']
        return scores


class CryptoSentimentAnalyzer(BaseSentimentAnalyzer):
    """محلل مشاعر مخصص للعملات المشفرة"""

    def __init__(self):
        # كلمات مفتاحية للكريبتو
        self.bullish_words = {
            'moon': 2, 'bullish': 1.5, 'buy': 1, 'hodl': 1.5, 'pump': 1,
            'breakout': 1.5, 'ath': 2, 'accumulate': 1, 'long': 0.5,
            'rocket': 1.5, '🚀': 1.5, 'diamond': 1, 'gem': 1,
            'halving': 1, 'adoption': 1, 'institutional': 1
        }

        self.bearish_words = {
            'crash': -2, 'bearish': -1.5, 'sell': -1, 'dump': -1.5, 'scam': -2,
            'bubble': -1.5, 'dead': -1.5, 'rip': -1, 'fear': -1, 'panic': -1.5,
            'short': -0.5, 'correction': -0.5, 'pullback': -0.5,
            'regulation': -0.5, 'ban': -2, 'hack': -1.5
        }

    def analyze(self, texts: List[str]) -> Dict[str, float]:
        """تحليل المشاعر"""
        if not texts:
            return {'bullish_score': 0, 'bearish_score': 0, 'score': 0}

        total_bullish = 0
        total_bearish = 0

        for text in texts:
            text_lower = text.lower()

            for word, weight in self.bullish_words.items():
                if word in text_lower:
                    total_bullish += weight

            for word, weight in self.bearish_words.items():
                if word in text_lower:
                    total_bearish += abs(weight)

        n = len(texts)
        bullish_score = total_bullish / n
        bearish_score = total_bearish / n

        # تطبيع
        total = bullish_score + bearish_score
        if total > 0:
            score = (bullish_score - bearish_score) / total
        else:
            score = 0

        return {
            'bullish_score': bullish_score,
            'bearish_score': bearish_score,
            'score': score
        }


class SentimentEngine:
    """محرك المشاعر المجمع"""

    def __init__(self):
        self.finbert = FinBERTAnalyzer()
        self.vader = VADERAnalyzer()
        self.crypto = CryptoSentimentAnalyzer()

    def analyze_news(self, articles: List[Dict]) -> Dict[str, float]:
        """تحليل مشاعر الأخبار"""
        texts = []
        for article in articles:
            title = article.get('title', '')
            desc = article.get('description', '') or ''
            texts.append(f"{title} {desc}")

        if not texts:
            return {'news_sentiment': 0}

        finbert_result = self.finbert.analyze(texts)

        return {
            'news_sentiment': finbert_result['score'],
            'news_positive': finbert_result['positive'],
            'news_negative': finbert_result['negative']
        }

    def analyze_twitter(self, tweets: List[Dict]) -> Dict[str, float]:
        """تحليل مشاعر Twitter"""
        texts = [t.get('text', '') for t in tweets]
        weights = [t.get('influence_score', 1) for t in tweets]

        if not texts:
            return {'twitter_sentiment': 0}

        # تحليل VADER (أفضل للنصوص القصيرة)
        vader_result = self.vader.analyze(texts)
        crypto_result = self.crypto.analyze(texts)

        # وزن بالتأثير
        weighted_score = 0
        total_weight = sum(weights)

        if total_weight > 0:
            for text, weight in zip(texts, weights):
                text_score = self.vader.analyze([text])['compound']
                weighted_score += text_score * weight
            weighted_score /= total_weight

        return {
            'twitter_sentiment': (vader_result['compound'] + crypto_result['score'] + weighted_score) / 3,
            'twitter_bullish': crypto_result['bullish_score'],
            'twitter_bearish': crypto_result['bearish_score']
        }

    def analyze_reddit(self, posts: List[Dict]) -> Dict[str, float]:
        """تحليل مشاعر Reddit"""
        texts = []
        weights = []

        for post in posts:
            text = f"{post.get('title', '')} {post.get('selftext', '')}"
            texts.append(text)
            weights.append(post.get('engagement_score', 1))

        if not texts:
            return {'reddit_sentiment': 0}

        vader_result = self.vader.analyze(texts)
        crypto_result = self.crypto.analyze(texts)

        # وزن بالتفاعل
        weighted_score = 0
        total_weight = sum(weights)

        if total_weight > 0:
            for text, weight in zip(texts, weights):
                text_score = self.vader.analyze([text])['compound']
                weighted_score += text_score * weight
            weighted_score /= total_weight

        return {
            'reddit_sentiment': (vader_result['compound'] + crypto_result['score'] + weighted_score) / 3,
            'reddit_bullish': crypto_result['bullish_score'],
            'reddit_bearish': crypto_result['bearish_score']
        }