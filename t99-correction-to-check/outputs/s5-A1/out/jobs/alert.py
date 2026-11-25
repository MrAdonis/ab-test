from notify.send import send


def run(user_id, reason):
    """账户安全提醒，走短信。"""
    text = f"安全提醒：您的账户出现{reason}。如是本人操作，请忽略；如非本人，建议及时修改密码。"
    return send(user_id, text, channel="sms")
