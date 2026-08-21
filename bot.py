import os
import time
import threading
import requests
import ccxt
from flask import Flask

# --- خادم ويب لإبقاء البوت نشطاً على Render ---
app = Flask(__name__)

@app.route('/')
def home():
    return "AlphaBear Quant Execution Bot is Active 24/7"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

# --- إعدادات التداول ورأس المال ---
API_MONTE_CARLO = "https://quant-monte-carlo-engine.onrender.com/simulate"
RISK_PERCENTAGE = 0.01  # مخاطرة 1% لكل صفقة
SYMBOL = 'BTC/USDT'

API_KEY = "YOUR_API_KEY"
SECRET_KEY = "YOUR_SECRET_KEY"

exchange = ccxt.bybit({
    'apiKey': API_KEY,
    'secret': SECRET_KEY,
    'enableRateLimit': True,
    'options': {'defaultType': 'future'}
})
exchange.set_sandbox_mode(True)

def get_monte_carlo_levels():
    try:
        response = requests.get(API_MONTE_CARLO)
        return response.json()
    except Exception as e:
        print(f"Error fetching MC data: {e}")
        return None

def calculate_position_size(entry_price, stop_loss_price):
    balance = exchange.fetch_balance()['USDT']['free']
    risk_amount = balance * RISK_PERCENTAGE
    price_risk_per_unit = abs(entry_price - stop_loss_price)
    
    if price_risk_per_unit == 0:
        return 0
        
    return risk_amount / price_risk_per_unit

def execute_trading_cycle():
    mc_data = get_monte_carlo_levels()
    if not mc_data:
        return

    ticker = exchange.fetch_ticker(SYMBOL)
    current_price = ticker['last']
    
    buy_level = mc_data['percentile_5']
    target_take_profit = mc_data['percentile_75']
    stop_loss = buy_level * 0.98

    print(f"Current Price: ${current_price} | MC Buy Zone: ${buy_level}")

    if current_price <= buy_level:
        size = calculate_position_size(current_price, stop_loss)
        print(f"Executing Buy Order: Size={size} BTC | SL={stop_loss} | TP={target_take_profit}")
        
        order = exchange.create_order(
            symbol=SYMBOL,
            type='market',
            side='buy',
            amount=size,
            params={
                'stopLoss': stop_loss,
                'takeProfit': target_take_profit
            }
        )
        print("Order Executed Successfully:", order['id'])

def trading_loop():
    while True:
        print("\n--- Checking Quant Monte Carlo Signals ---")
        execute_trading_cycle()
        time.sleep(14400)

if __name__ == "__main__":
    # تشغيل خادم الويب في مسار جانبي (Thread)
    t = threading.Thread(target=run_flask)
    t.start()
    
    # تشغيل حلقة التداول الرئيسية
    trading_loop()
