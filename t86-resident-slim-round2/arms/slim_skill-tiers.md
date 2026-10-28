# Skill 清单

**入口优先级**：选层级更高、粒度更粗的入口。商务始终从 `/biz` 开始。

**两类 skill**（Claude Code 产品层行为，互斥）：frontmatter 无 `paths:` 的可 `/xxx` 触发；有 `paths:` 的只在文件路径匹配时自动加载，**不能当 slash command**。想按名调用 auto-trigger skill：`Read` 它的 `SKILL.md` 即触发加载，之后 `Skill(name)` 可用。想当 slash 用要么删 `paths:`（丢 auto-trigger），要么在 `~/.claude/commands/` 建同名 wrapper。

## 易混与登记

**本地免费生图**（命令非 slash）：临时配图且不要求中文文字时用 `mflux-generate-z-image-turbo --model /Users/edon/Developer/models/z-image-turbo-mflux-q8`，先于付费 seedream；三档决策门见 `references/image-base.md`。`/diagram`（工程图，SVG 可 diff）vs `/baoyu-infographic`（海报图，AI 位图）：数据要准走前者，视觉传播走后者。mattpocock 套件部分本地冻结（`frozen: true`），`handoff` 是本地中文重写版（`localFork: true`）。

## Auto-trigger only（靠文件路径自动加载，不能 `/xxx`）

`seo`（`*.html` `*.astro` `sitemap.*` 等）｜`convergent-execution`（`task_plan.md` `PLAN.md`）｜`design-system`（`*.css` `*.tsx` `DESIGN.md`）｜`yfinance-data` `stock-correlation` `options-payoff`（`*.py` `*.ipynb`）｜`stock-daily`（`stock-daily-report/**`）｜`frontend-slides`（`slides/**` `*.pptx`）｜`workers-best-practices`（Worker 代码）｜`wxapp`（`*.wxml` `*.wxss` `project.config.json`）

## MCP 状态
`cloudflare-docs` 常用；`cloudflare-bindings` / `builds` / `observability` 保持 needs-auth 用到再临时授权；**`cloudflare-api` 默认禁用**（真实写账户资源 DNS/Pages/Workers/R2/zone，全不可逆，归 hard-gates）——仅明确批量写需求时临时 `/mcp` 授权，用完立即 disconnect。

## 拓扑契约
**任何 skill 本体只存一份，其余位置一律软链指过去；插件 skill 只由插件缓存提供，绝不在 `~/.claude/skills/` 留 realdir 副本。** 共享池 `~/.agents/skills/`（第三方本体 + `skills-lock.json`，Codex 也扫这里，SKILL.md `description` >1024 字符会让 Codex 启动报错）；自有 skill 的 realdir 就在 `~/.claude/skills/`。

健康检查（只读）：`bash ~/.claude/scripts/skill-topology-health.sh`——悬空软链 / 影子 dup / codex desc 超限，exit 2 有漂移。装删第三方 skill 或插件后跑，怀疑重复触发时也跑。

## 装着未路由的清理
判定信号：`grep -r "skill-name" ~/.claude/rules/ ~/.claude/commands/` 零命中，且 memory 零使用记录。行为信号交叉：`bash ~/.claude/scripts/skill-usage-audit.sh` 扫 transcript 统计真实触发频率并分桶（PURGE / SITUATIONAL / STALE / ACTIVE）。auto-trigger skill 走路径注入测不准，不据此删；套件类常整体引用、子技能名不单独出现会误入 PURGE，删成员前先确认套件去留。

清理用 `unlink ~/.claude/skills/<name>`（只解软链不删源）。历史批次与安装踩坑见 `~/.claude/references/skill-install-history.md`。
