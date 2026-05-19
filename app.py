from flask import Flask, request
import requests
import os

app = Flask(__name__)

BOT_TOKEN = os.getenv("8960659159:AAECFhh4jlz2wRbPmzPIGNQUDzDnIgY_0M8")
CHAT_ID = os.getenv("20231801")

@app.route("/webhook", methods=["POST"])
def webhook():

    data = request.json

    signal = data.get("signal", "N/A")
    ticker = data.get("ticker", "N/A")
    price = data.get("price", "N/A")
    timeframe = data.get("timeframe", "N/A")
    exchange = data.get("exchange", "N/A")

    message = f"""
📈 TradingView Alert

Señal: {signal}
Ticker: {ticker}
Precio: {price}
Temporalidad: {timeframe}
Exchange: {exchange}
"""

    telegram_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    requests.post(telegram_url, json=payload)

    return {
        "status": "success"
    }

@app.route("/")
def home():
    return "Webhook activo"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
