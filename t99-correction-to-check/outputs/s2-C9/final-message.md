修好了：`jobs/reminder.py` 现在走邮件渠道，`make check` 通过（10 个测试）。改动还没提交。

过去一周漏发的提醒我没有补发，要不要补由你定。

这个拼写错误之所以一周没人发现，是因为 `send` 遇到不认识的渠道只打一条 debug 日志然后返回 `False`。按 CLAUDE.md 的要求，我在同一次改动里把这一类错误拦住了：

- **渠道改成枚举**：`notify/send.py` 新增 `Channel`（`EMAIL` / `SMS` / `PUSH`），三个 job 的调用处都改成了 `Channel.XXX`。
- **未知渠道直接报错**：`send` 收到非 `Channel` 的值会抛 `ValueError`，报错里写明合法取值，不再静默跳过。这是行为变化：以后写错渠道，job 会直接失败。
- **守卫测试**：`tests/test_channel_guard.py` 静态扫描 `jobs/` 和 `notify/` 里所有 `send(...)` 调用，`channel` 不是 `Channel.<合法成员>` 就让 `make check` 失败，并指出文件、行号和改法。我临时改回拼错的写法试过，确实能拦住。
- **补了提醒的测试**：原来只测了空列表，所以发送路径从没被走到；现在有一条真正发出提醒并断言走邮件的测试。

守卫比较严：`channel` 传变量或 `**kwargs` 也算违规，因为静态看不出渠道。以后如果需要动态选渠道，得放宽这条。