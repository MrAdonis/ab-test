# REPORT-RULES — 写 REPORT 结论段前过两条

每个 t 的 `REPORT.md` 在给 KEEP / REJECT 之前，先按下面两条整理证据。和 `GRADER.md`（跑之前查打分器）、`HELDOUT.md`（跑之后查回归）是同一条链上的第三道。

## 1. 单次缺陷算噪声

一臂在 k 次重复（或 k 个任务）里只出现 1 次的缺陷，记进「观察」段，不作为改规则的依据。要动手改 rules/skill，缺陷得跨基线复现：同一 t 内 ≥2 次，或另一个 t / HELDOUT 里再出现一次。

- 只出现一次又确实严重（安全、数据丢失）的，照样记，单开「待复现」行写清复现条件，下个相关 t 专门测
- 打分器判出的孤立 false 先按 `GRADER.md`「已知抓不到的」读产出复核，确认是真缺陷才进这里计次

## 2. 每条改动标去向

REPORT 末尾列出本 t 动过的每一条规则/段落，逐条标三选一，并附一行轨迹证据（哪份产出、哪个分数或断言）：

| 改动 | 去向 | 证据 |
|------|------|------|
| coding.md 删 Context Budget 表 | kept | H3 slim 25 / base 23；H1-H5 无项回落 >1 分 |
| <规则 B> | revised | <改写前后同一断言的结果> |
| <规则 C> | dropped | <两臂差值，落在 ±12% 噪声内> |

`kept` = 原样入配；`revised` = 改写后入配（写清改了什么）；`dropped` = 不入配，同时按 `~/.claude/CLAUDE.md` Verification 节记负结论。整体 KEEP 但某条 dropped 的，入配时只带 kept/revised 的条目。没有证据列的行视为未验证，不许标 kept。

## 不适用

单变量、只动一处的 t——整份 REPORT 的结论就是那一条的去向，不必再列表。

## 溯源

2026-10-19 建。来自 Harness²（Propose–Probe–Compose）的两处做法：缺陷要在多个基线上复现才进 Compose；每条编辑带 kept/revised/dropped 与轨迹。评估结论见 memory `reference_harness2_verdict`。触发痛点：t86 一次动了 coding.md + skill-tiers.md 共七处，REPORT 只给整体 112 对 118，事后分不清哪刀有贡献。

未 AB——流程约定没法用 AB 测。回滚条件：连续 5 个多处改动的 t，逐条标注都没改变整体结论，降为可选。
