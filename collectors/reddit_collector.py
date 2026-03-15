"""
مجمع بيانات Reddit
"""
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
import requests


class RedditCollector:
    """جمع منشورات Reddit المتعلقة بالبيتكوين"""

    def __init__(self, client_id: str = "", client_secret: str = ""):
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        self.base_url = "https://oauth.reddit.com"

        # subreddits المستهدفة
        self.subreddits = [
            "Bitcoin", "CryptoCurrency", "BitcoinMarkets",
            "btc", "CryptoMarkets", "SatoshiStreetBets"
        ]

    def _authenticate(self) -> bool:
        """المصادقة مع Reddit API"""
        if not self.client_id or not self.client_secret:
            return False

        try:
            auth = requests.auth.HTTPBasicAuth(self.client_id, self.client_secret)
            data = {
                "grant_type": "client_credentials"
            }
            headers = {"User-Agent": "BTC-Predictor/1.0"}

            response = requests.post(
                "https://www.reddit.com/api/v1/access_token",
                auth=auth,
                data=data,
                headers=headers
            )

            if response.status_code == 200:
                self.access_token = response.json().get('access_token')
                return True
            return False

        except Exception as e:
            print(f"خطأ في مصادقة Reddit: {e}")
            return False

    def collect(self, limit: int = 100) -> List[Dict]:
        """جلب المنشورات من جميع subreddits"""
        # محاولة استخدام API مع المصادقة
        if self.client_id and self._authenticate():
            return self._collect_with_auth(limit)

        # استخدام API العام
        return self._collect_public(limit)

    def _collect_with_auth(self, limit: int) -> List[Dict]:
        """جلب المنشورات باستخدام OAuth"""
        all_posts = []
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "User-Agent": "BTC-Predictor/1.0"
        }

        for subreddit in self.subreddits:
            try:
                response = requests.get(
                    f"{self.base_url}/r/{subreddit}/hot",
                    headers=headers,
                    params={"limit": min(limit // len(self.subreddits), 25)}
                )

                if response.status_code == 200:
                    data = response.json()
                    posts = self._process_posts(data, subreddit)
                    all_posts.extend(posts)

            except Exception as e:
                print(f"خطأ في جلب r/{subreddit}: {e}")

        return all_posts

    def _collect_public(self, limit: int) -> List[Dict]:
        """جلب المنشورات من API العام"""
        all_posts = []
        headers = {"User-Agent": "BTC-Predictor/1.0"}

        for subreddit in self.subreddits:
            try:
                response = requests.get(
                    f"https://www.reddit.com/r/{subreddit}/hot.json",
                    headers=headers,
                    params={"limit": min(limit // len(self.subreddits), 25)}
                )

                if response.status_code == 200:
                    data = response.json()
                    posts = self._process_posts(data, subreddit)
                    all_posts.extend(posts)

            except Exception as e:
                print(f"خطأ في جلب r/{subreddit}: {e}")

        return all_posts

    def _process_posts(self, data: dict, subreddit: str) -> List[Dict]:
        """معالجة بيانات المنشورات"""
        posts = []

        children = data.get('data', {}).get('children', [])

        for child in children:
            post_data = child.get('data', {})

            # تجاهل المنشورات المثبتة
            if post_data.get('stickied', False):
                continue

            posts.append({
                'title': post_data.get('title', ''),
                'selftext': post_data.get('selftext', '')[:500],  # أول 500 حرف
                'subreddit': subreddit,
                'score': post_data.get('score', 0),
                'upvote_ratio': post_data.get('upvote_ratio', 0.5),
                'num_comments': post_data.get('num_comments', 0),
                'created_utc': post_data.get('created_utc', 0),
                'author': post_data.get('author', ''),
                'url': f"https://reddit.com{post_data.get('permalink', '')}",
                'engagement_score': self._calculate_engagement(post_data)
            })

        return posts

    def _calculate_engagement(self, post_data: dict) -> float:
        """حساب درجة التفاعل"""
        score = post_data.get('score', 0)
        comments = post_data.get('num_comments', 0)
        ratio = post_data.get('upvote_ratio', 0.5)

        return (score * ratio) + (comments * 2)

    def get_sentiment_keywords(self) -> Dict[str, List[str]]:
        """كلمات مفتاحية للمشاعر في Reddit"""
        return {
            'bullish': [
                'moon', 'bullish', 'buy', 'hold', 'hodl', 'pump',
                'rocket', '🚀', 'diamond hands', 'to the moon',
                'ath', 'all time high', 'breakout', 'accumulate'
            ],
            'bearish': [
                'crash', 'bearish', 'sell', 'dump', 'bubble',
                'scam', 'dead', 'rip', 'fear', 'panic',
                'correction', 'pullback', 'short', 'puts'
            ]
        }