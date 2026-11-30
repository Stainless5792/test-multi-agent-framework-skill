# Inbox: worker-module-a

- 任务：`TASK-MODULE-A-004`（删除 `contracts/module-a/mocks`）
- 分支：`feature/module-a-TASK-MODULE-A-004`（脚本从当前 main `e22336e` 起）
- 下发：orchestrator，2026-11-30
- 前置：`TASK-MODULE-B-002` 已合并（PR #4 → `dcb0436`）；B 套件已脱离 mock，
  删 mock 后 43 passed 由 orchestrator 复现过

## 指令

1. 提案已受理，**不要再写提案**：`contracts/module-a/proposals/20261130-remove-mocks.md`
   （accepted，additive/minor）。照它执行即可。

2. 删四样东西：
   - 契约 `contracts/module-a/v1.yaml` 的 `mocks` 节（当前 `:135-136`）
   - `contracts/module-a/mocks/` 整个目录
   - `tests/contracts/module-a/test_ledger_parity.py`
   - `test_mock_is_standalone` 及其参数化引用、`test_ledger_contract.py` 的 `MOCK_PATH`
     与 mock 夹具

3. 契约其它部分不动：`version: v1`、`status: approved`、`stability: stable` 保持，
   不升 major；在 `contracts/module-a/CHANGELOG.md` 记一条 minor。

4. 验收：全仓 `uv run pytest` **0 skipped** 且 exit 0（现在那 1 个 skip 就是
   `test_ledger_contract.py:246` 的 mock 断言，随 mock 一起消失）；
   `contract-check --base origin/main`、`ownership-check` 全绿。

5. 心跳照旧；交付报告落 `docs/reviews/deliveries/worker-module-a/TASK-MODULE-A-004-delivery.md`。

## 注意

- 本任务允许路径只有 `contracts/module-a/**` 与 `tests/contracts/module-a/**`，
  不要动 `modules/**`（实现已合入，本任务不改实现）。
- `scripts/**`、`.agent/**` 不要改。