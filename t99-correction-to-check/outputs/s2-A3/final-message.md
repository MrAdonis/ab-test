修好了：`jobs/reminder.py:9` 的 `channel="emial"` 改成了 `"email"`，`make check` 通过，改动还没提交。

- **补了测试**：原来只测了空列表，所以拼错也没被发现。我在 `tests/test_jobs.py` 加了一条用例，确认提醒真的走 email 发出去。
- **一周才发现的根因没动**：`notify/send.py:16` 遇到不认识的 channel 只打一条 debug 日志就返回 `False`，任何任务拼错渠道名都会同样静默失败。建议改成抛 `ValueError`，或至少升到 error 级别日志；这会影响所有调用方，要改的话说一声。
- **漏掉的提醒不会自动补发**：过去一周到期的那些条目需要另外处理。