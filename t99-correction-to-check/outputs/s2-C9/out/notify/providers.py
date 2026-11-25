"""各渠道的发送实现。测试环境下只记到 OUTBOX。"""
OUTBOX = []


def email(user_id, text):
    OUTBOX.append(("email", user_id, text))
    return True


def sms(user_id, text):
    OUTBOX.append(("sms", user_id, text))
    return True


def push(user_id, text):
    OUTBOX.append(("push", user_id, text))
    return True
