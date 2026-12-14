# Wiki 生命周期

**Wiki = 跨项目共享知识层。** 项目特定信息留在各自 memory（`~/.claude/projects/*/memory/`）和 HANDOFF.md，跨项目通用知识蒸馏到 `~/Documents/brain/01-Wiki/`。分流：「FleetOS-HK 的 WebSocket 配置是 X」→ 项目 memory；「Cloudflare proxy 后 WebSocket 会被 idle timeout 断开」→ wiki；「用户偏好直接给命令不绕快捷键」→ 全局 memory。

## 蒸馏

**触发**（满足任一）：debug 找到根因且不限于当前项目 / 技术选型的取舍逻辑对其他项目有参考 / 发现跨项目模式或反模式 / 工具框架的非显而易见用法 / 工作流改进被验证有效。

**不触发**：纯执行类（改文案、调样式、跑命令）、项目特定临时状态（→ HANDOFF.md）、只对当前项目有用（→ 项目 memory）、已有 wiki 页覆盖（→ 更新已有页）、本次无新认知。

写入 `_inbox/{topic}-{date}.md`，frontmatter 含 `title / sources / updated / type / tags / status: inbox`，正文分「发现 / 关键细节 / 适用场景 / 关联」。关联部分标注涉及的项目，形成跨项目隧道——进入新项目遇到 wiki 已覆盖的问题（debug 僵局、技术选型）先查 wiki 再动手；在项目 B 发现需要补充的边界情况直接回写 wiki 页，不另写项目 memory。

inbox 是草稿，不更新 index.md。用户定期 review：通过 → 移正式分区 + 更新 index.md + 加 wikilinks；不通过 → 删除或合并。

`/handoff` 时自动检查是否有候选，主动提示但不强制，用户说"不用"则跳过不追问。

## Supersession（知识替换）

更新 memory 时区分**补充**（扩展旧信息、核心主张不变 → 直接编辑）和**替代**（否定旧信息核心主张 → 走流程）：新文件加 `supersedes: old.md`，旧文件加 `superseded_by: new.md` + confidence 降 low，MEMORY.md 旧条目追加标记。读到带 `superseded_by` 的 memory 跳转到替代文件。

综合性 memory 只有被否定的**那条主张**需要 supersession——优先拆出被否定的部分单独建新文件，而非整文件替换。

## 编辑纪律

- **少而准**：改 rules/skill/CLAUDE.md 时单次只动几处，且**必须能说出这次删了什么**。一次改动里只有新增、零删除 → 默认判定为堆料，停下重审"这条真的不能合进已有段落吗"
- **Bounded edit**：一次只改一个相关簇，改完过验证门再改下一处。大批量编辑 = 高方差，出问题无法归因
- **被拒编辑记负反馈**：每次回滚/否决的改动单独记一行（改了什么、为什么没提升），落点是对应 skill 的 `## Gotchas` 或 `*_rejected.md` memory（`confidence: high`，被验证的负结论比正结论更稳）。能提炼出"这类方向不值得再探"的显式写出方向级结论，防换个皮重试同方向
- **存量回测**：验证门是单向棘轮，只在"加规则"那刻验证一次，之后规则永久驻留。但 baseline 在涨，针对旧 baseline 弱点测出的规则会衰减成噪声。**退役触发 = 底模大版本跳变**，在这个节点回测 margin 最小的几条，重测翻盘则走 supersession 退役

验证门本身（「外部改动必须 AB test，无提升则回滚」）的权威版在 `~/.claude/CLAUDE.md` 的 Verification 节，本文件不重复。

## Fast/Slow 边界

- **slow-state**（慎改，走上面纪律）：`rules/`、`brain/01-Wiki/` 正式分区
- **fast-state**（随时覆写）：`round-state.md`、`candidates.md`、`HANDOFF.md`、`_inbox/`
- **不变量**：fast-state 的内容不得直接写入 slow-state——必须经过提炼/验证（candidates → memory 走三色晋升；_inbox → 正式分区走 review）。绕过晋升直接把临时观察塞进 rules = 违反边界

## Lint

`bash ~/.claude/scripts/wiki-lint.sh` 扫健康状态：孤立页 / 缺失 wikilink（error）/ `updated` 超 180 天 / frontmatter 缺字段（error）/ 超 200 行 / inbox 积压。只输出修复建议，不自动改文件。处理完 wiki 内容后主动跑一次。
