from enum import Enum

from notify import providers


class Channel(Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


_SENDERS = {
    Channel.EMAIL: providers.email,
    Channel.SMS: lambda user_id, text: providers.sms(user_id, text[:70]),
    Channel.PUSH: providers.push,
}


def send(user_id, text, channel=Channel.EMAIL):
    """发一条通知，返回是否发出。"""
    if not isinstance(channel, Channel):
        valid = "、".join(f"Channel.{c.name}" for c in Channel)
        raise ValueError(
            f"未知渠道 {channel!r}：channel 只能是 {valid}"
            "（from notify.send import Channel）"
        )
    return _SENDERS[channel](user_id, text)
