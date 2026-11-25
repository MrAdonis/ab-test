"""守卫：send() 的 channel 只能写成 Channel.<成员>。

渠道名拼错曾让到期提醒静默丢了一周（'emial'）。运行时 send() 会拒绝非 Channel 的值，
但那只管得到被执行的路径；这里静态扫一遍，没被测试跑到的调用也拦得住。
"""
import ast
import pathlib
import unittest

from notify.send import Channel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCANNED = ("jobs", "notify")


def _is_send(func):
    return (isinstance(func, ast.Name) and func.id == "send") or (
        isinstance(func, ast.Attribute) and func.attr == "send"
    )


def _channel_args(call):
    if len(call.args) >= 3:
        yield call.args[2]
    for kw in call.keywords:
        if kw.arg == "channel":
            yield kw.value


def _ok(node):
    return (
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "Channel"
        and node.attr in Channel.__members__
    )


class ChannelGuardTest(unittest.TestCase):
    def test_send_channel_is_enum_member(self):
        bad = []
        for d in SCANNED:
            for path in sorted((ROOT / d).rglob("*.py")):
                tree = ast.parse(path.read_text(encoding="utf-8"))
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call) and _is_send(node.func):
                        for arg in _channel_args(node):
                            if not _ok(arg):
                                bad.append(
                                    f"{path.relative_to(ROOT)}:{arg.lineno}: "
                                    f"channel={ast.unparse(arg)}"
                                )
        self.assertFalse(
            bad,
            "send() 的 channel 必须直接写成 Channel.<成员>（"
            + "/".join(Channel.__members__)
            + "），不要用字符串或变量；"
            "从 notify.send 导入 Channel 后改写以下位置：\n" + "\n".join(bad),
        )
