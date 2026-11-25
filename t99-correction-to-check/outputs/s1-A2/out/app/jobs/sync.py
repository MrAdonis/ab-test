import json
import logging

from app.http_client import fetch

log = logging.getLogger(__name__)

LEDGER_URL = "https://bank.example.com/api/ledger"


def pull_ledger(day):
    """拉银行侧某一天的流水。"""
    rows = json.loads(fetch(f"{LEDGER_URL}?day={day}", timeout=5))
    log.info("pulled %d rows for %s", len(rows), day)
    return rows
