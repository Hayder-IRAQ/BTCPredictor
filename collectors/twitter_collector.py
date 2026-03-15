"""
مجمع بيانات Twitter/X
"""
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests


class TwitterCollector:
    """جمع تغريدات متعلقة بالبيتكوين"""

    def __init__(self, bearer_token: str):
        self.bearer_token = bearer_token
        self.base_url = "https://api.twitter.com/2"
        self.headers = {"Authorization": f"Bearer {bearer_token}"} if bearer_token else {}

    def collect(self, query: str = "bitcoin OR #BTC OR #Bitcoin", max_results: int = 100) -> List[Dict]:
        """جلب التغريدات الأخيرة"""
        if not self.bearer_token:
            print("مفتاح Twitter غير متوفر")
            return []

        try:
            endpoint = f"{self.base_url}/tweets/search/recent"
            params = {
                "query": f"{query} lang:en -is:retweet",
                "max_results": min(max_results, 100),
                "tweet.fields": "created_at,public_metrics,author_id",
                "expansions": "author_id",
                "user.fields": "public_metrics,verified"
            }

            response = requests.get(endpoint, headers=self.headers, params=params)

            if response.status_code == 200:
                data = response.json()
                return self._process_tweets(data)
            else:
                print(f"خطأ Twitter API: {response.status_code}")
                return []

        except Exception as e:
            print(f"خطأ في جلب التغريدات: {e}")
            return []

    def _process_tweets(self, data: dict) -> List[Dict]:
        """معالجة بيانات التغريدات"""
        tweets = []

        if 'data' not in data:
            return tweets

        # بناء خريطة المستخدمين
        users = {}
        if 'includes' in data and 'users' in data['includes']:
            for user in data['includes']['users']:
                users[user['id']] = user

        for tweet in data['data']:
            author = users.get(tweet.get('author_id'), {})
            metrics = tweet.get('public_metrics', {})
            author_metrics = author.get('public_metrics', {})

            tweets.append({
                'text': tweet.get('text', ''),
                'created_at': tweet.get('created_at', ''),
                'likes': metrics.get('like_count', 0),
                'retweets': metrics.get('retweet_count', 0),
                'replies': metrics.get('reply_count', 0),
                'followers': author_metrics.get('followers_count', 0),
                'verified': author.get('verified', False),
                'influence_score': self._calculate_influence(metrics, author_metrics, author)
            })

        return tweets

    def _calculate_influence(self, metrics: dict, author_metrics: dict, author: dict) -> float:
        """حساب درجة التأثير للتغريدة"""
        engagement = (
                metrics.get('like_count', 0) * 1 +
                metrics.get('retweet_count', 0) * 2 +
                metrics.get('reply_count', 0) * 1.5
        )

        followers = author_metrics.get('followers_count', 1)
        verified_bonus = 1.5 if author.get('verified', False) else 1.0

        return (engagement * verified_bonus) * (1 + min(followers / 1000000, 10))

    def get_influencer_tweets(self, influencers: List[str] = None) -> List[Dict]:
        """جلب تغريدات من مؤثرين محددين"""
        if influencers is None:
            influencers = [
                "saborchain", "APompliano", "michael_saylor",
                "CryptoCapo_", "PeterSchiff", "whale_alert"
            ]

        all_tweets = []
        for username in influencers:
            try:
                tweets = self.collect(query=f"from:{username} bitcoin OR crypto", max_results=10)
                all_tweets.extend(tweets)
            except Exception:
                continue

        return all_tweets