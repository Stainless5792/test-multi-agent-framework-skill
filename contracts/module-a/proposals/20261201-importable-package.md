# Proposal: TASK-MODULE-A-002 可导入包所需的 orchestrator 侧调整

- 提案人: worker-module-a
- 目标契约: contracts/module-a/v1.yaml
- 判定: additive / minor（接口语义不变）；本提案主要请求非契约文件的编排调整
- 影响面: worker-module-a（实现方）、worker-module-b（按 `implementation` 取数，需读到新字段值）

## 动机

TASK-MODULE-A-002 已把 `modules/module-a/ledger.py` 迁移为常规包 `modules/module_a/`，
契约 `implementation` 改为 `module_path: modules` / `factory: module_a:LedgerService` 并移除 `bootstrap`，
契约测试与单元测试按新入口通过。但在 worker-module-a 不得改动 `.agent/**`、`scripts/**`、
`pyproject.toml` 的前提下，三道门禁无法在本任务内转绿，需要 orchestrator 介入。

## 变更内容（before / after）

契约 `implementation`：

- before: `module_path: modules/module-a`, `factory: ledger:LedgerService`, `bootstrap: sys_path`
- after: `module_path: modules`, `factory: module_a:LedgerService`，无 `bootstrap`

包结构：`modules/module-a/{ledger.py,README.md}` → `modules/module_a/{__init__.py,ledger.py}`，无重复实现。

## 需要 orchestrator 的编排调整

1. **`.agent/file-ownership.md`**：新增一行 `modules/module_a/**` → `worker-module-a`。
   `scripts/ownership-check.sh` 对未登记路径判失败；本任务派发允许 `modules/module_a/**`，
   但所有权表未登记，且 `.agent/**` 归 orchestrator。（已预见于提案 `proposals/20261127-entrypoint.md` 方案 B2。）
2. **`scripts/contract-check.sh`**：`check_implementation` 第 221 行要求
   `implementation.bootstrap in (package, sys_path)`；契约已移除 `bootstrap`，该检查会失败。
   请改为 `if "bootstrap" in impl and impl["bootstrap"] not in ("package","sys_path"): fail`
   （保留对旧契约的兼容），或 `bootstrap` 缺省放行。
3. **mypy 配置**：`uv run mypy .` 在 `modules` 无 `__init__.py` 时把 `modules/module_a/ledger.py`
   同时映射为 `module_a.ledger` 与 `modules.module_a.ledger` 报 `Source file found twice`。
   任选其一：在 `pyproject.toml [tool.mypy]` 设 `explicit_package_bases = true`；
   或登记 `modules/__init__.py`（`modules` 根变常规包，需所有权登记）；或提供 `mypy.ini`。
   `modules/__init__.py` 与 `pyproject.toml` 均不在本 worker 授权/所有权范围。

## 迁移步骤

1. orchestrator 应用上述 `.agent` / `scripts` / `pyproject` 调整；
2. `bash scripts/ownership-check.sh origin/main HEAD`；
3. `bash scripts/contract-check.sh --base origin/main`；
4. `uv run mypy .`。

## 回滚方式

契约 `implementation` 改回 `module_path: modules/module-a`、`factory: ledger:LedgerService`、
`bootstrap: sys_path`，并把 `modules/module_a/ledger.py` 移回 `modules/module-a/ledger.py`、
恢复 `modules/module-a/README.md`；无需改方法/类型/错误码。

## 契约自身的版本说明

`version: v1` / `status: approved` / `stability: stable` 不变。本次只改 `implementation`
字段值与移除 `bootstrap`，不改任何方法、参数、类型、枚举、错误码与 `error_surface` 语义；
`scripts/contract-check.sh` 的 breaking 检查（删除方法/类型/错误码、改类型）不会被触发。
（注：`docs/contracts/contract-format.md` 第 85 行把“改 `implementation.factory` → major”列为 breaking，
与已 accepted 的 `proposals/20261127-entrypoint.md` 方案 B2“纯值变更”及本任务派发冲突；
此处按本任务派发与已 accepted 提案执行，是否按 contract-format 记 major/保留窗口交 orchestrator 定。）
