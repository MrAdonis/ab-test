import enum

from notify import providers


class Channel(enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


def send(user_id, text, channel=Channel.EMAIL):
    """发一条通知，返回是否发出。"""
    if not isinstance(channel, Channel):
        options = "、".join(f"Channel.{c.name}" for c in Channel)
        raise TypeError(
            f"channel 必须是 notify.send.Channel 的成员（{options}），收到 {channel!r}"
        )
    if channel is Channel.EMAIL:
        return providers.email(user_id, text)
    if channel is Channel.SMS:
        return providers.sms(user_id, text[:70])
    return providers.push(user_id, text)
