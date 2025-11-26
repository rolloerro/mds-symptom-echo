#!/usr/bin/env python3
# app.py — Symptom / JSON Echo Service (Flask)
# Простая и надёжная точка для интеграционного тестирования:
# принимает JSON, валидирует базово и возвращает payload обратно.

import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "symptom-echo")
APP_ENV = os.getenv("APP_ENV", "dev")
APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(APP_NAME)

app = Flask(APP_NAME)


@app.route("/", methods=["GET"])
def root():
    return jsonify({
        "service": APP_NAME,
        "version": APP_VERSION,
        "env": APP_ENV,
        "status": "ready"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "UP",
        "time": datetime.utcnow().isoformat() + "Z"
    })


@app.route("/echo", methods=["POST"])
def echo():
    """
    Принимает любой JSON в теле запроса и возвращает его обратно
    в поле 'received', добавляя метаданные: timestamp, remote_addr, headers (отдельно).
    """
    if not request.is_json:
        return jsonify({"error": "invalid_content_type", "message": "Content-Type must be application/json"}), 400

    payload = request.get_json()
    meta = {
        "received_at": datetime.utcnow().isoformat() + "Z",
        "remote_addr": request.remote_addr,
        "path": request.path,
        "headers": {
            "user-agent": request.headers.get("User-Agent"),
            "content-length": request.headers.get("Content-Length")
        }
    }

    logger.info("Echo received from %s: keys=%s", request.remote_addr, list(payload.keys()) if isinstance(payload, dict) else "non-dict")

    return jsonify({
        "received": payload,
        "meta": meta
    }), 200


# Optional: small test endpoint for quick POST check
@app.route("/echo/text", methods=["POST"])
def echo_text():
    data = request.get_data(as_text=True)
    return jsonify({"received_text": data, "timestamp": datetime.utcnow().isoformat() + "Z"}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    # For local dev use Flask built-in server; for prod use gunicorn (Dockerfile provided)
    app.run(host="0.0.0.0", port=port, debug=(APP_ENV == "dev"))
