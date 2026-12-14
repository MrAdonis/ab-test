"""把候选改动套到一个目录里的规则文件上。用法：apply_cand.py <目录>（目录里放 CLAUDE.md、coding.md、coding-dod.md、skill-chains.md）"""
import sys,re
d=sys.argv[1]
def edit(name, pairs):
    p=f'{d}/{name}'; s=open(p,encoding='utf-8').read()
    for a,b in pairs:
        assert s.count(a)==1,(name,a[:40],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8').write(s)
def cut(name, start, end, new):
    """把 start（含）到 end（不含）之间整段换成 new"""
    p=f'{d}/{name}'; s=open(p,encoding='utf-8').read()
    assert s.count(start)==1 and s.count(end)==1,(name,start[:30],end[:30])
    i=s.index(start); j=s.index(end); assert i<j
    open(p,'w',encoding='utf-8').write(s[:i]+new+s[j:])
edit('CLAUDE.md',[('- 代码任务：完成后运行测试或 lint，有错误必须修完才算完成',
 '- 代码任务按 `rules/coding-dod.md` 验收，修复本次引入的问题。已有或越界问题单列，未完成的检查如实说明。')])
cut('coding.md','动手前的 pre-flight，不算"中途停下来问"','## 验收条件前置',
 '按 `~/.agents/shared-rules/engineering-discipline.md` 第 2 节处理。只问会影响交付的未知项，附建议和依据。\n\n')
edit('coding.md',[
 ('开始编码前先定义"怎么算做完"——能跑命令确认 > 能一步目视确认 > 主观判断。写在 task_plan 的每个 feature 里，不在脑子里。完成后逐项对照确认，不是"感觉做完了"。',
  '动手前明确可验证的终点。已有任务计划时逐项记录验收条件，交付时核对结果。'),
 ('3 步以上或改动 ≥3 文件：创建 `task_plan.md` 记录阶段、进度、决策。长期/多 session 任务用 JSON 记录 feature 状态：',
  '需要跨会话交接、多方协作或显式跟踪依赖时维护 `task_plan.md`。长期任务保留下列 JSON 状态契约。')])
cut('coding.md','非显而易见的 bug（第一次修复尝试失败后）启动四阶段循环。','## 反馈分级',
 '首次修复失败、问题复发或环境差异难以解释时，按 `~/.agents/shared-rules/engineering-discipline.md` 第 5、6 节调试。保留单变量、只读探针和可复验根因证据。症状变化后复核原始数据和转换路径，证据不足时将原因标作假设，不能靠修改预期掩盖失败。\n- 结论沿用 `resolved`、`resolved with caveats` 或 `blocked`，注明限制。需要用户决定时交接。\n\n')
cut('coding-dod.md','- [ ] 构建通过，无编译器/TypeScript 错误','- [ ] 无密钥/token 在暂存区',
 '- [ ] 按 `~/.agents/shared-rules/engineering-discipline.md` 第 3、4 节和项目要求验证，说明检查范围、结果、未跑项和既有失败。发布和部署仍要求全测。\n')
edit('coding-dod.md',[('## 通用（每次提交前）','## 通用验收'),
 ('完成标准必须同时带边界条件：`所有测试通过` 是残缺定义；完整定义是 `所有测试通过（禁止删除或跳过测试），tsc --noEmit 零报错，测试行数不减少`。适用于 `/goal`、overnight-loop 任务文件、Codex DoD 字段、一切无人值守 loop。',
  '验收条件需说明允许变更的范围和不得削弱的检查。无人值守任务同样遵守共享核第 3 节。项目另有测试行数或类型检查门槛时保留原约定。')])
edit('skill-chains.md',[
 ('上游输出 = 下游输入，不让用户手动搬运；闭环：做完 → 审 → 改 → 再审；每步完成后提示下一步（不自动执行）',
  '上游结果直接交给下游。在当前授权范围内持续完成并验证。明确只评估、到达指定停点或缺决策和授权时停在该边界。'),
 ('| 3+ 文件的工程任务 | `/plan`（RBPI）|','| 涉及关键取舍、复杂依赖、跨会话协作，或用户指定 | `/plan`（RBPI）|'),
 ('| 新功能/需求模糊/跨 3+ 模块 | `brainstormer` agent → 用户选方向后再 Plan |','| 有不同结果且取舍未决 | `brainstormer`，需用户决定时合并询问 |'),
 ('（≥3 方向 + wildcard，等用户选定后再 Plan，Opus）','（≥3 方向 + wildcard，有重要取舍才等用户决定，Opus）')])
print('applied')
