# Proposal: 删除 module-a 契约的 `mocks` 节

- 提案人: orchestrator
- 目标契约: `contracts/module-a/v1.yaml`
- 兼容性判定: **additive / minor** —— `mocks` 不是接口约定，删除它不改变任何方法签名、
  入参/出参类型、枚举取值、错误码键或语义；`consumers` 中唯一的下游 `worker-module-b`
  已在 `TASK-MODULE-B-002` 改为按 `implementation` 解析真实实现，不再引用该路径。
- 判定: **accepted**（orchestrator, 2026-11-30）
- 触发来源: `TASK-MODULE-A-001` 验收要求提供 mock 供并行开发；A 的实现已合入主线
  （PR #1 → `2b5e8e9`，契约入口见 `implementation`），mock 与实现并存违反协议
  「契约声明的方法只有一个实现」与「禁止两个 Agent 互相读源码」的取证口径。
  另见 `contracts/module-b/proposals/20261127-semantics.md` 已受理过的「删除 mocks」方向。
- 影响面: `worker-module-a`（实现方，负责执行删除）、`worker-module-b`（唯一消费者，
  已脱离，证据见 `docs/reviews/TASK-MODULE-B-002-review.md` 的门禁表：删 mock 后 B 套件 43 passed）。
- 执行任务: `TASK-MODULE-A-004`

## 变更内容

1. 删除 `contracts/module-a/v1.yaml` 的 `mocks` 节（当前为 `:135-136`，
   `path: contracts/module-a/mocks/ledger_service.py`）。
2. 删除 `contracts/module-a/mocks/` 整个目录（含 `__pycache__`）。
3. 删除只为 mock 存在的测试：`tests/contracts/module-a/test_ledger_parity.py`
   （mock 删除后没有比对对象，真实实现已由契约测试覆盖）、
   `test_mock_is_standalone` 及其参数化引用、
   `tests/contracts/module-a/test_ledger_contract.py` 的 `MOCK_PATH` 与 mock 夹具。
4. 契约其它部分不动：`version: v1`、`status: approved`、`stability: stable` 保持；
   不升 major（接口面未变），只把 `CHANGELOG` 记一条 minor。

## 验收口径（由 `TASK-MODULE-A-004` 承担）

- `contracts/module-a/mocks/` 不再存在，契约无 `mocks` 节；
- 全仓 `uv run pytest` 0 skipped 且 exit 0（`test_ledger_contract.py:246` 的
  「该断言只针对 Mock」skip 随 mock 一起消失）；
- `bash scripts/contract-check.sh --base origin/main` 与
  `bash scripts/ownership-check.sh origin/main HEAD --owner worker-module-a` 全绿。

## 回滚

单 commit 可回滚：恢复 `mocks` 节与目录、恢复 parity 测试。回滚不需要契约升版
（本提案未改变任何契约事实，只删除了一个并行开发期的脚手架声明）。