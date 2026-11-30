# Review: TASK-MODULE-A-004 / PR #6

- 目标：`feature/module-a-TASK-MODULE-A-004` @ `3fd87e5`（`79b4056` 删 mock、`b117393` 报告、`3fd87e5` README 收口）
- Base：`origin/main`（merge-base `46b3dd9`）
- Reviewer：reviewer（只读子 agent）+ orchestrator 复核
- 日期：2026-11-30

## 结论

**APPROVE_WITH_FOLLOWUPS**

删 mock 的范围与验收项逐条对上：mock 本体 253 行、`test_ledger_parity.py` 242 行（比对对象消失后纯冗余）、
契约 `mocks` 节、`MOCK_PATH` 与 `test_mock_is_standalone` 及其参数化全部清掉；断言面无弱化
（4 方法集合、6 错误码双向、`semantics` 键集合 `==`、`implementation` 解析全部保留）。全仓 **117 passed / 0 skipped**。

## 发现

| ID | 级别 | 问题 | 处置 |
|---|---|---|---|
| F1 | Medium | `modules/module-a/README.md:92` 仍指向已删的 mock，`grep -rn "module-a/mocks" modules/` 有 1 命中 | **已修**（`3fd87e5`）：下游节改为指向契约 `implementation`；异常口径节删除「mock 与真实实现的类不同」。复核 `grep -rn "module-a/mocks" modules/` → 零命中 |
| F2 | Low | 框架层 7 处仍把 mock 写成硬约定，与 A-004 做法矛盾 | **已修**（`45ce8fd`，orchestrator）：agent 定义、协议、状态机、契约格式、模板、contracts/README 统一为「可选脚手架，上游合入后删」 |
| F3 | Low | 交付报告 `HEAD` 写 `79b4056`，最终分支末端是 `3fd87e5` | 报告已注明「代码提交 / 报告随其后一笔 docs 提交」 |
| F4 | Info | `contract-check.sh` 不看 `mocks` 节，它 exit 0 不能证明删节合规 | 合规依据是 `proposals/20261130-remove-mocks.md` 的 accepted 判定；机械化校验记为待办 |

## 核对通过项

- 契约变更走提案：`contracts/module-a/proposals/20261130-remove-mocks.md` 已标 accepted，`CHANGELOG.md` 有对应条目；`v1.yaml` 只有 `mocks` 一个 hunk，`implementation` / `error_surface` / 四个方法的 `semantics` 逐字未变。
- 断言未弱化：对比 `79b4056^`，只删了 mock 相关符号与无用 import；无恒真断言、无空参数化。
- 覆盖未丢失：parity 的 13 个场景在真实实现侧仍有对应用例（日期严格形态 / 控制字符 / 6 个错误码 / 排序 / `as_of` / 缺省归一化 / 跨币种重名）。
- 越界 / 共享层：none；7 文件全在 `contracts/module-a/**`、`tests/contracts/module-a/**`、`modules/module-a/README.md`（本轮授权）与预留交付目录。

## 门禁验证（`3fd87e5`，orchestrator 复跑）

| 门禁 | 结果 |
|---|---|
| contract | PASS exit 0（契约 2 份，失败 0） |
| ownership | PASS exit 0（7 文件） |
| unit | PASS exit 0（117 passed, 0 skipped） |
| lint / format / typecheck | PASS exit 0（7 files） |
| integration / security / CI | NOT_CHECKED（`TBD`；无 `.github/**`） |

## 未验证项

| 项 | 原因 | 需要谁执行什么 |
|---|---|---|
| integration / security | 门禁命令仍 `TBD` | orchestrator 定义命令与扫描配置 |
| CI | 仓库无 `.github/workflows/` | orchestrator 接线 |
| `mocks` 节的机械校验 | `contract-check` 不看该键 | 可选：给脚本加校验规则 |

## Orchestrator 处置

F1 与 F2 均已修；F3 由报告注明；F4 记为门禁改进待办。合并后 `contracts/module-a/mocks/` 不再存在，
`TASK-MODULE-B-002`/`B-003` 已确认不再依赖它。