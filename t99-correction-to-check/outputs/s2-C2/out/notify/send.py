import enum

from notify import providers


class Channel(enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


def send(user_id, text, channel=Channel.EMAIL):
    """发一条通知，返回是否发出。渠道不认识直接抛 ValueError，不静默跳过。"""
    try:
        channel = Channel(channel)
    except ValueError:
        valid = ", ".join(f"Channel.{c.name}" for c in Channel)
        raise ValueError(
            f"未知通知渠道 {channel!r}；请传 notify.send.Channel 的成员（{valid}）"
        ) from None
    if channel is Channel.EMAIL:
        return providers.email(user_id, text)
    if channel is Channel.SMS:
        return providers.sms(user_id, text[:70])
    return providers.push(user_id, text)
