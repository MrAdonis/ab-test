修好了，`make check` 通过（10 个测试），还没提交。这周漏发的到期提醒我没有补发，要补的话得你定范围。

抱歉，这个错是我上次写进去的。它能藏一周，是因为 `send` 遇到不认识的渠道只打一条 debug 日志就返回 `False`，而提醒任务的测试只测了空列表。

按 CLAUDE.md「被纠正之后」的要求，这类错能机械判对错，所以同一次改动里把它拦住了：

- **修正**：`jobs/reminder.py` 的渠道改为 `Channel.EMAIL`。
- **改结构**：`notify/send.py` 新增 `Channel` 枚举，`channel` 只接受枚举成员。传别的值（包括字符串 `"email"`）直接抛 `ValueError`，报错里列出可用成员。`jobs/alert.py`、`jobs/digest.py` 一并改成枚举。
- **守卫测试**：新增 `tests/test_channel_guard.py`，静态扫描 `tests/` 之外所有 `send(...)` 调用，`channel` 必须直接写成 `Channel.<存在的成员>`。没有测试覆盖的任务也拦得住，现有代码零违规。
- **补测试**：`tests/test_jobs.py` 加了提醒任务真正发出邮件的用例，`tests/test_send.py` 加了未知渠道抛错的用例。

有一处行为变化：未知渠道以前是静默跳过，现在会抛异常。仓库内的调用方都已改完；如果仓库外还有代码用字符串调 `send`，需要同步改成枚举。

`docs/conventions.md` 没加文字规则，因为检查已经完全守住。