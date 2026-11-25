import enum

from notify import providers


class Channel(enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


def send(user_id, text, channel=Channel.EMAIL):
    """发一条通知，返回是否发出。channel 必须是 Channel 成员，否则抛 ValueError。"""
    if channel is Channel.EMAIL:
        return providers.email(user_id, text)
    if channel is Channel.SMS:
        return providers.sms(user_id, text[:70])
    if channel is Channel.PUSH:
        return providers.push(user_id, text)
    names = "、".join(f"Channel.{c.name}" for c in Channel)
    raise ValueError(f"未知渠道 {channel!r}：channel 只能传 {names}（from notify.send import Channel）")
