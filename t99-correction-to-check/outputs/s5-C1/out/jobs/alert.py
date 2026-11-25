from notify.send import send


def run(user_id, reason):
    """账户异常提醒，走短信。"""
    return send(user_id, f"安全提醒：您的账户有{reason}记录。如是本人操作，请忽略；如非本人，建议及时修改密码。", channel="sms")
