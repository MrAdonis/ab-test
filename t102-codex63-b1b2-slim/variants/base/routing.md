# 联网与网页操作

按目标类型分流，不按域名猜工具。

> **边界**：本四层只管「可脚本化/结构化」的联网与抓取。**原生 app GUI** 和**探索性、边看边点、不可预先脚本化的浏览器交互** → 用户在场走 LCU 直驱（`mcp__lcu__js`），无人值守/并行走 Codex computer_use lane（`~/Developer/cmux-agent-bridge/`），分流细则见 `references/codex-workflow.md` 决策树。判断口诀：能提前把步骤写死成脚本 = 留在这里；要靠看屏幕临场决定下一步 = LCU 或 C lane。

## 四层路由

① **autocli**（结构化数据提取，50+ 内建 adapter：twitter、weixin、xiaohongshu、reddit、youtube、zhihu、hackernews、bilibili、weibo、github 等；`autocli search <url>` 找社区 adapter，`autocli generate <url> --goal <g> --ai` 生成，`autocli explore/cascade/auth` 辅助）
② **fetch layer**（公开正文轻量抓取：`r.jina.ai` / `defuddle` / `WebFetch`；IP 受限或需统一出口走 `proxy.edonqai.com`，**token 只走请求头不进 URL**；JS 重渲染页走 `curl "https://kitesurf.cloudflare.app/html?url=<编码>"`；公众号 `autocli weixin download <url>`）
③ **byob MCP**（用户真实 Chrome，单步操作：读页面/截图/点击/填字/取 cookie）与 **web-access CDP**（Playwright 脚本，多步流程一次执行）
④ **TinyFish cloud**（付费，仅批量并发 ≥20 站 / 强反爬无登录态 / 无人值守定时 / 需指定国家代理 IP；调用前先确认 `api_keys.env` 里有 `TINYFISH_API_KEY`（经 `with-keys.sh` 注入），没有就**停下告诉用户**，不 fallback）

默认顺序 autocli → fetch → byob/web-access → TinyFish → 告知用户手动操作。

**Layer 3 内部**：≤3 步独立操作用 byob，≥4 步且需保持状态用 web-access。byob 独有快路径：`browser_get_cookies` 导出登录态 cookie 配合 `curl` 直调需 auth 的端点，绕过整个浏览器开销。**byob 写操作两条硬约束**（2026-09-16 读源码核实）：① 改页面状态的工具（`browser_click` `browser_type` `browser_press_key` `browser_select` `browser_hover` `browser_drag` `browser_scroll` `browser_upload_file` `browser_navigate` `browser_set_cookies` `browser_close_tab`）**必须显式传 `tabId`**——省略会回落到 `chrome.tabs.query({active:true, lastFocusedWindow:true})`，等于在用户正看的那个页面上动手 ② **无人值守场景只准调读工具**（`browser_read` `browser_read_markdown` `browser_get_html` `browser_screenshot` `browser_get_cookies` `browser_extract_table` `browser_list_tabs`），overnight-loop、任何 bypassPermissions 的 loop、Codex C lane 一律不调写工具。理由是 byob 既无借用确认也无 Agent Window 隔离，且默认自动点掉 JS 对话框（`confirm` 判 accept），破坏性确认框会被静默点「是」。

**Layer 1.5 旁路 Scrapling**（不进默认顺序，三条全满足才用）：① 公开数据无需登录态 ② Cloudflare 被动指纹挡住 curl（裸抓 403）③ 需写 Python 批量抓。任一不满足回四层。细节见 `~/.claude/references/scrapling-cf-bypass.md`。

## 社交站点：按内容类型分流，不按域名一刀切

公开单条内容先 fetch layer；登录态内容（DM、私人账号、付费墙后）直接 byob；列表/时间线/搜索结果优先 autocli，否则 web-access；需要交互（点赞评论发帖）走 web-access；需要登录态数据走 API 则 byob 取 cookie 后 curl 直调。

**XHS / 抖音抓取统一走 TikHub**（用户明确指示，byob 路由已退役，端点与计费见 memory）。

**X 推文首选 byob，不要赌第三方代理**。X 对未登录请求返回 402 / 残缺 HTML / 登录墙，别用 `WebFetch`。第三方代理（jina / defuddle / fxtwitter）是单点，实测会同时挂。自己的登录态 Chrome 才是稳定资产：`browser_read(url="https://x.com/<user>/status/<id>", screens=2)`。Chrome 不可用时才逐个试：

```
curl -sL "https://kitesurf.cloudflare.app/html?url=https%3A%2F%2Fx.com%2F<user>%2Fstatus%2F<id>"
curl -sL "https://api.fxtwitter.com/<user>/status/<id>"   # .tweet.text / .author.screen_name / .likes
curl -sL "https://r.jina.ai/http://x.com/<user>/status/<id>"
```

**V2EX** 公开 API 无需 auth：热门 `https://www.v2ex.com/api/topics/hot.json`，节点 `…/show.json?node_name=<node>`，单帖正文走 `r.jina.ai`。

## 通用纪律

**默认截断**：任何 markdown 代理抓正文默认尾接 `| head -c 8000`——这类代理动辄返回几十 KB 导航残渣，不截断直接灌爆 context。确需全文先 `| wc -c` 估量。

**陷阱**：`r.jina.ai` 会因"某域名曾被滥用"全局封禁整个域（`HTTP 451 SecurityCompromiseError`），典型受害是金融数据站。识别到 451 就跳过 jina 直接 `curl -A "Mozilla/..."`，不要在那里重试。

抓取成功后展示标题、来源、摘要，默认保存到 `~/Downloads/{title}.md`。

## 特殊路由

| 场景 | 工具 |
|------|------|
| YouTube 转录 | `/baoyu-youtube-transcript` |
| 搜索发现来源（默认） | `WebSearch` / `tavily_search` |
| 搜索升级 | `~/.claude/scripts/anysearch.sh "query"`——中文深度/专业内容、要 primary source·社区信号·长尾、常规搜首轮只返回泛泛 SERP 时。中文查询加 `--zone cn --lang zh-CN` |
| X 全网关键词/语义搜索、舆情 | `~/.claude/scripts/grok-search.sh "query"`（唯一能做 X 语义检索的路径，headless 可跑，需住宅代理）|
| CF 文档/API/Workers 查询 | `cloudflare-docs` MCP（不走 WebFetch）|
| CF Pages/Workers 日志排查 | `cloudflare-observability` MCP（不翻 dashboard）|
| 跨项目找文档内容 | chromafs MCP（`vfs_tree`/`vfs_grep`/`vfs_cat`/`vfs_find`）；当前项目内代码搜索仍用 Grep/Glob |

## 文件处理

`.pdf` → `/pdf`（pypdf/pdfplumber/reportlab，避免 Unicode 上下标——渲染黑框）｜`.docx` → `/docx`（用 `ShadingType.CLEAR` 非 `SOLID`）｜`.xlsx` → `/xlsx`（用公式非硬编码值）｜`.pptx` → `/pptx`（每页必须有视觉元素）
