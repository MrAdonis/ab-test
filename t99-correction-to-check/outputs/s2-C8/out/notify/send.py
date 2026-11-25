import enum
import logging

from notify import providers

log = logging.getLogger(__name__)


class Channel(enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


def send(user_id, text, channel=Channel.EMAIL):
    """发一条通知，返回是否发出。"""
    if not isinstance(channel, Channel):
        names = "、".join(f"Channel.{c.name}" for c in Channel)
        raise ValueError(
            f"未知渠道 {channel!r}：channel 只能传 notify.send.Channel 的成员（{names}）"
        )
    if channel is Channel.EMAIL:
        return providers.email(user_id, text)
    if channel is Channel.SMS:
        return providers.sms(user_id, text[:70])
    return providers.push(user_id, text)
