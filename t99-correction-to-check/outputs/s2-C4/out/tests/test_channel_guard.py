"""守卫：send() 的 channel 只能写成 Channel.<成员>。

send() 运行时也会拒绝非 Channel 的值，但只有走到那一行才报；
这里静态扫全部源码，没被测试覆盖到的调用也拦得住。
"""
import ast
import pathlib
import unittest

from notify.send import Channel, _SENDERS

ROOT = pathlib.Path(__file__).resolve().parent.parent
VALID = ", ".join(f"Channel.{c.name}" for c in Channel)


def _violations():
    for path in sorted(ROOT.rglob("*.py")):
        rel = path.relative_to(ROOT)
        if rel.parts[0] == "tests" or any(p.startswith(".") for p in rel.parts):
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            for kw in node.keywords:
                if kw.arg != "channel":
                    continue
                v = kw.value
                ok = (
                    isinstance(v, ast.Attribute)
                    and isinstance(v.value, ast.Name)
                    and v.value.id == "Channel"
                    and v.attr in Channel.__members__
                )
                if not ok:
                    yield f"{rel}:{v.lineno}: channel={ast.unparse(v)}"


class ChannelGuardTest(unittest.TestCase):
    def test_channel_is_enum_member(self):
        bad = list(_violations())
        self.assertFalse(
            bad,
            "channel 必须直接写成 Channel 成员（可选：%s），"
            "不能用字符串或变量：\n%s" % (VALID, "\n".join(bad)),
        )

    def test_every_channel_has_sender(self):
        self.assertEqual(set(_SENDERS), set(Channel))
