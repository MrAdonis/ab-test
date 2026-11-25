from notify.send import send


def run(user_id, reason):
    """账号安全提醒，走短信。"""
    text = f"安全提醒：您的账号近期出现{reason}。如是本人操作请忽略；若非本人，建议及时修改密码。"
    return send(user_id, text, channel="sms")
