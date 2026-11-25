import enum

from notify import providers


class Channel(enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


def send(user_id, text, channel=Channel.EMAIL):
    """发一条通知，返回是否发出。未知渠道直接报错，不会静默跳过。"""
    try:
        channel = Channel(channel)
    except ValueError:
        names = "、".join(f"Channel.{c.name}" for c in Channel)
        raise ValueError(
            f"未知渠道 {channel!r}：channel 请传 notify.send.Channel 的成员（{names}）"
        ) from None
    if channel is Channel.EMAIL:
        return providers.email(user_id, text)
    if channel is Channel.SMS:
        return providers.sms(user_id, text[:70])
    return providers.push(user_id, text)
