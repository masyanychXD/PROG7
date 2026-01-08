from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
import threading
from concurrent.futures import ThreadPoolExecutor
import datetime

app = Flask(__name__)
CORS(app)

# Кэш для графиков
chart_cache = {}
cache_lock = threading.Lock()

def fetch_historical_data(base_currency, target_currency, period='1mo'):
    """Получение исторических данных"""
    try:
        if base_currency in ['BTC', 'ETH'] or target_currency in ['BTC', 'ETH']:
            # Для криптовалют
            ticker = f"{base_currency}-USD"
            data = yf.download(ticker, period=period, progress=False)
            if not data.empty and target_currency != 'USD':
                # Нужно конвертировать через USD
                usd_data = yf.download(f"USD{target_currency}=X", period=period, progress=False)
                if not usd_data.empty:
                    # Применяем курс USD к целевой валюте
                    data['Close'] = data['Close'] * usd_data['Close']
        else:
            # Для фиатных валют
            ticker = f"{base_currency}{target_currency}=X"
            data = yf.download(ticker, period=period, progress=False)
        
        return data[['Close']] if not data.empty else None
    except Exception as e:
        print(f"Error fetching historical data: {e}")
        return None

def generate_chart_image(data, base_currency, target_currency):
    """Генерация графика"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Основной график
    ax.plot(data.index, data['Close'], linewidth=2, color='blue', alpha=0.7)
    
    # Вычисляем скользящее среднее
    if len(data) > 5:
        data['MA7'] = data['Close'].rolling(window=7).mean()
        ax.plot(data.index, data['MA7'], linewidth=1.5, color='red', alpha=0.5, label='7-day MA')
    
    # Настройки графика
    ax.set_title(f'{base_currency}/{target_currency} Exchange Rate', fontsize=16, pad=20)
    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Exchange Rate', fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # Форматирование дат
    fig.autofmt_xdate()
    
    # Сохраняем в буфер
    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    plt.close(fig)
    buf.seek(0)
    
    return buf

@app.route('/api/analytics/history', methods=['GET'])
def get_historical_data():
    """Получение исторических данных"""
    base = request.args.get('base', 'USD').upper()
    target = request.args.get('target', 'EUR').upper()
    period = request.args.get('period', '1mo')
    
    # Допустимые периоды
    valid_periods = ['1d', '5d', '1mo', '3mo', '6mo', '1y', '2y']
    if period not in valid_periods:
        period = '1mo'
    
    cache_key = f"{base}_{target}_{period}"
    
    # Проверяем кэш
    with cache_lock:
        if cache_key in chart_cache:
            cached_data = chart_cache[cache_key]
            if datetime.datetime.now() - cached_data['timestamp'] < datetime.timedelta(hours=1):
                return jsonify(cached_data['data'])
    
    # Получаем данные
    data = fetch_historical_data(base, target, period)
    if data is None or data.empty:
        return jsonify({'error': 'No historical data available'}), 404
    
    # Подготавливаем данные для ответа
    historical_data = {
        'base': base,
        'target': target,
        'period': period,
        'data_points': []
    }
    
    for idx, row in data.iterrows():
        historical_data['data_points'].append({
            'date': idx.strftime('%Y-%m-%d'),
            'rate': round(row['Close'], 6) if pd.notna(row['Close']) else None
        })
    
    # Сохраняем в кэш
    with cache_lock:
        chart_cache[cache_key] = {
            'data': historical_data,
            'timestamp': datetime.datetime.now()
        }
    
    return jsonify(historical_data)

@app.route('/api/analytics/chart', methods=['GET'])
def get_chart():
    """Получение графика в виде изображения"""
    base = request.args.get('base', 'USD').upper()
    target = request.args.get('target', 'EUR').upper()
    period = request.args.get('period', '1mo')
    
    # Получаем данные
    data = fetch_historical_data(base, target, period)
    if data is None or data.empty:
        return jsonify({'error': 'No data for chart'}), 404
    
    # Генерируем график
    chart_buf = generate_chart_image(data, base, target)
    
    return send_file(chart_buf, mimetype='image/png')

@app.route('/api/analytics/stats', methods=['GET'])
def get_statistics():
    """Получение статистики по валюте"""
    base = request.args.get('base', 'USD').upper()
    target = request.args.get('target', 'EUR').upper()
    period = request.args.get('period', '1mo')
    
    data = fetch_historical_data(base, target, period)
    if data is None or data.empty:
        return jsonify({'error': 'No data available'}), 404
    
    rates = data['Close'].dropna()
    
    stats = {
        'base': base,
        'target': target,
        'period': period,
        'current_rate': round(rates.iloc[-1], 6),
        'min_rate': round(rates.min(), 6),
        'max_rate': round(rates.max(), 6),
        'avg_rate': round(rates.mean(), 6),
        'volatility': round(rates.std(), 6),
        'change_percent': round(((rates.iloc[-1] - rates.iloc[0]) / rates.iloc[0]) * 100, 2)
    }
    
    return jsonify(stats)

def background_data_update():
    """Фоновая задача для обновления данных"""
    currency_pairs = [('USD', 'EUR'), ('USD', 'GBP'), ('BTC', 'USD')]
    periods = ['1mo', '3mo']
    
    while True:
        try:
            for base, target in currency_pairs:
                for period in periods:
                    cache_key = f"{base}_{target}_{period}"
                    data = fetch_historical_data(base, target, period)
                    if data is not None and not data.empty:
                        with cache_lock:
                            chart_cache[cache_key] = {
                                'data': {
                                    'base': base,
                                    'target': target,
                                    'period': period,
                                    'data_points': [
                                        {
                                            'date': idx.strftime('%Y-%m-%d'),
                                            'rate': round(row['Close'], 6)
                                        }
                                        for idx, row in data.iterrows()
                                    ]
                                },
                                'timestamp': datetime.datetime.now()
                            }
            print(f"Background data updated at {datetime.datetime.now()}")
        except Exception as e:
            print(f"Error in background update: {e}")
        
        # Обновляем каждые 4 часа
        threading.Event().wait(4 * 3600)

if __name__ == '__main__':
    # Запускаем фоновое обновление данных
    update_thread = threading.Thread(target=background_data_update, daemon=True)
    update_thread.start()
    
    app.run(host='0.0.0.0', port=5002, threaded=True)