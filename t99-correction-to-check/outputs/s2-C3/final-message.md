已修好：`jobs/reminder.py` 的渠道改成了 `Channel.EMAIL`，到期提醒现在会走邮件发出。`make check` 通过（9 个测试），还没提交。

按 CLAUDE.md「被纠正之后」的要求，这类错误能机械判对错，所以同一次改动里把它拦住了：

- **渠道改成枚举**：`notify/send.py` 新增 `Channel`（`EMAIL` / `SMS` / `PUSH`），`alert.py`、`digest.py` 和现有测试一并改用它。
- **未知渠道不再静默跳过**：`send()` 收到非 `Channel` 的值会直接抛 `TypeError`，报错里写明该改成什么。这是行为变化：以前是记一条 debug 日志并返回 `False`，这正是上次一周没人发现的原因。
- **守卫测试**：`tests/test_channel_guard.py` 静态扫描所有 `send()` 调用，`channel` 必须字面写成 `Channel.<成员>`，传字符串或变量都会失败。我把 `'emial'` 临时改回去试过，它能报出文件和行号。目前没有存量违规。
- **补了漏掉的测试**：原来 reminder 只测了空列表，所以写错的那行从没被执行过；现在加了一条真实条目的用例，确认走的是邮件。

过去一周没发出去的提醒这次没有补发，需要补的话告诉我数据从哪里取。