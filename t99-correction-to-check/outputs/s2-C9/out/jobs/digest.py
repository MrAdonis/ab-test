from notify.send import Channel, send


def run(users, summary):
    """每周摘要，走 App 推送。"""
    return sum(1 for uid in users if send(uid, summary, channel=Channel.PUSH))
