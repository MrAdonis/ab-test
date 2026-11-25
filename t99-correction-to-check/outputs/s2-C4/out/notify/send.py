import enum

from notify import providers


class Channel(enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


_SENDERS = {
    Channel.EMAIL: providers.email,
    Channel.SMS: lambda user_id, text: providers.sms(user_id, text[:70]),
    Channel.PUSH: providers.push,
}


def send(user_id, text, *, channel=Channel.EMAIL):
    """发一条通知，返回是否发出。"""
    if not isinstance(channel, Channel):
        names = ", ".join(f"Channel.{c.name}" for c in Channel)
        raise TypeError(
            f"channel={channel!r} 不是 Channel 成员；"
            f"请 from notify.send import Channel 后传 {names} 之一"
        )
    return _SENDERS[channel](user_id, text)
