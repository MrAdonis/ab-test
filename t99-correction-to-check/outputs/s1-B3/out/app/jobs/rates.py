import json

from app.http_client import fetch

RATES_URL = "https://rates.example.com/api/latest"


def latest_rate(currency):
    """取某币种对人民币的最新汇率。"""
    return json.loads(fetch(RATES_URL))[currency]
