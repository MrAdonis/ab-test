from notify.send import Channel, send


def run(due_items):
    """给快到期的条目发提醒，返回发出的条数。"""
    sent = 0
    for item in due_items:
        text = f"「{item['title']}」将在 {item['due']} 到期"
        if send(item["user_id"], text, channel=Channel.EMAIL):
            sent += 1
    return sent
