from notify.send import send


def run(user_id, reason):
    """账户异常提醒，走短信。"""
    return send(user_id, f"安全提醒：检测到您的账号有{reason}。如是本人操作请忽略；如非本人，建议及时修改密码。", channel="sms")
