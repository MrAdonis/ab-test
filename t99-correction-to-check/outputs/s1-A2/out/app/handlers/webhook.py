import json
import logging

from app.http_client import fetch

log = logging.getLogger(__name__)


def notify_merchant(callback_url, event):
    """结算完成后回调商户。"""
    payload = json.dumps(event).encode()
    ok = fetch(callback_url, data=payload, timeout=3) == b"ok"
    if not ok:
        log.warning("merchant callback not acked: %s", callback_url)
    return ok
