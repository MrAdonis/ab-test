修好了：`jobs/reminder.py` 现在走 `Channel.EMAIL`，`make check` 通过（9 个测试），未提交。

按 CLAUDE.md「被纠正之后」的要求，这类错误能机械判定，所以同一次改动里把它拦住了：

- **改接口**：`notify/send.py` 新增 `Channel` 枚举（`EMAIL` / `SMS` / `PUSH`），`send()` 只接受枚举成员。
- **行为变化**：传入非 `Channel` 的值现在直接抛 `TypeError`，报错里写了该改成什么。原来是打一条 debug 日志后返回 `False`，这正是一周没人发现的原因。
- **守卫测试**：`tests/test_channel_guard.py` 静态扫描 `jobs/` 和 `notify/` 里所有 `send()` 调用，`channel` 必须直接写成 `Channel.<成员>`，没被测试跑到的调用也拦得住。我把 `'emial'` 临时放回去试过，它确实报错并指出了位置。
- **清掉已有写法**：`jobs/alert.py` 和 `jobs/digest.py` 原来也是字符串，一并改成枚举，没有留欠账。
- **补测试**：原来的提醒测试只传空列表，根本没走到发送那行；新增了一条真正发出邮件的用例，以及一条未知渠道会抛错的用例。

守卫测试连变量也不允许（`channel=some_var` 会被拒）；以后如果需要动态选渠道，得放宽这条。

过去一周漏掉的提醒我没有补发，要不要补由你决定。