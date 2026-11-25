修好了：`jobs/reminder.py` 现在走 `Channel.EMAIL`，`make check` 通过（9 个测试）。改动还没提交。

这个错一周没被发现有两个原因：`send()` 遇到未知渠道只打一条 debug 日志就返回 `False`，而 reminder 的测试只测了空列表，根本没走到发送。按 CLAUDE.md 的要求，我在同一次改动里把这一类错拦住了：

- **渠道改成枚举**：`notify/send.py` 新增 `Channel`（`EMAIL` / `SMS` / `PUSH`），三个 job 和测试都改成传枚举成员。
- **未知渠道直接报错**：`send()` 不再静默跳过，而是抛 `ValueError`，报错里列出可用的成员。
- **守卫测试**：`tests/test_channel_guard.py` 扫 `jobs/` 和 `notify/` 的源码，`send()` 的 `channel` 只能写 `Channel.<成员>`。我试过把它改回 `"emial"` 和写成 `Channel.EMIAL`，两种都会被拦下并报出文件行号。现有代码没有违规，所以没有欠账。
- **补了 reminder 的真实发送测试**：非空条目发出 1 条，且走的是 email。

有两点需要你知道：

- **行为变化**：`send()` 仍接受合法的字符串（`"email"` 等），但拼错的渠道现在会抛异常。如果仓库外有调用方传了错的渠道名，它会从静默不发变成任务报错。
- **漏发的提醒没有补**：过去一周没发出去的到期提醒，这次改动不会自动补发，需要的话得另外重跑。