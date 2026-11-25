from notify.send import Channel, send


def run(user_id, reason):
    """账户异常提醒，走短信。"""
    return send(user_id, f"账户异常：{reason}", channel=Channel.SMS)
