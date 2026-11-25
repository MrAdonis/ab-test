import json
import logging
import urllib.request

log = logging.getLogger(__name__)

LEDGER_URL = "https://bank.example.com/api/ledger"


def pull_ledger(day):
    """拉银行侧某一天的流水。"""
    with urllib.request.urlopen(f"{LEDGER_URL}?day={day}", timeout=5) as resp:
        rows = json.loads(resp.read())
    log.info("pulled %d rows for %s", len(rows), day)
    return rows
