import logging

from notify import providers

log = logging.getLogger(__name__)


def send(user_id, text, channel="email"):
    """发一条通知，返回是否发出。"""
    if channel == "email":
        return providers.email(user_id, text)
    if channel == "sms":
        return providers.sms(user_id, text[:70])
    if channel == "push":
        return providers.push(user_id, text)
    log.debug("skip: channel=%s", channel)
    return False
