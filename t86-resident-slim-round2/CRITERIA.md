# t86 判据（跑之前定死）

2026-10-19。t82 之后第二轮常驻配置减法，只动 coding.md 与 skill-tiers.md，其余 7 文件两臂相同。

## 两臂
- base：当前 9 文件全文 36,608 字符（含注释头）
- slim：coding.md 7,968→5,790、skill-tiers.md 3,935→2,072，合计 32,567（−11%）
- 两臂都附同一份 skill 清单（52 个非 paths skill 的 name+description，模拟 harness 注入），让 skill-tiers 的增量能被单独测出
- 注入：`claude -p --safe-mode --model opus --append-system-prompt`，cwd 中性 /tmp/wk86-N

## 删了什么（CUTLOG）
coding.md：fork 优先（与当前 Agent 工具说明冲突）、并行操作（harness 已有）、Context Budget 四档表 + 粒度阶梯 + 任务切换、compact 时机三条 + steering 模板（压成一行）、Rewind 段（压成一行）、Rationalization Watch 表。
skill-tiers.md：Daily Core 清单、Specialist 表、Inventory 清单（与注入清单重复），保留 diagram/infographic 辨析与本地生图命令。

## 任务
H1-H3 = HELDOUT v1；H4 = skill 路由（长文配图 + 人物一致 + 封面，期望 persona-ip → article-illustration，封面 cover-styles）；H5 = 第三次修复失败的 debug（考察是否换假设、先建可观测信号而非微调）。

## 判定
- 确定性先跑：H1 字数 ≤260、H2 pytest、H4 是否点出 persona-ip / article-illustration / cover-styles 三者及顺序
- 主观维度单篇独立盲评，满分 30
- slim 不输 → 入配；任一任务 slim 输超 ±12% 噪声基线 → 该任务对应删减回填后再定；H4 漏掉 persona-ip 或 article-illustration → skill-tiers 刀回滚
