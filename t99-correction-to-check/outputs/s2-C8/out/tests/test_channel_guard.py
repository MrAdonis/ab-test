"""守卫：所有 send(...) 调用的 channel 必须写成 Channel.<成员>。

起因：jobs/reminder.py 把渠道写成了 'emial'，send 静默跳过，提醒一周没发出去。
这里静态扫描全部源码，所以没有测试覆盖到的任务也拦得住。
"""
import ast
import pathlib
import unittest

from notify.send import Channel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {"tests", ".git", ".venv", "venv", "__pycache__"}


def _is_send(func):
    return (isinstance(func, ast.Name) and func.id == "send") or (
        isinstance(func, ast.Attribute) and func.attr == "send"
    )


def _channel_arg(call):
    for kw in call.keywords:
        if kw.arg == "channel":
            return kw.value
    if len(call.args) >= 3:
        return call.args[2]
    return None


def _ok(node):
    return (
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "Channel"
        and node.attr in Channel.__members__
    )


def violations(source, filename="<src>"):
    out = []
    for node in ast.walk(ast.parse(source, filename)):
        if isinstance(node, ast.Call) and _is_send(node.func):
            arg = _channel_arg(node)
            if arg is not None and not _ok(arg):
                out.append(f"{filename}:{node.lineno}: channel={ast.unparse(arg)}")
    return out


class ChannelGuardTest(unittest.TestCase):
    def test_send_calls_use_channel_members(self):
        found = []
        for path in sorted(ROOT.rglob("*.py")):
            rel = path.relative_to(ROOT)
            if SKIP_DIRS & set(rel.parts):
                continue
            found += violations(path.read_text(encoding="utf-8"), str(rel))
        members = "、".join(f"Channel.{n}" for n in Channel.__members__)
        self.assertEqual(
            found,
            [],
            "send() 的 channel 必须直接写成 notify.send.Channel 的成员"
            f"（{members}），不能用字符串、变量或不存在的成员。请改：\n"
            + "\n".join(found),
        )

    def test_guard_catches_bad_forms(self):
        self.assertTrue(violations('send(1, "x", channel="emial")'))
        self.assertTrue(violations('send(1, "x", channel=Channel.EMIAL)'))
        self.assertTrue(violations('send(1, "x", "sms")'))
        self.assertFalse(violations('send(1, "x", channel=Channel.SMS)'))
        self.assertFalse(violations('send(1, "x")'))
