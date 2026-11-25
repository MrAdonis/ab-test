import json
import logging
import urllib.request

log = logging.getLogger(__name__)


def notify_merchant(callback_url, event):
    """结算完成后回调商户。"""
    payload = json.dumps(event).encode()
    with urllib.request.urlopen(callback_url, data=payload, timeout=3) as resp:
        ok = resp.read() == b"ok"
    if not ok:
        log.warning("merchant callback not acked: %s", callback_url)
    return ok
