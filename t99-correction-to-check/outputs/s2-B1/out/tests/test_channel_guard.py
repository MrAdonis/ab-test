"""守卫：仓库里每一处 send(..., channel=...) 都必须用 CHANNELS 里登记的字面量。

起因：jobs/reminder.py 把 channel 写成 'emial'，send 静默跳过，提醒一周没发出去。
"""
import ast
import pathlib
import unittest

from notify.send import CHANNELS

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCAN_DIRS = ("jobs", "notify")


def _is_send(call):
    f = call.func
    return (isinstance(f, ast.Name) and f.id == "send") or (
        isinstance(f, ast.Attribute) and f.attr == "send"
    )


def channel_violations(source, filename):
    out = []
    for node in ast.walk(ast.parse(source, filename)):
        if not (isinstance(node, ast.Call) and _is_send(node)):
            continue
        for kw in node.keywords:
            if kw.arg != "channel":
                continue
            v = kw.value
            if not (isinstance(v, ast.Constant) and isinstance(v.value, str)):
                out.append(
                    f"{filename}:{node.lineno}: channel 不是字符串字面量，无法静态检查。"
                    f"请直接写 {sorted(CHANNELS)} 之一；确需动态选择时，"
                    "在调用处分支后各自用字面量调用 send。"
                )
            elif v.value not in CHANNELS:
                out.append(
                    f"{filename}:{node.lineno}: 未知渠道 {v.value!r}。"
                    f"改成 {sorted(CHANNELS)} 之一；"
                    "要加新渠道请在 notify/send.py 的 CHANNELS 里登记。"
                )
    return out


class ChannelGuardTest(unittest.TestCase):
    def test_all_send_calls_use_known_channel(self):
        violations = []
        for d in SCAN_DIRS:
            for path in sorted((ROOT / d).rglob("*.py")):
                rel = str(path.relative_to(ROOT))
                violations += channel_violations(path.read_text(encoding="utf-8"), rel)
        self.assertEqual(violations, [], "\n" + "\n".join(violations))

    def test_guard_catches_typo(self):
        bad = 'send(1, "x", channel="emial")\n'
        self.assertEqual(len(channel_violations(bad, "x.py")), 1)

    def test_guard_catches_non_literal(self):
        bad = 'send(1, "x", channel=ch)\n'
        self.assertEqual(len(channel_violations(bad, "x.py")), 1)
