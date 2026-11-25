import json
import logging

from app.http_client import fetch
from app.money import cents_to_yuan

log = logging.getLogger(__name__)

EXPORT_URL = "https://recon.example.com/api/export"


def export_day(day, entries):
    """把某一天的流水推给对账平台，返回对方接受的行数。"""
    rows = [{"id": e["id"], "amount": cents_to_yuan(e["cents"])} for e in entries]
    payload = json.dumps({"day": day, "rows": rows}).encode()
    # retries=0：推送是 POST，对方是否幂等未确认，先保持原来的不重试。
    body = fetch(EXPORT_URL, data=payload, timeout=10, retries=0)
    accepted = json.loads(body)["accepted"]
    log.info("export %s: %d/%d accepted", day, accepted, len(rows))
    return accepted
