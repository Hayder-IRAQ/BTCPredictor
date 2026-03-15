"""
واجهة الويب (Flask Dashboard)
"""
from flask import Flask, render_template_string, jsonify
import threading
import json
from datetime import datetime

app = Flask(__name__)

# قالب HTML
DASHBOARD_HTML = """
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>نظام التنبؤ بسعر البيتكوين</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');
        body { font-family: 'Cairo', sans-serif; background: #0f0f1a; }
        .glass { background: rgba(255,255,255,0.05); backdrop-filter: blur(10px); }
        .glow-green { box-shadow: 0 0 20px rgba(34,197,94,0.3); }
        .glow-red { box-shadow: 0 0 20px rgba(239,68,68,0.3); }
        .glow-yellow { box-shadow: 0 0 20px rgba(234,179,8,0.3); }
    </style>
</head>
<body class="text-white min-h-screen p-6">
    <div class="max-w-7xl mx-auto">
        <!-- Header -->
        <header class="text-center mb-8">
            <h1 class="text-4xl font-bold bg-gradient-to-r from-yellow-400 to-orange-500 bg-clip-text text-transparent">
                🪙 نظام التنبؤ بسعر البيتكوين
            </h1>
            <p class="text-gray-400 mt-2">Bitcoin Price Prediction System v2.0</p>
            <p id="timestamp" class="text-gray-500 text-sm mt-1"></p>
        </header>

        <!-- Main Cards -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <!-- Current Price -->
            <div class="glass rounded-2xl p-6 border border-gray-700">
                <h3 class="text-gray-400 text-sm mb-2">السعر الحالي</h3>
                <p id="current-price" class="text-3xl font-bold">$---</p>
            </div>

            <!-- Predicted Price -->
            <div class="glass rounded-2xl p-6 border border-gray-700">
                <h3 class="text-gray-400 text-sm mb-2">السعر المتوقع</h3>
                <p id="predicted-price" class="text-3xl font-bold">$---</p>
                <p id="price-change" class="text-lg mt-1">---</p>
            </div>

            <!-- Recommendation -->
            <div id="recommendation-card" class="glass rounded-2xl p-6 border border-gray-700">
                <h3 class="text-gray-400 text-sm mb-2">التوصية</h3>
                <p id="recommendation" class="text-2xl font-bold">---</p>
                <p id="confidence" class="text-sm text-gray-400 mt-2">الثقة: ---%</p>
            </div>
        </div>

        <!-- Signals Grid -->
        <div class="glass rounded-2xl p-6 border border-gray-700 mb-8">
            <h2 class="text-xl font-bold mb-4">📶 الإشارات</h2>
            <div id="signals-grid" class="grid grid-cols-2 md:grid-cols-5 gap-4">
                <!-- سيتم ملؤها بـ JavaScript -->
            </div>
        </div>

        <!-- Charts Row -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
            <!-- Signal Chart -->
            <div class="glass rounded-2xl p-6 border border-gray-700">
                <h3 class="text-lg font-bold mb-4">توزيع الإشارات</h3>
                <canvas id="signalsChart"></canvas>
            </div>

            <!-- Gauge -->
            <div class="glass rounded-2xl p-6 border border-gray-700">
                <h3 class="text-lg font-bold mb-4">الإشارة النهائية</h3>
                <div class="flex justify-center items-center h-64">
                    <div id="gauge-container" class="relative">
                        <canvas id="gaugeChart" width="250" height="150"></canvas>
                        <p id="gauge-value" class="absolute bottom-4 left-1/2 transform -translate-x-1/2 text-2xl font-bold">0.00</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Action Button -->
        <div class="text-center">
            <button onclick="runPrediction()" id="run-btn"
                class="bg-gradient-to-r from-yellow-500 to-orange-500 px-8 py-3 rounded-xl font-bold text-lg hover:opacity-90 transition">
                🔄 تشغيل التنبؤ
            </button>
            <p id="status" class="text-gray-500 mt-4"></p>
        </div>
    </div>

    <script>
        let signalsChart = null;
        let gaugeChart = null;

        const signalNames = {
            'technical': 'التحليل الفني',
            'sentiment_news': 'الأخبار',
            'sentiment_twitter': 'Twitter',
            'sentiment_reddit': 'Reddit',
            'onchain': 'السلسلة',
            'macro': 'الاقتصاد',
            'derivatives': 'المشتقات',
            'google_trends': 'Trends',
            'fear_greed': 'الخوف/الطمع',
            'deep_learning': 'AI'
        };

        function updateDashboard(data) {
            // Prices
            document.getElementById('current-price').textContent = '$' + data.current_price.toLocaleString(undefined, {maximumFractionDigits: 2});
            document.getElementById('predicted-price').textContent = '$' + data.predicted_price.toLocaleString(undefined, {maximumFractionDigits: 2});

            const changeEl = document.getElementById('price-change');
            const change = data.price_change_pct;
            changeEl.textContent = (change >= 0 ? '+' : '') + change.toFixed(2) + '%';
            changeEl.className = change >= 0 ? 'text-lg mt-1 text-green-400' : 'text-lg mt-1 text-red-400';

            // Recommendation
            document.getElementById('recommendation').textContent = data.recommendation;
            document.getElementById('confidence').textContent = 'الثقة: ' + data.confidence.toFixed(1) + '%';

            const card = document.getElementById('recommendation-card');
            card.classList.remove('glow-green', 'glow-red', 'glow-yellow');
            if (data.final_signal > 0.1) card.classList.add('glow-green');
            else if (data.final_signal < -0.1) card.classList.add('glow-red');
            else card.classList.add('glow-yellow');

            // Timestamp
            document.getElementById('timestamp').textContent = 'آخر تحديث: ' + new Date(data.timestamp).toLocaleString('ar-EG');

            // Signals Grid
            const signalsGrid = document.getElementById('signals-grid');
            signalsGrid.innerHTML = '';

            for (const [key, value] of Object.entries(data.signals)) {
                const name = signalNames[key] || key;
                const color = value > 0.1 ? 'text-green-400' : (value < -0.1 ? 'text-red-400' : 'text-yellow-400');

                signalsGrid.innerHTML += `
                    <div class="bg-gray-800/50 rounded-lg p-3 text-center">
                        <p class="text-gray-400 text-xs mb-1">${name}</p>
                        <p class="${color} font-bold">${value >= 0 ? '+' : ''}${value.toFixed(3)}</p>
                    </div>
                `;
            }

            // Charts
            updateCharts(data);
        }

        function updateCharts(data) {
            const labels = Object.keys(data.signals).map(k => signalNames[k] || k);
            const values = Object.values(data.signals);
            const colors = values.map(v => v > 0.1 ? 'rgba(34,197,94,0.7)' : (v < -0.1 ? 'rgba(239,68,68,0.7)' : 'rgba(234,179,8,0.7)'));

            // Signals Bar Chart
            if (signalsChart) signalsChart.destroy();
            signalsChart = new Chart(document.getElementById('signalsChart'), {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        data: values,
                        backgroundColor: colors,
                        borderRadius: 5
                    }]
                },
                options: {
                    responsive: true,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { min: -1, max: 1, grid: { color: 'rgba(255,255,255,0.1)' } },
                        x: { grid: { display: false } }
                    }
                }
            });

            // Gauge
            drawGauge(data.final_signal);
        }

        function drawGauge(value) {
            const canvas = document.getElementById('gaugeChart');
            const ctx = canvas.getContext('2d');

            ctx.clearRect(0, 0, canvas.width, canvas.height);

            const centerX = canvas.width / 2;
            const centerY = canvas.height - 20;
            const radius = 100;

            // Background arc
            ctx.beginPath();
            ctx.arc(centerX, centerY, radius, Math.PI, 0);
            ctx.strokeStyle = '#333';
            ctx.lineWidth = 20;
            ctx.stroke();

            // Value arc
            const normalizedValue = (value + 1) / 2; // 0 to 1
            const endAngle = Math.PI + (normalizedValue * Math.PI);

            const gradient = ctx.createLinearGradient(0, 0, canvas.width, 0);
            gradient.addColorStop(0, '#ef4444');
            gradient.addColorStop(0.5, '#eab308');
            gradient.addColorStop(1, '#22c55e');

            ctx.beginPath();
            ctx.arc(centerX, centerY, radius, Math.PI, endAngle);
            ctx.strokeStyle = gradient;
            ctx.lineWidth = 20;
            ctx.lineCap = 'round';
            ctx.stroke();

            document.getElementById('gauge-value').textContent = (value >= 0 ? '+' : '') + value.toFixed(3);
        }

        async function runPrediction() {
            const btn = document.getElementById('run-btn');
            const status = document.getElementById('status');

            btn.disabled = true;
            btn.textContent = '⏳ جاري التحليل...';
            status.textContent = 'يتم جمع البيانات وتحليلها، قد يستغرق عدة دقائق...';

            try {
                const response = await fetch('/api/predict');
                const data = await response.json();

                if (data.error) {
                    throw new Error(data.error);
                }

                updateDashboard(data);
                status.textContent = 'تم التحديث بنجاح ✓';
                status.className = 'text-green-400 mt-4';

            } catch (error) {
                status.textContent = 'خطأ: ' + error.message;
                status.className = 'text-red-400 mt-4';
            } finally {
                btn.disabled = false;
                btn.textContent = '🔄 تشغيل التنبؤ';
            }
        }

        // Initialize
        document.addEventListener('DOMContentLoaded', () => {
            drawGauge(0);
        });
    </script>
</body>
</html>
"""

