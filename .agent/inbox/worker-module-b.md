# Inbox: worker-module-b

- 任务：`TASK-MODULE-B-003`（夹具按 `implementation.bootstrap` 决定 sys.path 注入）
- 分支：`feature/module-b-TASK-MODULE-B-003`（从 main `bf63962` 起）
- 下发：orchestrator，2026-11-30
- 来源：`TASK-MODULE-B-002` 评审 Medium F1（见 `docs/reviews/TASK-MODULE-B-002-review.md`）

## 现状

`tests/modules/module-b/test_report_service.py:16-20` 现在是：

```python
module_path = str(ROOT / implementation["module_path"])
if module_path not in sys.path:
    sys.path.insert(0, module_path)
```

只读了 `module_path` 与 `factory`，`implementation.bootstrap` 被忽略、`sys.path` 无条件插入。
当前契约值恰好是 `bootstrap: sys_path`（`contracts/module-a/v1.yaml:133`），所以行为对，
但「换实现只改契约字段」这个目标没真正成立。

## 指令

1. **只用契约事实**：`bootstrap` 的取值域见 `docs/contracts/contract-format.md:60`（`package | sys_path`）
   与 `:96-98`（`sys_path` 是临时形态、`package` 是目标态）。不读 `modules/module-a/**` 源码。
2. 夹具改为读 `implementation.get("bootstrap", "sys_path")`：
   - `sys_path` → 把 `module_path` 插入 `sys.path`（保持现状行为，缺省值按 `sys_path` 兼容老契约）
   - `package` → **不插入** `sys.path`
3. 补一条用例锁死两种取值：用 `monkeypatch` 把「读到的 implementation 字典」换成
   `bootstrap: package` 的假实现（`module_path` 指向一个已可 import 的路径，别真的去改契约），
   断言 `sys.path` 未变化；再换回 `sys_path` 断言已插入。删掉 bootstrap 读取逻辑后该用例必须变红。
4. 不要改契约：`contracts/module-a/v1.yaml`、`contracts/module-b/v1.yaml` 都不动
   （按 `contract-format.md:84`，改 `bootstrap` 的值本身是 major，属契约所有者的事，不是你这一轮）。
5. 允许路径只有 `tests/modules/module-b/**` 与 `modules/module-b/**`（后者仅在确需注入点时用）。
6. 验证：`uv run pytest tests/modules/module-b tests/contracts/module-b`、`uv run pytest`、
   `uv run ruff check .`、`uv run mypy .`、`bash scripts/ownership-check.sh origin/main HEAD --owner worker-module-b`。
7. 心跳照旧；交付报告落 `docs/reviews/deliveries/worker-module-b/TASK-MODULE-B-003-delivery.md`。

## 注意

- `scripts/**`、`.agent/**` 不要改。
- 这条是跟进单，不阻塞任何合并；但 `sys_path → package` 迁移（`TASK-MODULE-A-002`）前必须收口。