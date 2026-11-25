"""守卫：jobs/ 和 notify/ 里调用 send 时，channel 只能写成 Channel.XXX。

起因：jobs/reminder.py 把渠道写成字符串 'emial'，send 静默跳过，提醒一周没发出去。
字符串字面量拼错了没人报错，所以这里不许写；Channel.XXX 拼错会被本测试点名。
"""
import ast
import pathlib
import unittest

from notify.send import Channel

ROOT = pathlib.Path(__file__).resolve().parent.parent
VALID = ", ".join(f"Channel.{c.name}" for c in Channel)


def _violations(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = func.id if isinstance(func, ast.Name) else getattr(func, "attr", None)
        if name != "send":
            continue
        args = [kw.value for kw in node.keywords if kw.arg == "channel"]
        args += node.args[2:3]
        for arg in args:
            ok = (
                isinstance(arg, ast.Attribute)
                and isinstance(arg.value, ast.Name)
                and arg.value.id == "Channel"
                and arg.attr in Channel.__members__
            )
            if not ok:
                yield (
                    f"{path.relative_to(ROOT)}:{arg.lineno}: channel 写成了 "
                    f"`{ast.unparse(arg)}`；改成 notify.send.Channel 的成员（{VALID}）"
                )


class ChannelGuardTest(unittest.TestCase):
    def test_send_calls_use_channel_enum(self):
        found = []
        for pkg in ("jobs", "notify"):
            for path in sorted((ROOT / pkg).rglob("*.py")):
                found.extend(_violations(path))
        self.assertEqual(found, [], "\n" + "\n".join(found))
