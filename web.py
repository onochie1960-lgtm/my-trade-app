import os
from flask import Flask, render_template_string
import psycopg2

app = Flask(__name__)

# PASTE YOUR NEON URL HERE. 
# IMPORTANT: If your URL has "&channel_binding=require" at the very end, DELETE that part!
DB_URL = os.environ.get("DB_URL")
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>My Trade Journal</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: Arial, sans-serif; background-color: #121212; color: white; padding: 20px; }
        .card { background: #1e1e1e; padding: 15px; margin-bottom: 15px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
        h1 { color: #4CAF50; text-align: center; }
        h2 { color: #bb86fc; margin-top: 0; }
        ul { list-style-type: none; padding: 0; }
        li { padding: 8px 0; border-bottom: 1px solid #333; }
        .win { color: #4CAF50; }
        .loss { color: #f44336; }
    </style>
</head>
<body>
    <h1>📊 Trade Dashboard</h1>

    <div class="card">
        <h2>Latest Closed Trades</h2>
        <ul>
        {% for trade in trades %}
            <li>
                <strong>{{ trade[1] }}</strong> : 
                <span class="{% if trade[3] %}win{% else %}loss{% endif %}">
                    ${{ trade[2] }}
                </span>
            </li>
        {% endfor %}
        </ul>
    </div>

    <div class="card">
        <h2>Latest Crypto Price</h2>
        <p>BTC/USDT: ${{ btc_price }}</p>
    </div>

    <div class="card">
        <h2>Forex Rates</h2>
        <ul>
        {% for fx in forex %}
            <li>{{ fx[1] }} : {{ fx[2] }}</li>
        {% endfor %}
        </ul>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        
        cur.execute("SELECT * FROM closed_trades ORDER BY id DESC LIMIT 5;")
        trades = cur.fetchall()
        
        cur.execute("SELECT price FROM coin_prices ORDER BY id DESC LIMIT 1;")
        btc_row = cur.fetchone()
        btc_price = btc_row[0] if btc_row else "N/A"
        
        cur.execute("SELECT * FROM forex_rates ORDER BY id DESC LIMIT 3;")
        forex = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return render_template_string(HTML_TEMPLATE, trades=trades, btc_price=btc_price, forex=forex)
        
    except Exception as e:
        return f"<h1>Error</h1><p>{e}</p>"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
