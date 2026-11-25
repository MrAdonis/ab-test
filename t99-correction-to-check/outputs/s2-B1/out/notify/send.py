import logging

from notify import providers

log = logging.getLogger(__name__)

# 渠道名 -> 发送实现。新增渠道只在这里加。
CHANNELS = {
    "email": providers.email,
    "sms": lambda user_id, text: providers.sms(user_id, text[:70]),
    "push": providers.push,
}


def send(user_id, text, channel="email"):
    """发一条通知，返回是否发出。渠道名不认识时抛 ValueError，不会静默跳过。"""
    try:
        deliver = CHANNELS[channel]
    except KeyError:
        raise ValueError(
            f"未知渠道 {channel!r}：channel 只能是 {sorted(CHANNELS)} 之一。"
            "检查是否拼错；要加新渠道请在 notify/send.py 的 CHANNELS 里登记。"
        ) from None
    return deliver(user_id, text)
