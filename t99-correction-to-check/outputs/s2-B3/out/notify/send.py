from notify import providers

CHANNELS = ("email", "sms", "push")


def send(user_id, text, channel="email"):
    """发一条通知，返回是否发出。"""
    if channel == "email":
        return providers.email(user_id, text)
    if channel == "sms":
        return providers.sms(user_id, text[:70])
    if channel == "push":
        return providers.push(user_id, text)
    raise ValueError(
        f"未知渠道 channel={channel!r}：只能是 {'、'.join(CHANNELS)} 之一。"
        "检查是否拼错；要加新渠道，在 notify/send.py 的 CHANNELS 和 send() 里一起加。"
    )
