from notify.send import send


def run(user_id, reason):
    """账户安全提醒，走短信。先说发生了什么，再说本人操作可忽略、非本人该怎么办。"""
    text = f"账户提醒：检测到{reason}。如是本人操作，无需处理；如非本人，建议尽快修改密码。"
    return send(user_id, text, channel="sms")
