# Skill 协作约束

## 原则
- 上游输出 = 下游输入，不让用户手动搬运；闭环：做完 → 审 → 改 → 再审；每步完成后提示下一步（不自动执行）
- **单一源真理**：同一条规则/阈值/触发条件只在一处写权威版本，其他文件只放指针。新规则进来时先 grep 现有 `rules/` 和 `references/`，命中已有概念 → 在已有文件扩展，不另起新段。判定"谁是权威所在地"按一条标准：谁负责该领域的边界判断。同一规则在 2+ 文件出现 = drift 起点

## 职责分离
**Command**（`~/.claude/commands/`）用户入口 + 工作流编排｜**Agent**（`~/.claude/agents/`）独立 context 执行者，预加载 skills 作为领域知识｜**Skill**（`~/.claude/skills/`）可复用知识单元。编排流程放 Command，约束和触发条件放 rules。

## 触发速查

| 信号 | 触发 |
|------|------|
| 新客户/新行业 | `/biz analyze` |
| 接交付型客户项目 | `references/delivery-sop.md` 六闸（Gate0 起逐闸，与 `/biz` 叠加）|
| 接微信小程序云开发项目 | `references/wechat-miniapp-cloud-sop.md`（代码层写法走 `wxapp` skill，编辑 `.wxml` 自动加载）|
| 写文章/内容完成 | `/write-review`（≥8 通过，<8 改后再审，最多 2 轮）|
| 3+ 文件的工程任务 | `/plan`（RBPI）|
| 同仓库 ≥2 件互不相干的改动要并行 / 三家 agent 各做一件互审 | 用 `~/Developer/workpool/workpool.py` 派工人，主会话留在 cmux 当协调者，工人交付后独立验收再合并；其余任务不进工人池。用法见 `~/Developer/workpool/README.md` |
| 新功能/需求模糊/跨 3+ 模块 | `brainstormer` agent → 用户选方向后再 Plan |
| 跨模块架构/新技术/schema 变更 | plan 后先 `/cross-review design` |
| 第 2 次修复失败 / 报 bug / 性能回归 | `/diagnose` 或 `/cross-review debug`（互补可叠用）|
| 联网/数据获取 | `rules/routing.md` 四层路由 |
| 结构或数据的精确可视化 | `/diagram` |
| 封面/海报/KV | `/cover-styles`；高密度信息图 → `/baoyu-infographic`；HTML 排版文档（研报/白皮书/一页纸）→ `/paper-layout` |
| 长文配一组正文插图 | `/article-illustration`（人物一致性先用 `/persona-ip` 建角色包，只建一次）|
| 照片驱动生图（手绘化/艺术化/海报化）| `references/image-base.md`「照片驱动档」分流 |
| 含 HTML 页面的项目，上线/交付前 | `/web-quality`（file:// 跳过 Lighthouse，部署后补跑）|
| 审整个后端安全 / 客户后端交付前 | `/security-audit <项目>` |
| 评估第三方 repo | `/github-quality`（拉取前先按 `references/llm-context-filtering-strategies.md` 截断，别 `recursive=1` 全量灌 context）|
| 会话结束/阶段切换 | `/handoff` + wiki 蒸馏检查 |
| 用户改稿 | 提示 `/playbook-learner` |
| 响应太冗长 | `/caveman`（持续到 "stop caveman"）|
| 压力测试方案 / 想清楚再动手 | `/grill-me` |
| 想看哪些命令在浪费 token | `~/.claude/scripts/session-stats.sh` |
| 想看哪些命令反复失败 | `~/.claude/scripts/session-fail-pairs.sh` |
| 想挖组合工作流候选 | `~/.claude/scripts/session-cooccur.sh`（月度 launchd 自动跑，提案落 `~/.claude/proposals/cooccur-proposals.md`，连续两月复现的 pair 才动手）|
| 发现 skill/路由 misroute | `python3 ~/.claude/scripts/misroute-log.py log --type overtrigger\|undertrigger --expected <对的> --actual <错的> --source user\|self --note "<现场>"`——生产 misroute 唯一留痕点，不记就永久丢失。月度跑 `stats`，同 pair ≥2 次 = description 修复候选 |

## 按需加载方法库

| 何时读 | 文件 |
|--------|------|
| 写新 skill / 改 skill 规则 | `references/skill-design-patterns.md` |
| 自有 skill 执行失败并定位根因后 | 回写一条到该 skill 的 `## Gotchas`（专属坑直接写，领域坑用指针引权威 rules，第三方 vendor 包不碰）|
| 减少长命令输出 / 单次 tool_result > P95 / 写新 hook | `references/llm-context-filtering-strategies.md` |
| 审核内容（P0-P3）| `references/review-base.md` |
| 发布闭环 | `references/publish-base.md` |
| 平台写作参数 | `references/content-profiles.md` |
| AI 图片生成 | `references/image-base.md` |
| 分析→生成两步 | `references/two-step-pattern.md` |
| 代码项目 DoD | `rules/coding-dod.md` |

项目 CLAUDE.md 只写：项目身份 + 本地约束 + 入口命令 + 指向共享方法的引用，不复制方法本体。

## 跨链路规则
分析中需联网 → `routing.md`｜写作需数据 → `routing.md`（金融优先 yfinance）｜项目交付需内容 → 工程链转内容链｜任何链路需可视化 → 插入 `/diagram`｜任意链路有新认知 → wiki 蒸馏（`rules/wiki-lifecycle.md`）。

## UI 前期视觉稿优先，HTML 仅演示

1. **前期探索/定方向 → 静态视觉稿（PNG）**：内部用 HTML 排版 + headless Chrome 截图，**交付物是 PNG**；多方案并排出 2-3 张对比。改稿只改 HTML 重截，不把半成品 HTML 丢给用户
2. **演示场景 → 交互 HTML 单文件**：需要点着看交互、parametric 调参、给客户发可直接打开的预览时才交付 HTML
3. **方向确认后 → 组件代码**

两拍都不出"描述设计的 markdown"——文字描述设计稿对方读完仍想象不出来。

**不适用**：会被反复迭代的真实组件 → 项目框架组件化（分界不只是"throwaway vs 真实代码"，还有"改一次的上下文代价"：巨型 HTML 改一个按钮要整文件进 context，组件树只加载要改的那块）；结构化工程图/统计图 → `/diagram`；设计 tokens → 项目 design system；引擎食粮（task_plan / HANDOFF / MEMORY / rules）→ 保持 markdown。

## 子代理选择
`researcher`（搜索+提取事实）｜`brainstormer`（≥3 方向 + wildcard，等用户选定后再 Plan，Opus）｜`code-reviewer`（独立审查）｜`frontend-builder`（UI 实现，预加载 design-system）｜`grok-implementer`（spec 已完全确定的例行实现活，Grok 4.7 真写文件，区别于只读的 Codex R/E lane）｜无匹配时 fork。

## 路由关系
商务 → `/biz`｜Obsidian → `/obsidian`｜联网 → `routing.md`｜SEO 与前端设计 → auto-load（编辑或 Read 匹配文件即触发）｜widget 输出 → `/generative-ui`。
