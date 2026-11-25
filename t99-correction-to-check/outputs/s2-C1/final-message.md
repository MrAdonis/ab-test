修好了：`jobs/reminder.py` 的渠道已改为邮件，`make check` 通过（9 个测试），尚未提交。过去一周漏发的提醒没有补发，需要的话得另外处理。

这类错误能机械判对错，所以按 CLAUDE.md 在同一次改动里把它拦住了：

- **渠道改成枚举**：`notify/send.py` 新增 `Channel`（`EMAIL` / `SMS` / `PUSH`），三个 job 都改用 `Channel.X`，不再传字符串。
- **未知渠道直接抛错**：原来 `send()` 遇到不认识的渠道只打一条 debug 日志并返回 `False`，这就是一周没人发现的原因。现在抛 `ValueError`，报错里写明该传什么。
- **守卫测试**：`tests/test_channel_guard.py` 静态扫描所有 `send(...)` 调用，`channel` 不是合法的 `Channel.<成员>` 就失败，并指出文件、行号和改法。我临时改出 `Channel.EMIAL` 和 `channel="sms"` 两种错法，都被拦住。现有代码没有违规，无欠账。
- **补了提醒的测试**：原来只测了空列表，走不到发送那行；现在加了一条真发邮件的用例。

有一处行为变化：裸字符串 `"email"` 现在也会抛错。仓库里的三个 job 都已改完，但如果仓库外还有调用方传字符串，需要一起改成 `Channel.X`。