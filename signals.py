import requests
import time
import os
import re
from datetime import datetime, timedelta

# --- CREDENTIALS ---
raw_token = os.environ.get("TELEGRAM_TOKEN")
raw_chat_id = os.environ.get("CHAT_ID")

TELEGRAM_TOKEN = re.sub(r'[^\x00-\x7F]+', '', raw_token).strip()
CHAT_ID = re.sub(r'[^\x00-\x7F]+', '', raw_chat_id).strip()

# --- FOREX PAIRS TO TRACK ---
# Base currency is USD. We are tracking EUR, GBP, JPY, CAD, AUD
forex_pairs = ['EUR', 'GBP', 'JPY', 'CAD', 'AUD']

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    requests.post(url, json=payload)

def get_forex_signal(currency):
    # Get historical data for the last 60 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=60)
    
    start_str = start_date.strftime('%Y-%m-%d')
    end_str = end_date.strftime('%Y-%m-%d')
    
    url = f"https://api.frankfurter.app/{start_str}..{end_str}?from=USD&to={currency}"
    
    try:
        response = requests.get(url)
        data = response.json()
        rates = data['rates']
        
        # Extract just the exchange rates into a list, sorted by date
        dates = sorted(rates.keys())
        prices = [rates[date][currency] for date in dates]
        
        if len(prices) < 50:
            return None # Not enough data for a 50-day average
            
        # Calculate Moving Averages (SMA)
        sma_20 = sum(prices[-20:]) / 20  # Last 20 days
        sma_50 = sum(prices[-50:]) / 50  # Last 50 days
        
        current_price = prices[-1]
        
        # BUY / SELL LOGIC
        if sma_20 > sma_50:
            trend = "BUY (Uptrend)"
            emoji = "🟢"
        else:
            trend = "SELL (Downtrend)"
            emoji = "🔴"
            
        msg = (f"{emoji} FOREX SIGNAL: USD/{currency}\n"
               f"Signal: {trend}\n"
               f"Current Rate: {current_price:.4f}\n"
               f"20-Day Avg: {sma_20:.4f}\n"
               f"50-Day Avg: {sma_50:.4f}")
        
        return msg
        
    except Exception as e:
        print(f"Error fetching {currency}:", e)
        return None

print("Starting Forex Signal Bot...")
while True:
    print(f"Checking Forex market at {datetime.now().strftime('%H:%M')}...")
    for pair in forex_pairs:
        signal_msg = get_forex_signal(pair)
        if signal_msg:
            print(f"Sending signal for {pair}")
            send_telegram_message(signal_msg)
            time.sleep(2) # Small delay between messages
            
    print("Waiting 4 hours for next check...\n")
    time.sleep(14400) # 14400 seconds = 4 hours
