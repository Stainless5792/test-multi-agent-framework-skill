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
## 事后复核补充（2026-11-30，PR #4 已合并 `dcb0436`）

复核在合并后进行，结论不变（APPROVE），补记四条：

| ID | 级别 | 问题 | 处置 |
|---|---|---|---|
| F2 | Low | 夹具写死契约路径 `contracts/module-a/v1.yaml`，与 B 契约 `implementation.requires[0].from` 是同一事实的第二份来源；A 契约升 v2 时两处会静默不同步 | 记入 `TASK-MODULE-B-004` backlog：从 `requires[0].from` 取路径，或加一条「两处一致」断言 |
| F3 | Low | `importlib.import_module("ledger")` 把裸模块名放进进程级 `sys.modules`，若将来出现第二个同名模块会静默取错实现 | 记入 `TASK-MODULE-B-004`：加 `Path(module.__file__).is_relative_to(ROOT / module_path)` 断言（不要改 `spec_from_file_location`，会与「factory 写全名」的约定冲突） |
| F4 | Info | B 的 unit 门禁现在执行 A 的真实实现，unit 与 integration 的失败面重叠（A 的行为变更会直接打红 B 的 unit） | 属方案 A 的既定取舍；不再改门禁，但评审时不要把 A 的回归误判成 B 的 |
| F5 | Medium（流程） | 派发评审时目标漂移（简报写 `c97b32b`，实际 HEAD 已到 B-003 的 `cccb0e9`），门禁输出被算到了错误的任务上 | **已采纳为流程规则**：此后派发评审一律钉死 SHA 并在简报里注明「已合并/未合并」；A-004 / B-003 两份评审已按此执行 |
| F6 | 重要 | A 的契约测试仍 `spec_from_file_location` 加载 mock，删目录会在 collection 阶段直接炸（不是 skip） | 已覆盖在 A-004 验收项里（`MOCK_PATH` / mock 夹具清掉），并在 PR #6 评审中专门核对 |
