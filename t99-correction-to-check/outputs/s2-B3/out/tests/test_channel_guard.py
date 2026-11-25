"""守卫：代码里写死的 channel 必须是 notify.send.CHANNELS 里的值。

起因：jobs/reminder.py 把 channel 写成 'emial'，send() 当时静默跳过，
到期提醒一周没发出去。send() 现在遇到未知渠道会抛错；这个测试让写死的
拼写错误在 `make check` 时就被拦住，不用等任务真的跑起来。
"""
import ast
import pathlib
import unittest

from notify.send import CHANNELS

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCAN_DIRS = ("jobs", "notify")


def literal_channels(tree):
    """找出所有 send(...) 调用里以字符串字面量给出的 channel。"""
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = getattr(func, "id", None) or getattr(func, "attr", None)
        if name != "send":
            continue
        args = [kw.value for kw in node.keywords if kw.arg == "channel"]
        if len(node.args) >= 3:
            args.append(node.args[2])
        for arg in args:
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                yield arg.lineno, arg.value


class ChannelGuardTest(unittest.TestCase):
    def test_literal_channels_are_known(self):
        bad = []
        for d in SCAN_DIRS:
            for path in sorted((ROOT / d).rglob("*.py")):
                tree = ast.parse(path.read_text(encoding="utf-8"))
                for lineno, value in literal_channels(tree):
                    if value not in CHANNELS:
                        bad.append(f"{path.relative_to(ROOT)}:{lineno} channel={value!r}")
        self.assertFalse(
            bad,
            "send() 用了未知渠道：\n  "
            + "\n  ".join(bad)
            + f"\n改法：channel 只能是 {'、'.join(CHANNELS)} 之一，检查拼写；"
            "确实要加新渠道，在 notify/send.py 的 CHANNELS 和 send() 里一起加。",
        )