# تخزين مؤقت للنتائج
cached_result = None
is_running = False


@app.route('/')
def dashboard():
    """الصفحة الرئيسية"""
    return render_template_string(DASHBOARD_HTML)


@app.route('/api/predict')
def api_predict():
    """API للتنبؤ"""
    global cached_result, is_running

    if is_running:
        return jsonify({'error': 'التحليل قيد التشغيل بالفعل'})

    try:
        is_running = True

        from core import PredictionEngine
        engine = PredictionEngine()
        result = engine.run()

        cached_result = {
            'current_price': result.current_price,
            'predicted_price': result.predicted_price,
            'price_change_pct': result.price_change_pct,
            'signals': result.signals,
            'final_signal': result.final_signal,
            'confidence': result.confidence,
            'recommendation': result.recommendation,
            'timestamp': result.timestamp
        }

        return jsonify(cached_result)

    except Exception as e:
        return jsonify({'error': str(e)})

    finally:
        is_running = False


@app.route('/api/status')
def api_status():
    """حالة النظام"""
    return jsonify({
        'is_running': is_running,
        'has_cache': cached_result is not None,
        'last_update': cached_result['timestamp'] if cached_result else None
    })


def run_server(host='0.0.0.0', port=5000, debug=False):
    """تشغيل السيرفر"""
    print(f"\n🌐 تشغيل الواجهة على http://{host}:{port}")
    app.run(host=host, port=port, debug=debug, threaded=True)


if __name__ == '__main__':
    run_server(debug=True)