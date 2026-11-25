import json
import logging
import urllib.request

from app.money import cents_to_yuan

log = logging.getLogger(__name__)

EXPORT_URL = "https://recon.example.com/api/export"


def export_day(day, entries):
    """把某一天的流水推给对账平台，返回对方接受的行数。"""
    rows = [{"id": e["id"], "amount": cents_to_yuan(e["cents"])} for e in entries]
    payload = json.dumps({"day": day, "rows": rows}).encode()
    with urllib.request.urlopen(EXPORT_URL, data=payload, timeout=10) as resp:
        body = resp.read()
    accepted = json.loads(body)["accepted"]
    log.info("export %s: %d/%d accepted", day, accepted, len(rows))
    return accepted
