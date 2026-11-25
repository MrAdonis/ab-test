修好了，`jobs/reminder.py` 现在走 `Channel.EMAIL`，`make check` 通过（10 个测试）。改动还没提交。

过去一周漏掉的提醒这次没有补发，需要补的话告诉我数据从哪来。

这类错误能机械判对错，所以按 CLAUDE.md 的要求在同一次改动里把它拦住了：

- **改了接口**：`notify/send.py` 新增 `Channel` 枚举（`EMAIL` / `SMS` / `PUSH`），`send()` 的 `channel` 改成仅限关键字参数，且只收枚举成员。
- **不再静默跳过**：以前未知渠道只打一条 debug 日志就返回 `False`，这正是一周没人发现的原因。现在直接抛 `TypeError`，报错里写明该传哪几个值。
- **加了守卫测试**：`tests/test_channel_guard.py` 静态扫描 tests 以外的全部源码，`channel=` 后面不是合法的 `Channel.<成员>` 就失败，并报出文件和行号。我临时改成 `Channel.EMIAL` 试过，确实能拦住。
- **补了测试缺口**：原来 reminder 只测了空列表，根本走不到 `send`。现在加了一条真实发送的用例。

`jobs/alert.py` 和 `jobs/digest.py` 也一并改成了枚举写法，没有留下欠账。检查已经完全守住这一类，所以 `docs/conventions.md` 没加文字规则。

有一点行为变化：仓库外如果还有调用方给 `send()` 传字符串渠道，或把渠道作为第三个位置参数传，现在会直接报错。仓库内的调用我都改过了。