# Review: TASK-MODULE-B-003 / PR #5

- 目标：`feature/module-b-TASK-MODULE-B-003` @ `cccb0e9`（`de345e3` 实现 + `cccb0e9` 报告）
- Base：`origin/main`（merge-base `bf63962`）
- Reviewer：reviewer（只读子 agent）
- 日期：2026-11-30

## 结论

**APPROVE_WITH_FOLLOWUPS**

核心验收（`_resolve_module` 读 `implementation.bootstrap`，仅 `sys_path` 时注入）已落地，
变异分析证明断言能捕捉回退；用例 43 → 46，skip 未增加，生产代码零改动。
唯一 Medium 是同一加载逻辑在 `tests/contracts/module-b/**` 仍有无条件注入的第二份副本——
本任务 `forbidden_paths` 禁改该路径，属 DAG 切分遗留，需在 `TASK-MODULE-A-002` 前收口。

## 发现

| ID | 级别 | 问题 | 处置 |
|---|---|---|---|
| F1 | Medium | `tests/contracts/module-b/test_report_contract.py:23-27` 仍是第二份加载器，无条件 `sys.path.insert`，不看 `bootstrap`；本 PR 只修了 `tests/modules/module-b`，两份实现开始分叉 | 新开 `TASK-MODULE-B-005`（loader 去重），`blocked_by` 写明必须在 A-002 之前完成 |
| F2 | Low | 未知 `bootstrap` 值不进 `sys_path` 也不报错，落到 `import_module` 才可能失败；无探针用例 | 可选加固；`contract-check.sh` 已把枚举锁在 `package\|sys_path`，非法值进不了仓库 |
| F3 | Low | 交付报告 `HEAD: de345e3` 与最终 `cccb0e9` 不一致，ownership 文件数因此从 1 变 2 | 报告口径问题，无需改代码；后续报告写最终交付 commit 或在 VERIFY 后复跑 |
| F4 | Info | 两个探针用例只做前置清理，`sys_path` 分支会把假路径永久留在 `sys.path[0]` | 用 try/finally 或 fixture 收尾；优先级低，并入 B-005 |
| F5 | Info | B 自身仍写死 `ROOT/"modules/module-b"` 与 `"report"`，无条件注入；既有代码，不在本任务验收内 | 与 B-004 一并处理 |

## 核对通过项

- 只按契约：`grep -rn "modules/module-a|LedgerService|\"ledger\"" tests/modules/module-b` 零命中；`module_path`/`factory`/`bootstrap` 全部来自传入的 `implementation`。
- 变异分析：删掉 bootstrap 读取 → `[package-False]` 断言变红；硬编码 `sys_path` → 变红；删 `.get` 默认值 → `test_missing_bootstrap_defaults_to_sys_path` 变红。断言用 `is expect_inserted` 锁布尔，不是弱断言。
- 断言未削弱：diff 唯一删除行是 `if module_path not in sys_path:`；用例 43 → 46，全仓 skip 仍 1 条（属 A-004 范围）。
- 越界 / 共享层：none（2 文件，其一为预留交付目录）。

## 门禁验证（`cccb0e9`）

| 门禁 | 结果 |
|---|---|
| contract | PASS exit 0（契约 2 份，失败 0） |
| ownership | PASS exit 0（2 文件） |
| unit（B + 契约） | PASS exit 0（46 passed） |
| unit（全仓） | PASS exit 0（160 passed, 1 skipped） |
| lint / format / typecheck | PASS exit 0（9 files） |
| integration / security / CI | NOT_CHECKED（`TBD`；无 `.github/**`，PR checks 为 0） |

## 未验证项

| 项 | 原因 | 需要谁执行什么 |
|---|---|---|
| 变异实测 | reviewer 会话只读，不能落临时副本；仅静态变异分析 | 有写权限者可在副本复跑；结论置信度高但不记 PASS |
| `bootstrap=package` 的真实 import | 测试 stub 了 `importlib.import_module`；A 契约当前是 `sys_path` | A-002 迁移时用真实包跑一次 |
| 未知 bootstrap 的失败语义 | 无用例（F2） | 可选加固 |
| CI / mergeable | 仓库无 Actions | 合并前由 orchestrator 跑 `merge-ready.sh` 记 NOT_CHECKED |

## Orchestrator 处置

- F1 新开 `TASK-MODULE-B-005`，不阻塞本 PR，但排在 `TASK-MODULE-A-002`（package 迁移）之前。
- F2/F4/F5 并入 B-005（同一文件，一次改完）。
- F3 记口径规则：交付报告的 `HEAD` 必须是最终交付 commit。