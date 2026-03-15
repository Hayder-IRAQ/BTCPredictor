"""
ملف الإعدادات المركزي
"""
import os
from dotenv import load_dotenv
load_dotenv()
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class APIKeys:
    """مفاتيح API"""
    NEWS_API: str = field(default_factory=lambda: os.getenv('NEWS_API_KEY', ''))
    CRYPTOCOMPARE: str = field(default_factory=lambda: os.getenv('CRYPTOCOMPARE_API_KEY', ''))
    TWITTER_BEARER: str = field(default_factory=lambda: os.getenv('TWITTER_BEARER_TOKEN', ''))
    REDDIT_CLIENT_ID: str = field(default_factory=lambda: os.getenv('REDDIT_CLIENT_ID', ''))
    REDDIT_SECRET: str = field(default_factory=lambda: os.getenv('REDDIT_SECRET', ''))
    FRED_API: str = field(default_factory=lambda: os.getenv('FRED_API_KEY', ''))


@dataclass
class ModelConfig:
    """إعدادات النموذج"""
    SEQUENCE_LENGTH: int = 60
    PREDICTION_DAYS: int = 7
    BATCH_SIZE: int = 32
    EPOCHS: int = 100
    LEARNING_RATE: float = 0.001


@dataclass
class DataConfig:
    """إعدادات البيانات"""
    PRICE_HISTORY_DAYS: int = 1095  # 3 سنوات
    NEWS_DAYS: int = 7
    TWEETS_COUNT: int = 500
    REDDIT_POSTS: int = 100


@dataclass
class WeightsConfig:
    """أوزان مصادر التحليل"""
    technical: float = 0.15
    sentiment_news: float = 0.12
    sentiment_twitter: float = 0.12
    sentiment_reddit: float = 0.08
    onchain: float = 0.13
    macro: float = 0.10
    derivatives: float = 0.10
    google_trends: float = 0.05
    deep_learning: float = 0.15

    def as_dict(self) -> Dict[str, float]:
        return {
            'technical': self.technical,
            'sentiment_news': self.sentiment_news,
            'sentiment_twitter': self.sentiment_twitter,
            'sentiment_reddit': self.sentiment_reddit,
            'onchain': self.onchain,
            'macro': self.macro,
            'derivatives': self.derivatives,
            'google_trends': self.google_trends,
            'deep_learning': self.deep_learning
        }


@dataclass
class Config:
    """الإعدادات الرئيسية"""
    api_keys: APIKeys = field(default_factory=APIKeys)
    model: ModelConfig = field(default_factory=ModelConfig)
    data: DataConfig = field(default_factory=DataConfig)
    weights: WeightsConfig = field(default_factory=WeightsConfig)


# إنشاء instance افتراضي
config = Config()