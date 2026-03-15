"""
محلل التحليل الفني المتقدم
"""
import pandas as pd
import numpy as np
from typing import Dict, Tuple


class TechnicalAnalyzer:
    """حساب وتحليل المؤشرات الفنية"""

    @staticmethod
    def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """حساب جميع المؤشرات"""
        df = df.copy()

        # ===== المتوسطات المتحركة =====
        df['sma_7'] = df['close'].rolling(window=7).mean()
        df['sma_25'] = df['close'].rolling(window=25).mean()
        df['sma_50'] = df['close'].rolling(window=50).mean()
        df['sma_99'] = df['close'].rolling(window=99).mean()
        df['sma_200'] = df['close'].rolling(window=200).mean()

        df['ema_12'] = df['close'].ewm(span=12).mean()
        df['ema_26'] = df['close'].ewm(span=26).mean()
        df['ema_50'] = df['close'].ewm(span=50).mean()

        # ===== MACD =====
        df['macd'] = df['ema_12'] - df['ema_26']
        df['macd_signal'] = df['macd'].ewm(span=9).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']

        # ===== RSI =====
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        # RSI متعددة الفترات
        for period in [7, 21]:
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            df[f'rsi_{period}'] = 100 - (100 / (1 + rs))

        # ===== Bollinger Bands =====
        df['bb_middle'] = df['close'].rolling(window=20).mean()
        bb_std = df['close'].rolling(window=20).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
        df['bb_percent'] = (df['close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])

        # ===== ATR =====
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        df['atr'] = tr.rolling(window=14).mean()
        df['atr_percent'] = df['atr'] / df['close'] * 100

        # ===== Stochastic =====
        low_14 = df['low'].rolling(window=14).min()
        high_14 = df['high'].rolling(window=14).max()
        df['stoch_k'] = 100 * (df['close'] - low_14) / (high_14 - low_14)
        df['stoch_d'] = df['stoch_k'].rolling(window=3).mean()

        # ===== Williams %R =====
        df['williams_r'] = -100 * (high_14 - df['close']) / (high_14 - low_14)

        # ===== OBV =====
        df['obv'] = (np.sign(df['close'].diff()) * df['volume']).fillna(0).cumsum()
        df['obv_ema'] = df['obv'].ewm(span=20).mean()

        # ===== MFI =====
        typical_price = (df['high'] + df['low'] + df['close']) / 3
        money_flow = typical_price * df['volume']
        positive_flow = money_flow.where(typical_price > typical_price.shift(), 0).rolling(14).sum()
        negative_flow = money_flow.where(typical_price < typical_price.shift(), 0).rolling(14).sum()
        mfi_ratio = positive_flow / negative_flow
        df['mfi'] = 100 - (100 / (1 + mfi_ratio))

        # ===== ADX =====
        plus_dm = df['high'].diff()
        minus_dm = df['low'].diff()
        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0).abs()

        tr_smooth = tr.rolling(window=14).sum()
        plus_di = 100 * (plus_dm.rolling(window=14).sum() / tr_smooth)
        minus_di = 100 * (minus_dm.rolling(window=14).sum() / tr_smooth)
        dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di)
        df['adx'] = dx.rolling(window=14).mean()
        df['plus_di'] = plus_di
        df['minus_di'] = minus_di

        # ===== VWAP =====
        df['vwap'] = (df['volume'] * (df['high'] + df['low'] + df['close']) / 3).cumsum() / df['volume'].cumsum()

        # ===== تغيرات السعر =====
        df['price_change'] = df['close'].pct_change()
        df['price_change_7d'] = df['close'].pct_change(periods=7)
        df['price_change_30d'] = df['close'].pct_change(periods=30)

        # ===== التقلب =====
        df['volatility_7d'] = df['price_change'].rolling(window=7).std() * np.sqrt(365)
        df['volatility_30d'] = df['price_change'].rolling(window=30).std() * np.sqrt(365)

        # ===== Momentum =====
        df['momentum_10'] = df['close'] - df['close'].shift(10)
        df['momentum_20'] = df['close'] - df['close'].shift(20)
        df['roc'] = df['close'].pct_change(periods=10) * 100

        return df.dropna()

    @staticmethod
    def get_signals(df: pd.DataFrame) -> Dict[str, float]:
        """استخراج إشارات التداول"""
        if df.empty:
            return {'technical_signal': 0}

        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest
        signals = []

        # ===== إشارات RSI =====
        if latest['rsi'] < 30:
            signals.append(('rsi_oversold', 1.0))
        elif latest['rsi'] > 70:
            signals.append(('rsi_overbought', -1.0))
        elif 30 <= latest['rsi'] <= 40:
            signals.append(('rsi_bullish_zone', 0.3))
        elif 60 <= latest['rsi'] <= 70:
            signals.append(('rsi_bearish_zone', -0.3))

        # ===== إشارات MACD =====
        if latest['macd'] > latest['macd_signal'] and prev['macd'] <= prev['macd_signal']:
            signals.append(('macd_bullish_cross', 1.0))
        elif latest['macd'] < latest['macd_signal'] and prev['macd'] >= prev['macd_signal']:
            signals.append(('macd_bearish_cross', -1.0))
        elif latest['macd'] > latest['macd_signal']:
            signals.append(('macd_bullish', 0.3))
        else:
            signals.append(('macd_bearish', -0.3))

        # ===== إشارات المتوسطات =====
        if latest['sma_7'] > latest['sma_25'] > latest['sma_50']:
            signals.append(('sma_bullish_alignment', 0.8))
        elif latest['sma_7'] < latest['sma_25'] < latest['sma_50']:
            signals.append(('sma_bearish_alignment', -0.8))

        if latest['close'] > latest['sma_200']:
            signals.append(('above_sma200', 0.5))
        else:
            signals.append(('below_sma200', -0.5))

        # Golden/Death Cross
        if latest['sma_50'] > latest['sma_200'] and prev['sma_50'] <= prev['sma_200']:
            signals.append(('golden_cross', 1.5))
        elif latest['sma_50'] < latest['sma_200'] and prev['sma_50'] >= prev['sma_200']:
            signals.append(('death_cross', -1.5))

        # ===== إشارات Bollinger =====
        if latest['close'] < latest['bb_lower']:
            signals.append(('bb_oversold', 0.8))
        elif latest['close'] > latest['bb_upper']:
            signals.append(('bb_overbought', -0.8))

        # Bollinger Squeeze
        if latest['bb_width'] < df['bb_width'].rolling(window=50).mean().iloc[-1] * 0.5:
            signals.append(('bb_squeeze', 0.3))  # توقع حركة قادمة

        # ===== إشارات Stochastic =====
        if latest['stoch_k'] < 20 and latest['stoch_d'] < 20:
            signals.append(('stoch_oversold', 0.6))
        elif latest['stoch_k'] > 80 and latest['stoch_d'] > 80:
            signals.append(('stoch_overbought', -0.6))

        # ===== إشارات ADX =====
        if latest['adx'] > 25:
            if latest['plus_di'] > latest['minus_di']:
                signals.append(('adx_strong_uptrend', 0.5))
            else:
                signals.append(('adx_strong_downtrend', -0.5))

        # ===== إشارات Volume =====
        if latest['obv'] > latest['obv_ema']:
            signals.append(('obv_bullish', 0.3))
        else:
            signals.append(('obv_bearish', -0.3))

        # ===== إشارات MFI =====
        if latest['mfi'] < 20:
            signals.append(('mfi_oversold', 0.5))
        elif latest['mfi'] > 80:
            signals.append(('mfi_overbought', -0.5))

        # حساب الإشارة الإجمالية
        total_signal = sum(s[1] for s in signals)
        max_possible = len(signals) * 1.5  # أقصى قيمة ممكنة تقريباً
        normalized_signal = total_signal / max_possible if max_possible > 0 else 0

        return {
            'technical_signal': max(-1, min(1, normalized_signal)),
            'rsi': latest['rsi'],
            'macd': latest['macd'],
            'bb_percent': latest['bb_percent'],
            'adx': latest['adx'],
            'signals_detail': signals
        }

    @staticmethod
    def identify_patterns(df: pd.DataFrame) -> Dict[str, bool]:
        """تحديد الأنماط السعرية"""
        patterns = {}

        if len(df) < 10:
            return patterns

        close = df['close'].values
        high = df['high'].values
        low = df['low'].values

        # Double Bottom
        recent_lows = low[-20:]
        min_idx = np.argsort(recent_lows)[:2]
        if len(min_idx) >= 2:
            if abs(recent_lows[min_idx[0]] - recent_lows[min_idx[1]]) < recent_lows[min_idx[0]] * 0.02:
                patterns['double_bottom'] = True

        # Double Top
        recent_highs = high[-20:]
        max_idx = np.argsort(recent_highs)[-2:]
        if len(max_idx) >= 2:
            if abs(recent_highs[max_idx[0]] - recent_highs[max_idx[1]]) < recent_highs[max_idx[0]] * 0.02:
                patterns['double_top'] = True

        # Higher Highs & Higher Lows (Uptrend)
        if all(high[-i] > high[-i - 5] for i in range(1, 4)):
            if all(low[-i] > low[-i - 5] for i in range(1, 4)):
                patterns['uptrend'] = True

        # Lower Highs & Lower Lows (Downtrend)
        if all(high[-i] < high[-i - 5] for i in range(1, 4)):
            if all(low[-i] < low[-i - 5] for i in range(1, 4)):
                patterns['downtrend'] = True

        return patterns