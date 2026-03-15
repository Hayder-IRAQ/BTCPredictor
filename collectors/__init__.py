"""
مجمعات البيانات
"""
from .base_collectors import (
    PriceCollector,
    NewsCollector,
    OnChainCollector,
    FearGreedCollector
)
from .twitter_collector import TwitterCollector
from .reddit_collector import RedditCollector
from .trends_collector import GoogleTrendsCollector
from .macro_collector import MacroCollector
from .derivatives_collector import DerivativesCollector

__all__ = [
    'PriceCollector',
    'NewsCollector',
    'OnChainCollector',
    'FearGreedCollector',
    'TwitterCollector',
    'RedditCollector',
    'GoogleTrendsCollector',
    'MacroCollector',
    'DerivativesCollector'
]