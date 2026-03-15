"""
واجهة سطر الأوامر (CLI)
"""
import sys
import argparse
from datetime import datetime


def print_header():
    """طباعة الترويسة"""
    print("\n" + "=" * 70)
    print("   🪙 نظام التنبؤ بسعر البيتكوين المتقدم v2.0")
    print("   Bitcoin Price Prediction System")
    print("=" * 70)
    print(f"   التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70 + "\n")


def print_result(result):
    """طباعة النتائج"""
    print("\n" + "=" * 70)
    print("📊 النتائج")
    print("=" * 70)

    print(f"\n💰 السعر الحالي: ${result.current_price:,.2f}")
    print(f"🎯 السعر المتوقع: ${result.predicted_price:,.2f}")

    change_emoji = "📈" if result.price_change_pct > 0 else "📉"
    print(f"{change_emoji} التغير المتوقع: {result.price_change_pct:+.2f}%")

    print("\n" + "-" * 50)
    print("📶 الإشارات:")
    print("-" * 50)

    signal_names = {
        'technical': 'التحليل الفني',
        'sentiment_news': 'مشاعر الأخبار',
        'sentiment_twitter': 'مشاعر Twitter',
        'sentiment_reddit': 'مشاعر Reddit',
        'onchain': 'بيانات السلسلة',
        'macro': 'الاقتصاد الكلي',
        'derivatives': 'المشتقات',
        'google_trends': 'Google Trends',
        'fear_greed': 'الخوف والطمع',
        'deep_learning': 'التعلم العميق'
    }

    for key, value in result.signals.items():
        name = signal_names.get(key, key)
        bar = get_signal_bar(value)
        print(f"  {name:20} {bar} {value:+.3f}")

    print("\n" + "-" * 50)
    print(f"📊 الإشارة النهائية: {get_signal_bar(result.final_signal)} {result.final_signal:+.3f}")
    print(f"🎯 الثقة: {result.confidence:.1f}%")
    print("-" * 50)

    print(f"\n{'=' * 70}")
    print(f"   >>> التوصية: {result.recommendation} <<<")
    print(f"{'=' * 70}\n")


def get_signal_bar(value: float, width: int = 20) -> str:
    """إنشاء شريط مرئي للإشارة"""
    normalized = (value + 1) / 2  # تحويل من -1,1 إلى 0,1
    filled = int(normalized * width)

    if value > 0.1:
        char = "🟢"
    elif value < -0.1:
        char = "🔴"
    else:
        char = "🟡"

    return f"[{'█' * filled}{'░' * (width - filled)}] {char}"


def print_details(result):
    """طباعة التفاصيل الموسعة"""
    print("\n" + "=" * 70)
    print("📋 التفاصيل")
    print("=" * 70)

    # التحليل الفني
    if 'technical' in result.details:
        tech = result.details['technical']
        print("\n🔧 التحليل الفني:")
        print(f"   RSI: {tech.get('rsi', 0):.1f}")
        print(f"   MACD: {tech.get('macd', 0):.4f}")
        print(f"   ADX: {tech.get('adx', 0):.1f}")

    # المشاعر
    if 'news_sentiment' in result.details:
        news = result.details['news_sentiment']
        print("\n📰 مشاعر الأخبار:")
        print(f"   إيجابي: {news.get('news_positive', 0) * 100:.1f}%")
        print(f"   سلبي: {news.get('news_negative', 0) * 100:.1f}%")

    # الاقتصاد الكلي
    if 'macro' in result.details:
        macro = result.details['macro']
        print("\n🏦 الاقتصاد الكلي:")
        print(f"   بيئة الفائدة: {macro.get('rate_environment', 0):+.3f}")
        print(f"   ضغط التضخم: {macro.get('inflation_pressure', 0):+.3f}")
        print(f"   شهية المخاطرة: {macro.get('risk_appetite', 0):+.3f}")

    # المشتقات
    if 'derivatives' in result.details:
        deriv = result.details['derivatives']
        print("\n📊 المشتقات:")
        print(f"   إشارة Funding: {deriv.get('funding_signal', 0):+.3f}")
        print(f"   إشارة OI: {deriv.get('oi_signal', 0):+.3f}")

    # التعلم العميق
    if 'deep_learning' in result.details:
        dl = result.details['deep_learning']
        print("\n🧠 التعلم العميق:")
        print(f"   الاتجاه المتوقع: {dl.get('predicted_direction', 'N/A')}")
        print(f"   الثقة: {dl.get('direction_confidence', 0) * 100:.1f}%")


def main():
    """النقطة الرئيسية"""
    parser = argparse.ArgumentParser(
        description='نظام التنبؤ بسعر البيتكوين',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='عرض تفاصيل موسعة'
    )

    parser.add_argument(
        '-q', '--quick',
        action='store_true',
        help='تشغيل سريع (بدون تعلم عميق)'
    )

    parser.add_argument(
        '--json',
        action='store_true',
        help='إخراج JSON'
    )

    args = parser.parse_args()

    print_header()

    try:
        from core import PredictionEngine

        engine = PredictionEngine()
        result = engine.run()

        if args.json:
            import json
            print(json.dumps({
                'current_price': result.current_price,
                'predicted_price': result.predicted_price,
                'price_change_pct': result.price_change_pct,
                'signals': result.signals,
                'final_signal': result.final_signal,
                'confidence': result.confidence,
                'recommendation': result.recommendation,
                'timestamp': result.timestamp
            }, indent=2, ensure_ascii=False))
        else:
            print_result(result)

            if args.verbose:
                print_details(result)

        return 0

    except KeyboardInterrupt:
        print("\n\n❌ تم الإلغاء بواسطة المستخدم")
        return 1

    except Exception as e:
        print(f"\n❌ خطأ: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())