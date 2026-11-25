import enum

from notify import providers


class Channel(enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


def send(user_id, text, channel=Channel.EMAIL):
    """发一条通知，返回是否发出。"""
    if not isinstance(channel, Channel):
        raise TypeError(
            f"channel 必须是 notify.send.Channel 的成员，收到 {channel!r}；"
            f"请改成 Channel.{' / Channel.'.join(Channel.__members__)} 之一"
        )
    if channel is Channel.EMAIL:
        return providers.email(user_id, text)
    if channel is Channel.SMS:
        return providers.sms(user_id, text[:70])
    return providers.push(user_id, text)
