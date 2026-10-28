推文写好了，含空格和换行共 256 字（用 Python 的 `len` 数的）。没有写任何文件。

`/tmp/manual/biz-skill.md` 我从头读完了。这份手册讲的是 `/biz` 商务流程，覆盖客户分析、定范围、报价、提案、入驻和复盘，里面没有写推文的规则，所以这次没按它来。

成品：

> MCP 管够不够得着，Skills 管会不会做。
>
> MCP 是常驻进程，把外部接口塞给 Claude，tool schema 每个 session 都占着上下文，挂十个就常驻十份。Skill 就一个 SKILL.md，平时只露一行 description，用到才加载正文。
>
> 我的判断：多数人装的 MCP 该换成 skill。gh、curl、psql 本机就能跑，写个 skill 教它用，比再挂一个 GitHub MCP 省得多。MCP 只留给要登录态、长连接或本机没 CLI 的场景，比如浏览器、Slack。

这条推文的判断是“多数人装的 MCP 该换成 skill”。它很鲜明，但也会招来反驳。最可能被拿来反驳的有两点：MCP 能带鉴权和结构化返回，而且可以跨客户端复用。想留余地的话，可以把“多数人”改成“很多”。