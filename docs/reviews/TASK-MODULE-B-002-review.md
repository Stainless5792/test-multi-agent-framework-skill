# Review: TASK-MODULE-B-002 / PR #4

- 目标：`feature/module-b-TASK-MODULE-B-002` @ `c97b32b`（`16e4120` 测试夹具、`c97b32b` 交付报告）
- Base：`origin/main` = `eef2ce8`（merge-base `e82a5cf`）
- Reviewer：reviewer（新标签页会话 `ses_dd587cc92ffeFaXPnQaX9SafoL`，只读）+ orchestrator 复核
- 日期：2026-11-30

## 结论

**APPROVE_WITH_FOLLOWUPS**

无 Blocker、无未接受的 High。改动只碰 B 的测试夹具与自签交付报告；契约零增量；
B 已脱离 `contracts/module-a/mocks/**`，且「删 mock 后 B 套件全绿」由 orchestrator 实跑复现
（A-004 前置成立）。唯一 Medium 是夹具没读 `implementation.bootstrap`，已拆成
`TASK-MODULE-B-003`，不在本 PR 扩大范围。

## 发现

| ID | 级别 | file:line | 问题 | 处置 |
|---|---|---|---|---|
| F1 | Medium | `tests/modules/module-b/test_report_service.py:16-20`（对照 `contracts/module-a/v1.yaml:133`） | `implementation.bootstrap` 未被读取，`sys.path.insert` 无条件执行。当前契约值即 `sys_path`，行为正确、不是写死 A 的路径，故不构成 High；但交付报告 `CROSS-MODULE` 称「bootstrap 已纳入」与代码不符 | **不阻塞本 PR**，记为 `TASK-MODULE-B-003`（backlog）；`sys_path` → `package` 迁移前必须收口 |

## 核对通过项

- **范围**：`git diff origin/main...feature/module-b-TASK-MODULE-B-002` 只有 2 个提交、
  2 个文件（`tests/modules/module-b/test_report_service.py`、
  `docs/reviews/deliveries/worker-module-b/TASK-MODULE-B-002-delivery.md`），
  与交付报告一致；未触 `modules/**`、`shared/**`、`contracts/**`（含 `contracts/module-a/**`）、
  `scripts/**`、`.agent/**`、锁文件、CI。
- **契约**：`contracts/module-a/v1.yaml`、`contracts/module-b/v1.yaml` 均未改动（仍 `approved`），
  无 breaking、无未受理提案需求。
- **跨模块合规**：夹具只从 A 契约 `implementation` 取 `module_path` / `factory`，
  测试内无字面 `ledger` / `LedgerService` / `modules/module-a`；唯一硬编码是契约文件路径
  `contracts/module-a/v1.yaml`（B 契约 `implementation.requires[].from` 指向的位置）。
  未 import A 的内部函数，未读 `modules/module-a/**` 源码。
- **脱离 mock**：`LEDGER_MOCK` 与 `importlib.util` 加载函数已删；
  `grep -rn "module-a/mocks" tests/modules/module-b --include='*.py'` → exit 1（无命中）。
  仓库内 `contracts/module-a/mocks/` 仍在，由 `TASK-MODULE-A-004` 负责删除。
- **`_ExplodingLedger`**：B 自带 stub，只用于「非法输入不触达上游」的顺序用例，
  不替代 A 实现、不依赖上游文件，不计 finding。

## 门禁验证（orchestrator 在 `../worktrees/worker-module-b` 复跑）

| 门禁 | 命令 | 结果 |
|---|---|---|
| unit（B） | `uv run pytest tests/modules/module-b tests/contracts/module-b` | PASS exit 0（43 passed） |
| unit（全仓） | `uv run pytest` | PASS exit 0（157 passed, 1 skipped；skip 属 A-004 待清的 mock 断言） |
| lint | `uv run ruff check .` | PASS exit 0（All checks passed） |
| format | `uv run ruff format --check .` | PASS exit 0（9 files already formatted） |
| typecheck | `uv run mypy .` | PASS exit 0（9 source files） |
| contract | `bash scripts/contract-check.sh --base <merge-base>` | PASS exit 0（契约 2 份，失败 0） |
| ownership | `bash scripts/ownership-check.sh <merge-base> HEAD --owner worker-module-b` | PASS exit 0（2 个文件全在范围内） |
| A-004 前置：删 mock 后 B 套件 | 临时副本删除 `contracts/module-a/mocks/` 后 `pytest tests/modules/module-b tests/contracts/module-b` | PASS exit 0（43 passed） |
| integration / security | `quality-gates.yaml` 仍 `TBD` | NOT_CHECKED |
| CI | 仓库无 `.github/workflows/`，PR #4 无 checks | NOT_CHECKED |

## 未验证项

| 项 | 原因 | 需要谁做什么 |
|---|---|---|
| integration / security 门禁 | 命令仍 `TBD`，无跨模块用例与扫描配置 | orchestrator 接线或显式豁免 |
| PR #4 CI | 未接线，无 status check | orchestrator，合并证据记 NOT_CHECKED |
| `mocks/` 实际删除 | 本任务只解除依赖，删除归 A-004，且删契约 `mocks` 节需先提提案 | 按 DAG 顺序：B-002 合并 → A-004 提案 → A-004 |

## Orchestrator 处置

1. 结论落盘（本文件）。
2. F1 记为 `TASK-MODULE-B-003`（backlog，owner `worker-module-b`），
   不阻塞本 PR；`sys_path` → `package` 迁移前必须完成。
3. 合并由人决定，Agent 不合并。合并后 `TASK-MODULE-B-002` 置 `done`，
   `TASK-MODULE-A-004` 的 `blocked_by` 解除；派发 A-004 前先补「删 `mocks` 节」提案。