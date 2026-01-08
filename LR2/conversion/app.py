from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import threading
from concurrent.futures import ThreadPoolExecutor
import time

app = Flask(__name__)
CORS(app)

RATES_SERVICE_URL = "http://currency-rates:5000"
conversion_cache = {}
cache_lock = threading.Lock()

def get_exchange_rate(base_currency, target_currency):
    """Получение курса от сервиса курсов валют"""
    try:
        response = requests.get(
            f"{RATES_SERVICE_URL}/api/rates/{base_currency}/{target_currency}",
            timeout=5
        )
        if response.status_code == 200:
            return response.json()['rate']
    except Exception as e:
        print(f"Error getting rate: {e}")
    return None

@app.route('/api/convert', methods=['GET'])
def convert_currency():
    """Конвертация валюты"""
    base = request.args.get('from', 'USD').upper()
    target = request.args.get('to', 'EUR').upper()
    
    try:
        amount = float(request.args.get('amount', 1.0))
    except ValueError:
        return jsonify({'error': 'Invalid amount'}), 400
    
    if amount <= 0:
        return jsonify({'error': 'Amount must be positive'}), 400
    
    cache_key = f"{base}_{target}"
    
    # Проверяем кэш
    with cache_lock:
        if cache_key in conversion_cache:
            rate, timestamp = conversion_cache[cache_key]
            # Если кэш старше 1 минуты, обновляем в фоне
            if time.time() - timestamp > 60:
                ThreadPoolExecutor(max_workers=1).submit(
                    update_rate_cache, base, target
                )
        else:
            rate = get_exchange_rate(base, target)
            if rate:
                conversion_cache[cache_key] = (rate, time.time())
    
    if not rate:
        rate = get_exchange_rate(base, target)
        if not rate:
            return jsonify({'error': 'Unable to get exchange rate'}), 503
    
    converted_amount = amount * rate
    
    return jsonify({
        'from': base,
        'to': target,
        'amount': amount,
        'converted_amount': round(converted_amount, 6),
        'rate': round(rate, 6),
        'timestamp': time.time()
    })

def update_rate_cache(base, target):
    """Обновление кэша курса валют"""
    rate = get_exchange_rate(base, target)
    if rate:
        with cache_lock:
            conversion_cache[f"{base}_{target}"] = (rate, time.time())

@app.route('/api/batch-convert', methods=['POST'])
def batch_convert():
    """Пакетная конвертация"""
    data = request.json
    if not data or 'conversions' not in data:
        return jsonify({'error': 'Invalid request format'}), 400
    
    conversions = data['conversions']
    results = []
    
    def process_conversion(conv):
        base = conv.get('from', 'USD').upper()
        target = conv.get('to', 'EUR').upper()
        amount = float(conv.get('amount', 1.0))
        
        rate = get_exchange_rate(base, target)
        if rate:
            return {
                'from': base,
                'to': target,
                'amount': amount,
                'converted_amount': round(amount * rate, 6),
                'rate': round(rate, 6)
            }
        return None
    
    # Используем ThreadPoolExecutor для параллельной обработки
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(process_conversion, conv) for conv in conversions]
        for future in futures:
            result = future.result(timeout=10)
            if result:
                results.append(result)
    
    return jsonify({
        'results': results,
        'count': len(results)
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, threaded=True)