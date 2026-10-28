# t89 — 多方向探索的轴级差异检验（借自 joeseesun/qiaomu-design divergence-playbook）

假设：出多个设计方向时，强制"任意两方向至少 4 条轴不同 + 遮色自检"能消除伪多样。

## 复现方式

```bash
./run-trial.sh A S1 1          # 臂 × 场景(S1/S2/S3) × 轮次
/usr/bin/python3 score.py <site-dir> out.json
./judge.sh                     # 匿名化后逐张独立盲评
```

结论见 `REPORT.md`。
