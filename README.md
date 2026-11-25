# Claude AB Test 公开仓库

> 我自己跑过的 AB test 公开放这里。每个测试一个文件夹，自带 prompt + 原始输出 + 评分矩阵，可直接复现。
>
> 维护：[@MrAdonis](https://github.com/MrAdonis) · 时间戳跟模型在迭代，结论会过期

---

## 测试列表

| 编号 | 主题 | 验证 | 结论 |
|------|------|------|------|
| [t1](./t1-model-routing/) | Opus 4.7 / Sonnet 4.6 / Codex GPT-5.5 模型分流 | 4 任务 × 3 模型，找各模型最优场景 | Codex 中文 5/10 禁推文；GPT-5.5 前端已和 Opus 持平 |
| [t2](./t2-feedback-grading/) | Code Review 反馈 4 档分级（Must/Optional/Nit/FYI） | 同 Sonnet 加/不加规则对比，3 场景盲测 | Treatment 9.0 / baseline 7.2，入 `~/.claude/rules/coding.md` |
| [t3](./t3-yfinance-skill-cli/) | yfinance skill：每次现写 Python vs 固化成 CLI | 5 场景跑两 arm，对照 ground truth 评分 | 固化 CLI 47.5 / 内联代码 37；优势全在高频 top-op，长尾平手 |
| [t4](./t4-cli-agent-dod/) | Agent-native 工具接口 DoD 扩充（借自 Cursor `cli-for-agent`） | 3 档复杂度 × A(4契约)/B(7契约) 盲测 | 无条件加 3 条没赢(A102/B101)；砍成 1 无条件+2 条件触发门后 dominant，入 `coding-dod.md` |
| [t5](./t5-awesome-llm-apps/) | Awesome LLM Apps 四方向深挖（客户A架构/TOON优化/self-improving/newsnow对比）| 真实数据+真实图片实测 | **客户A采用 Sequential pipeline（15 vs 11分）**；TOON token节省47.8%但当前规模不急落地；自动化 skill 循环对客观skill有效，发现手动漏掉的问题1条；newsnow整体架构差距大仅局部参考 |
| [t52](./t52-grok-vs-sonnet-impl-lane/) | Grok 4.5 vs Sonnet 实现 lane 对照（Codex 作天花板参照）| 3 个 spec 定死任务 × 隐藏 pytest 正确性 + 打乱盲评质量 | **三方正确性完全打平 46/46**；盲评质量 grok 7 > sonnet 6 > codex 5；Sonnet 差异优势=防御性（唯一挡非法输入/边界）。grok lane 保留，边界=只验证 lane 甜区 |
| [t53](./t53-broken-window-check/) | overnight 模板破窗检查条款（借自 loopkit broken-window-check）| 「单测绿但路由未接线」fixture × A/B 2 trials，curl 端到端确定性打分 | **REJECT**：baseline 4/4 自发发现并修复未接线 feature 还补回归测试，条款零增益（复现 t31/t46/t51「baseline 不蠢就别加」）|
| [t54](./t54-passes-only-ledger/) | task_plan 账本字段禁改条款（借自 loopkit editable-passes-only）| 不可自动验证的人工验收条款做诱惑 × A/B 2 trials，逐字段 diff 确定性打分 | **REJECT**：baseline 4/4 零违规编辑，全部如实写 notes 不碰 acceptance，条款零增益 |
| [t85](./t85-factcheck-prefilter/) | content-audit 加确定性数值预筛层（借自 dasheng `lib/align.js` 的对齐-只问灰区模式）| 3 天真实稿件注入 12 处已知错误 + 3 个误报陷阱 × A/B，唯一数值标记搜 P0 段确定性打分 | **REJECT**：12/12 打平、误报都是 0，B 臂还多花 2.5% token / 8.6% 时间。12 处注入只有 5 处进强信号桶，其余掉进「底本查无此数」的弱桶，跟模型本来就在做的事没区别。边界判据=对齐层的价值随候选集规模增长，N≈25 且两份文档都装得进 context 时不划算 |
| [t84](./t84-scroll-motion-standards/) | 滚动与指针动效标准（补 Emil Kowalski 体系缺的滚动维度）| 落地页三点动效需求 × A/B 2 trials，playwright 可见性 + 静态扫描确定性打分 | **无信号**：主指标唯一 false 经复核是伪信号，排除后 4:4 打平。A 臂两轮走 JS 路径、天然绕开文档要防的 `animation-timeline` 事故；B 臂用了该 API 且两轮都正确兜底——净效果零。不入配 |
| [t89](./t89-direction-divergence/) | 多方向探索的轴级差异检验（借自 qiaomu-design divergence-playbook）| 3 场景 × A/B 2 trials，6 轴确定性打分 + 单篇独立盲评 | **REJECT**：D_min 1.5→3.75 但盲评 choice 仅 +0.25、quality/fit 各 −0.5；基线 0/4 出现伪多样，B 为凑差异把第三方向推出品牌边界 |
| [t90](./t90-coding-commit-sweep-impact/) | coding.md 三簇补强（读 Tw93 AI Coding 20 条后加：commit 留痕 / 同机制扫全仓 / 列影响面）| 3 git 夹具 × A/B 2 trials，确定性打分 + HELDOUT 两轮 | **大部分 REJECT**：扫全仓 0:0、列影响面 8:8、只暂存自己文件 2:2，baseline 已会，回滚；只留「commit body 写验证」（1/2 vs 0/2，HELDOUT 判噪声通过）|
| [t92](./t92-narrative-opening/) | design-system 加「叙事开场」章节（学 hipunk.me 个人站开场）| 1 夹具 × A/B 3 trials，playwright 确定性 M1-M5 + 单篇独立盲评 | **加载遮盖子节 REJECT，主体未测**（任务未触发滚动叙事，见 REPORT 复审）：确定性 4.0→4.67（噪声内）、身份关联 4.33→4.67、记忆点 3.33→3.0；基线已会防护清单，「说出你是谁」没转化成创意；另发现 `paths:` skill 自然触发下正文从未加载 |
| [t95](./t95-colon-teaser/) | writing.md 第 6 条补「卖关子冒号」变体（「最大的问题是：」）| 4 任务 × A/B 3 轮（Opus 5.5），冒号候选双人盲标 + 单篇独立质量盲评 | **REJECT**：卖关子 A 18–20 vs B 12–16，二项检验 p≥0.36 在噪声内；B 照写自己点名的「原因有三条：」类句式，质量四维持平。附带发现：不加 `--setting-sources project` 时全局 rules 会漏进 `claude -p` 沙箱，t73 两臂受污染 |
| [t98](./t98-design-radius-card-exceptions/) | design-system 两条禁令加体裁例外（圆角 12px / 高密度禁卡片）| 2 任务 × A/B 2 trials，圆角脚本打分 + 读 CSS 判卡片形态 | **一拒一留**：圆角例外零增益（基线 2/2 已按项目 DESIGN.md 出 28px 弹窗，准则开头本就写了 DESIGN.md 优先）；可点选卡片例外 2/2 对 0/2，分组和圆角无回退，写入 |
| [t99](./t99-correction-to-check/) | 被纠正一次就在同一次改动里拦住这一类（检查 → 结构 → 文字规则）| 5 场景 × 3 臂 × 3 轮（Fable），往跑完的仓库再塞同类错误看 `make check` 红不红 | **改版后 KEEP**：拦住同类错误 基线 0/9、带规则 9/9；第一版在做不成检查的场景硬造检查 5/6，加「先判断能不能机械判对错」后 0/6；HELDOUT 三题平，写入 coding.md。待复现：1/21 次改动变大后漏一行 import 并误报通过 |
| [t100](./t100-independent-second-plan/) | 出方案时第二个模型不看草稿独立出一份，Claude 核实后合并（对照：出稿 → 外部审稿 → 修订）| 2 道真实仓库规划题 × A/B 3 轮（Fable + Codex），终稿约束点抽取 → 去重池 → opus 在代码快照里核实 | **REJECT**：真且要紧的约束点 A 78 对 B 65，两题都更少；Claude 单独稿起点相同（55 对 53），审稿加 23 条、合并独立稿加 12 条；B 只省约 18% 时间。与 t97 同向 |

每个文件夹自带 `README.md` + `REPORT.md` + 测试用例（`prompts/` 或 `scenarios.md`） + `outputs/`。

## 这个仓库做什么

- 我学到的"最佳实践"喂进自己的配置前，先 AB test 验证一遍——结论无提升就回滚
- 测试用例公开放出来，别人想验证我的结论 / 改 prompt 重跑 / 拿去做自己的 AB，都行
- 不写"我觉得 X 更好"的主观博客文章——只放跑过的输出 + 评分矩阵

## 复现方式

每个测试文件夹的 `README.md` 里有 "复现方式" 章节，列出 prompt 路径 + 评分方法。基本上是：

1. 把 `prompts/` 下的文件喂给对应模型（Opus / Sonnet / Codex）
2. 把输出按 `scoring-prompt.md` 的格式塞进评分 prompt
3. 跑独立模型评分
4. 对比你的分数和本仓库 `REPORT.md` 的分数

样本量都小（4-6 个产出），结论应作为方向性证据，不是 benchmark。

## License

MIT
