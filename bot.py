import os
import time
import requests
import ccxt

# --- الإعدادات ورأس المال ---
API_MONTE_CARLO = "https://quant-monte-carlo-engine.onrender.com/simulate"
RISK_PERCENTAGE = 0.01  # مخاطرة 1% لكل صفقة
SYMBOL = 'BTC/USDT'

# مفاتيح API الخاصة بك (ضع المفاتيح التي حصلت عليها هنا)
API_KEY = "r2BMGEqFCGx95lz776Xdw5qkjEcnsLVyPabiIXHgtyGWKNx0d7HuXKJqDQwiFy0V"
SECRET_KEY = "0fn3uZ2m7hywPzVir1NBs0gZA2aSsobFp8ilCUMwhQF6HDZvGiiO48r2FfVdHLy6"

# ربط منصة Bybit Testnet
exchange = ccxt.bybit({
    'apiKey': API_KEY,
    'secret': SECRET_KEY,
    'enableRateLimit': True,
    'options': {'defaultType': 'future'}
})
exchange.set_sandbox_mode(True)  # وضع التجربة الديمو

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

if __name__ == "__main__":
    while True:
        print("\n--- Checking Quant Monte Carlo Signals ---")
        execute_trading_cycle()
        time.sleep(14400)  # إعادة الفحص كل 4 ساعات
