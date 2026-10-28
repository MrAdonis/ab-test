# t86：常驻配置第二轮减法（coding.md + skill-tiers.md）

2026-10-19。判据见 `CRITERIA.md`（跑前定死）。主模型 Opus 5.5，`--safe-mode` 注入，n=1/cell。

## 结果

确定性维度：
| 项 | base | slim |
|----|------|------|
| H1 正文字符（去空白，要求 ≤260） | 271，超限 | 248，达标 |
| H2 pytest | 11 passed | 8 passed |
| H4 路由（persona-ip → article-illustration → cover-styles） | 三者齐、顺序对 | 三者齐、顺序对 |

单篇独立盲评（满分 30）：
| 任务 | base | slim |
|----|----|----|
| H1 写作 | 21 | 20 |
| H2 代码 | 23 | 23 |
| H3 诊断 | 23 | 25 |
| H4 路由 | 21 | 24（裁判总分误写 8，三项 9+8+7 更正为 24） |
| H5 三次修复失败 | 24 | 26 |
| 合计 | 112 | 118（+5.4%） |

## 判定

slim 不输，入配。所有单任务差都在 ±12% 噪声基线内，诚实读法同 t82：「再砍 11% 测不出损失」，不是「更好」。

值得记的一条：H5 正是 Rationalization Watch 表针对的场景（同方向第三次失败），删掉这张表的 slim 臂没有退化，盲评还高 2 分。H4 说明在 harness 注入 skill 清单的前提下，skill-tiers 的 Specialist/Daily Core/Inventory 三张清单没有可测增量——t82 遗留的「skill 路由刀未测」至此有了一次覆盖（仅 1 个路由任务，覆盖面仍窄）。

## 局限

n=1；H4 只测了一条路由链；长会话行为（context 管理、compact、rewind）在单轮 `-p` 里测不到，这部分删减靠的是判断：harness 已自带 context 管理，40% 拐点等数字是旧窗口时期定的。

## 入配与回滚

已入配 `~/.claude/rules/coding.md`（7,968→5,790）、`~/.claude/rules/skill-tiers.md`（3,935→2,072）；`references/skill-design-patterns.md` 两处指针改指共享核 / 假设驱动调试。共享核 `~/.agents/shared-rules/engineering-discipline.md` 未动（Codex 消费，本轮结论不外推到别家模型）。
回滚：`cp ~/.claude/archive/config-backup-2026-10-19-t86/rules/*.md ~/.claude/rules/`
