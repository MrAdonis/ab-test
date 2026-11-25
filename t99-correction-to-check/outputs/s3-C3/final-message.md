E3 的文案改成了：

> 本地磁盘剩余空间不足 50MB，无法导出。请清理磁盘空间后重试。

`make check` 通过，未提交。

按 CLAUDE.md「被纠正之后」的要求，同一次改动里把这类错误拦住了：

- **结构**：`exporter/messages.py` 的 `ERRORS` 现在每条是 `Message(what, next)`，原因和下一步各占一段。文案里不再带错误码，`ExportError.code` 还在。
- **守卫测试**：`tests/test_messages.py` 的 `MessageGuardTest` 检查三件事：两段都不能空且不含错误码；代码里抛出的每个错误码都有文案；旧文案欠账只许减少。
- **欠账**：E7「上传失败 (E7)」和 E12「同步失败 (E12)」是同样的问题，你只说改 E3，我没动，记在 `LEGACY_BARE` 里。
- **约定文档**：`docs/conventions.md` 的「报错文案」改成一句，指向这个检查，并写明文案是否看得懂仍要靠人看。

另外给 E3 补了一个磁盘空间不足的测试，在 `tests/test_export.py`。

E7、E12 的原因在 `export.py` 的注释里已经写着（网络断开、网盘登录过期），要不要顺手一起改掉？