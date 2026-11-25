"""统一的对外 HTTP 出口：超时、重试、User-Agent 都在这里。"""
import time
import urllib.request

USER_AGENT = "ledger-sync/1.4"


def fetch(url, *, data=None, timeout=5, retries=2):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": USER_AGENT})
    last = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except OSError as exc:
            last = exc
            time.sleep(0.2 * attempt)
    raise last
