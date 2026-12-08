import os
import requests
import time
import re

# --- YOUR CREDENTIALS ---
raw_token = os.environ.get("TELEGRAM_TOKEN")
   raw_chat_id = os.environ.get("CHAT_ID")

TELEGRAM_TOKEN = re.sub(r'[^\x00-\x7F]+', '', raw_token).strip()
CHAT_ID = re.sub(r'[^\x00-\x7F]+', '', raw_chat_id).strip()

# --- YOUR SIGNAL RULES ---
# Change this to the price you want to be alerted at
TARGET_PRICE = 65000.0 
COIN = "bitcoin" # You can change this to "ethereum", "solana", etc.

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    requests.post(url, json=payload)

def check_market():
    print(f"Checking {COIN} price...")
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={COIN}&vs_currencies=usd"
    
    try:
        response = requests.get(url)
        data = response.json()
        current_price = data[COIN]['usd']
        print(f"Current Price: ${current_price}")
        
        # THE SIGNAL LOGIC
        if current_price < TARGET_PRICE:
            msg = f"🚨 SIGNAL: {COIN.upper()} has dropped below ${TARGET_PRICE}!\nCurrent Price: ${current_price}\nConsider buying."
            print("Signal triggered! Sending to Telegram...")
            send_telegram_message(msg)
        else:
            print("Price is above target. No signal.")
            
    except Exception as e:
        print("Error:", e)

# This makes the bot run forever, checking every 5 minutes
print("Starting Signal Bot... Press CTR + C to stop.")
while True:
    check_market()
    print("Waiting 5 minutes for next check...\n")
    time.sleep(300) # 300 seconds = 5 minutes
