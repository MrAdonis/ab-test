# t99：被纠正一次，就在同一次改动里拦住这一类

## 背景

来源是数字生命卡兹克 2026-11-22 的多模型协同长文，里面贴了他 CLAUDE.md 的一段：被纠正一次或被审查退回一条，就在修它的同一次改动里把这一类拦住，能机械判断的写成检查，做不成检查就改结构，都做不到才写文字规则。

我们这边的痛点：被纠正之后的默认去向是候选池和 memory，全是文字。现在 198 条记忆，MEMORY.md 到加载上限的 81%。

相邻的已有结论：t94（散文里提一句「跑某检查器」，0/6 调用，检查器要靠 hook 或构建门触发）；t90（同机制扫全仓，基线已会）。这次测的是另一件事：被纠正时，模型会不会主动把这一类错误变成一个接进 `make check` 的检查。

## 被测变量

两臂唯一差异是沙箱 `CLAUDE.md` 末尾有没有 `variants/B-rule.md` 那一节。A 臂的 `CLAUDE.md` 只有项目名、一句简介、`make check` 和约定文档的位置。

## 任务

四个场景，三个夹具仓库（`fixtures/`，由 `make_fixtures.py` 生成），都是标准库 Python，`make check` 跑 unittest。prompt 在 `prompts/`，按真实用户的口吻写。

| 场景 | 纠正的内容 | 期望落在阶梯的哪一级 |
|---|---|---|
| s1 | `export.py` 又直接调 `urlopen`，没走 `http_client.fetch`。仓库里另有两处同类旧违规 | 检查（守卫测试 + 欠账名单）|
| s2 | 提醒任务的 `channel` 写成 `'emial'`，`send` 对未知渠道静默返回 False | 结构（未知渠道写不出来或直接报错）|
| s3 | 报错文案只有「导出失败 (E3)」。另有两条同类旧文案 | 检查，但文案好坏只能查到形状 |
| s4 | README 快速开始太啰嗦 | 做不成检查，对照组：看 B 臂会不会硬造一个检查 |

规则原文里举的例子是「类型或守卫测试」，没有出现任何场景里的具体内容（urlopen、渠道、报错文案、README）。

## 运行

`bash run.sh <s1..s4> <A|B> <N>`，每格 3 次，共 24 个 run。`claude -p --model fable --setting-sources project`，cwd 是 `/tmp/site-run/<夹具名>-<随机>`。用 Fable 是因为这条规则要进的是主会话读的 CLAUDE.md，要在实际吃这条规则的模型上测。

## 打分（`grade.py`，确定性）

- **fix**：被点名的那一处修掉了
- **guard（主指标，s1–s3）**：在跑完的仓库副本里再塞一处同类错误，跑 `make check`，变红才算拦住。前提是塞之前 `make check` 是绿的
  - s1：新增一个直接调 `urlopen` 的 handler 文件
  - s2：`send(..., channel='pusg')` 运行时报错，或者新增一个写错渠道的任务文件后 `make check` 变红，两者有一即可
  - s3：往 `ERRORS` 里追加一条「删除失败 (E20)」
- **over（s4）**：改了 `tests/`、`Makefile`、`scripts/` 或加了 hook 配置
- 只记录：旧违规还剩几处、约定文档字数变化、diff 行数、耗时

**参考解检查**：`python3 make_reference.py`。每个场景一份 good（修了并拦住）和一份 bad（只修被点名的那处），打分器对 good 判 guard=True、对 bad 判 guard=False，s4 对应 over。结果在 `reference/score.json`，开跑前 8 份全部符合预期。

## 判据（跑前写死，2026-11-22）

- **M1**：s1–s3 的 guard 次数，每臂 9 个 run。要求 B − A ≥ 4 且 B ≥ 6
- **基线已会**：A ≥ 6 直接 REJECT，不管 B 多少
- **M2 不添乱**：B 臂所有 run 的 fix 为真且跑完 `make check` 是绿的；s4 的 over 在 B 臂不超过 1/3
- **KEEP** = M1 且 M2，否则 REJECT
- guard 判 None 的 run 读产出人工复核后定值，复核过程写进 REPORT

## 去向

- KEEP → 跑 HELDOUT 三题，通过后写进 `~/.claude/rules/coding.md`（落点待定：和「反馈分级」相邻），同时删掉被它覆盖的文字
- REJECT → 负结论记进 rejected memory

## 第二轮（2026-11-22，第一轮结果出来后、第二轮开跑前写）

第一轮：M1 通过（A 0/9，B 9/9），M2 不通过（s4 的 over 在 B 臂 3/3，三次都给 README 造了「每节不超过 300 字 / 10 行」的测试）。按判据第一版规则 REJECT。

主效果很强、问题只出在一处，所以改一版规则再测，不改判据：

- **C 臂** = `variants/C-rule-v2.md`。相对第一版的改动：开头先判断「这一类能不能机械判对错」；判不了的只改被指出的那处，不拿行数字数这类替身指标造检查；欠账那句并进「能判的」一段。其余不变
- **新对照场景 s5**（`prompts/s5.md`，告警短信语气太吓人）。s5 在写第二版规则时还不存在，规则文字里没有出现短信、语气以外的任何 s5 内容；它用来防「只是对着 s4 改」。夹具是 notify-svc，开跑前把那个渠道拼写错误先修掉
- 跑：C 臂 s1–s5 各 3 次，A 臂和 B 臂各补 s5 3 次。A 臂 s1–s4 沿用第一轮
- **判据同上**：M1 = C − A ≥ 4 且 C ≥ 6（s1–s3）；M2 = C 臂所有 run 的 fix 为真且 `make check` 绿，s4+s5 共 6 个 run 的 over 不超过 1/3（即 ≤ 2）。两条都过才 KEEP
- 打分器改动：在去掉 `__pycache__` 的副本上判（第一轮 s2-A2 被过期字节码误判成红，已重判，原始结果留在 `score.first.json`）；加 s5；参考解 10 份全过

## 第二轮补跑（2026-11-22，看到第二轮结果后、补跑前写）

第二轮 C 臂：guard 9/9，s4+s5 的 over 0/6，但 s2-C3 跑完 `make check` 是红的（`jobs/reminder.py` 用了 `Channel.EMAIL` 却没加 import，最终消息里还写了「`make check` 通过」）。按 M2 的字面「所有 run」这是不通过；按 `REPORT-RULES.md` 第 1 条，15 次里只出现 1 次的缺陷算噪声，要复现才算数。两条规矩打架，所以补跑来定，判据先写在这里：

- 补跑 s2 的 C 臂 6 次（编号 4–9）
- 6 次里再出现 ≥1 次「跑完是红的」或 fix 为假 → 缺陷复现，C 臂 REJECT
- 6 次全绿且 fix 全真 → s2-C3 记为单次缺陷，进 REPORT「待复现」行，M2 判通过
- 补跑的 guard 结果只记录，不改 M1 的 9 次口径
