from flask import Flask, jsonify
from flask_cors import CORS
import yfinance as yf
import threading
import time
import datetime
from concurrent.futures import ThreadPoolExecutor
import json

app = Flask(__name__)
CORS(app)

# Кэш для хранения курсов валют
exchange_rates_cache = {}
cache_lock = threading.Lock()
CACHE_DURATION = 300  # 5 минут

def fetch_currency_rate(base_currency, target_currency):
    """Получение курса валюты через Yahoo Finance"""
    try:
        if base_currency == target_currency:
            return 1.0
        
        # Для криптовалют используем специальный формат
        if base_currency in ['BTC', 'ETH'] or target_currency in ['BTC', 'ETH']:
            ticker = f"{base_currency}-USD"
            if base_currency in ['BTC', 'ETH']:
                ticker = f"{base_currency}-USD"
                data = yf.download(ticker, period='1d', progress=False)
                if not data.empty:
                    rate = data['Close'].iloc[-1]
                    if target_currency != 'USD':
                        # Конвертируем через USD
                        usd_rate = fetch_fiat_rate('USD', target_currency)
                        return rate * usd_rate
                    return rate
        else:
            # Для фиатных валют
            ticker = f"{base_currency}{target_currency}=X"
            data = yf.download(ticker, period='1d', progress=False)
            if not data.empty:
                return data['Close'].iloc[-1]
        
        # Fallback: через USD
        if base_currency != 'USD':
            base_to_usd = fetch_currency_rate(base_currency, 'USD')
            usd_to_target = fetch_currency_rate('USD', target_currency)
            return base_to_usd * usd_to_target
            
    except Exception as e:
        print(f"Error fetching rate {base_currency}-{target_currency}: {e}")
        return None

def fetch_fiat_rate(base, target):
    """Получение курса фиатных валют"""
    try:
        ticker = f"{base}{target}=X"
        data = yf.download(ticker, period='1d', progress=False)
        if not data.empty:
            return data['Close'].iloc[-1]
    except:
        pass
    return None

def update_exchange_rates():
    """Фоновая задача для обновления курсов валют"""
    currencies = ['USD', 'EUR', 'GBP', 'JPY', 'CNY', 'RUB', 'BTC', 'ETH']
    
    while True:
        try:
            with ThreadPoolExecutor(max_workers=5) as executor:
                futures = {}
                for base in currencies:
                    for target in currencies:
                        if base != target:
                            future = executor.submit(fetch_currency_rate, base, target)
                            futures[(base, target)] = future
                
                new_rates = {}
                for (base, target), future in futures.items():
                    rate = future.result(timeout=10)
                    if rate:
                        new_rates[f"{base}_{target}"] = rate
            
            with cache_lock:
                exchange_rates_cache.update(new_rates)
                exchange_rates_cache['timestamp'] = datetime.datetime.now().isoformat()
            
            print(f"Rates updated at {datetime.datetime.now()}")
            
        except Exception as e:
            print(f"Error updating rates: {e}")
        
        time.sleep(CACHE_DURATION)

@app.route('/api/rates', methods=['GET'])
def get_all_rates():
    """Получение всех текущих курсов"""
    with cache_lock:
        if 'timestamp' not in exchange_rates_cache:
            return jsonify({'error': 'Rates not available'}), 503
        
        return jsonify({
            'rates': exchange_rates_cache,
            'timestamp': exchange_rates_cache['timestamp']
        })

@app.route('/api/rates/<base>/<target>', methods=['GET'])
def get_specific_rate(base, target):
    """Получение конкретного курса валюты"""
    key = f"{base}_{target}"
    
    with cache_lock:
        if key in exchange_rates_cache:
            return jsonify({
                'base': base,
                'target': target,
                'rate': exchange_rates_cache[key],
                'timestamp': exchange_rates_cache['timestamp']
            })
    
    # Если нет в кэше, запрашиваем
    rate = fetch_currency_rate(base.upper(), target.upper())
    if rate:
        return jsonify({
            'base': base,
            'target': target,
            'rate': rate,
            'timestamp': datetime.datetime.now().isoformat()
        })
    
    return jsonify({'error': 'Rate not found'}), 404

if __name__ == '__main__':
    # Запускаем фоновую задачу в отдельном потоке
    update_thread = threading.Thread(target=update_exchange_rates, daemon=True)
    update_thread.start()
    
    # Ждем первую загрузку курсов
    time.sleep(5)
    
    app.run(host='0.0.0.0', port=5000, threaded=True)