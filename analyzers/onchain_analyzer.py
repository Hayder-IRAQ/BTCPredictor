"""
محلل بيانات السلسلة (On-Chain)
"""
import pandas as pd
import numpy as np
from typing import Dict


class OnChainAnalyzer:
    """تحليل مقاييس السلسلة"""

    @staticmethod
    def analyze(onchain_df: pd.DataFrame, price_df: pd.DataFrame) -> Dict[str, float]:
        """تحليل شامل لبيانات السلسلة"""
        analysis = {
            'network_activity': 0,
            'holder_behavior': 0,
            'miner_health': 0,
            'valuation_metrics': 0,
            'onchain_signal': 0
        }

        if onchain_df.empty or price_df.empty:
            return analysis

        try:
            # ===== نشاط الشبكة =====
            network_signals = []

            # المعاملات
            if 'transaction_count' in onchain_df.columns:
                tx_change_7d = onchain_df['transaction_count'].pct_change(periods=7).iloc[-1]
                tx_change_30d = onchain_df['transaction_count'].pct_change(periods=30).iloc[-1]
                network_signals.append(np.tanh(tx_change_7d * 5))
                network_signals.append(np.tanh(tx_change_30d * 2))

            # العناوين النشطة
            if 'active_addresses' in onchain_df.columns:
                addr_change = onchain_df['active_addresses'].pct_change(periods=7).iloc[-1]
                network_signals.append(np.tanh(addr_change * 5))

            if network_signals:
                analysis['network_activity'] = np.mean(network_signals)

            # ===== سلوك الحاملين =====
            holder_signals = []

            # HODL Waves (إذا متوفر)
            if 'hodl_1y_plus' in onchain_df.columns:
                hodl_change = onchain_df['hodl_1y_plus'].diff().iloc[-1]
                # زيادة في الحيازة الطويلة = إيجابي
                holder_signals.append(np.tanh(hodl_change * 10))

            # Exchange Inflow/Outflow
            if 'exchange_netflow' in onchain_df.columns:
                netflow = onchain_df['exchange_netflow'].iloc[-1]
                # تدفق خارجي من البورصات = إيجابي
                holder_signals.append(-np.tanh(netflow / 10000))

            if holder_signals:
                analysis['holder_behavior'] = np.mean(holder_signals)

            # ===== صحة الشبكة (المعدنين) =====
            miner_signals = []

            if 'hashrate' in onchain_df.columns:
                hr_change = onchain_df['hashrate'].pct_change(periods=30).iloc[-1]
                # نمو Hash Rate = إيجابي
                miner_signals.append(np.tanh(hr_change * 3))

            if 'difficulty' in onchain_df.columns:
                diff_change = onchain_df['difficulty'].pct_change(periods=14).iloc[-1]
                miner_signals.append(np.tanh(diff_change * 2))

            # Miner Outflow
            if 'miner_outflow' in onchain_df.columns:
                miner_outflow = onchain_df['miner_outflow'].rolling(7).mean().iloc[-1]
                avg_outflow = onchain_df['miner_outflow'].rolling(30).mean().iloc[-1]
                # زيادة كبيرة في تدفق المعدنين = سلبي
                if avg_outflow > 0:
                    outflow_ratio = miner_outflow / avg_outflow
                    miner_signals.append(-np.tanh((outflow_ratio - 1) * 2))

            if miner_signals:
                analysis['miner_health'] = np.mean(miner_signals)

            # ===== مقاييس التقييم =====
            valuation_signals = []

            current_price = price_df['close'].iloc[-1]

            # NVT Ratio
            if 'transaction_count' in onchain_df.columns:
                market_cap = current_price * 21_000_000  # تقريبي
                daily_tx_value = onchain_df['transaction_count'].iloc[-1] * current_price

                if daily_tx_value > 0:
                    nvt = market_cap / (daily_tx_value * 365)
                    # NVT < 40 = مقيم بأقل من قيمته
                    # NVT > 80 = مقيم بأعلى من قيمته
                    nvt_signal = np.tanh((65 - nvt) / 25)
                    valuation_signals.append(nvt_signal)

            # MVRV Ratio (إذا متوفر)
            if 'realized_cap' in onchain_df.columns:
                market_cap = current_price * 21_000_000
                realized_cap = onchain_df['realized_cap'].iloc[-1]

                if realized_cap > 0:
                    mvrv = market_cap / realized_cap
                    # MVRV < 1 = مقيم بأقل من قيمته
                    # MVRV > 3 = مقيم بأعلى من قيمته
                    mvrv_signal = np.tanh((2 - mvrv))
                    valuation_signals.append(mvrv_signal)

            # Stock-to-Flow
            current_supply = 19_500_000  # تقريبي
            annual_production = 6.25 * 6 * 24 * 365  # block reward * blocks/hour * hours
            s2f = current_supply / annual_production
            s2f_price = np.exp(-1.02 + 2.95 * np.log(s2f))  # نموذج S2F المبسط
            s2f_signal = np.tanh((s2f_price - current_price) / current_price)
            valuation_signals.append(s2f_signal * 0.5)  # وزن أقل

            if valuation_signals:
                analysis['valuation_metrics'] = np.mean(valuation_signals)

            # ===== الإشارة النهائية =====
            analysis['onchain_signal'] = (
                    analysis['network_activity'] * 0.25 +
                    analysis['holder_behavior'] * 0.30 +
                    analysis['miner_health'] * 0.20 +
                    analysis['valuation_metrics'] * 0.25
            )

        except Exception as e:
            print(f"خطأ في تحليل السلسلة: {e}")

        return analysis

    @staticmethod
    def get_key_metrics(onchain_df: pd.DataFrame, price_df: pd.DataFrame) -> Dict:
        """استخراج المقاييس الرئيسية للعرض"""
        metrics = {}

        if onchain_df.empty:
            return metrics

        try:
            if 'transaction_count' in onchain_df.columns:
                metrics['daily_transactions'] = int(onchain_df['transaction_count'].iloc[-1])
                metrics['tx_trend_7d'] = f"{onchain_df['transaction_count'].pct_change(7).iloc[-1] * 100:.1f}%"

            if 'active_addresses' in onchain_df.columns:
                metrics['active_addresses'] = int(onchain_df['active_addresses'].iloc[-1])

            if 'hashrate' in onchain_df.columns:
                metrics['hashrate_eh'] = f"{onchain_df['hashrate'].iloc[-1] / 1e18:.2f} EH/s"

        except Exception as e:
            print(f"خطأ في استخراج المقاييس: {e}")

        return metrics