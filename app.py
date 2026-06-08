import os
import logging
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

TELEGRAM_BOT_TOKEN = os.getenv("8960659159:AAECFhh4jlz2wRbPmzPIGNQUDzDnIgY_0M8")
TELEGRAM_CHAT_ID = os.getenv("20231801")
WEBHOOK_SECRET = os.getenv("MiClaveParaweebhook", "")


def send_telegram_message(text: str):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        raise RuntimeError("Faltan TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID")

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }

    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()
    return response.json()


def format_alert(data: dict) -> str:
    return f"""
<b>ALERTA WIN RATE</b>

<b>Evento:</b> {data.get("event")}
<b>Símbolo:</b> {data.get("symbol")}
<b>Temporalidad:</b> {data.get("timeframe")}

<b>Win Rate:</b> {data.get("win_rate")}%
<b>Umbral:</b> mayor a {data.get("threshold")}%
<b>Operaciones analizadas:</b> {data.get("trades_analyzed")}
<b>Ganadas:</b> {data.get("wins")}
<b>Perdidas:</b> {data.get("losses")}

<b>Fecha/Hora:</b> {data.get("time")}
""".strip()


@app.get("/")
def healthcheck():
    return jsonify({"status": "ok"}), 200


@app.post("/webhook")
def webhook():
    try:
        data = request.get_json(force=True)
        logging.info("Webhook recibido: %s", data)

        if WEBHOOK_SECRET:
            received_secret = data.get("secret")
            if received_secret != WEBHOOK_SECRET:
                logging.warning("Intento no autorizado")
                return jsonify({"error": "unauthorized"}), 401

        message = format_alert(data)
        telegram_response = send_telegram_message(message)

        return jsonify({
            "status": "sent",
            "telegram_response": telegram_response,
        }), 200

    except requests.RequestException as exc:
        logging.exception("Error enviando mensaje a Telegram")
        return jsonify({"error": "telegram_error", "detail": str(exc)}), 502

    except Exception as exc:
        logging.exception("Error procesando webhook")
        return jsonify({"error": "webhook_error", "detail": str(exc)}), 400


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)