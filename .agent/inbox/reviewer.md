# Inbox: reviewer

- 任务：`TASK-MODULE-A-004` 只读审查（不是实现任务）
- 下发：orchestrator，2026-11-30
- 分支：`feature/module-a-TASK-MODULE-A-004`（tip `b117393`）
- 你在项目根（main 工作区）运行，`--no-worktree`。用
  `git diff origin/main...feature/module-a-TASK-MODULE-A-004` 与 `git show <ref>:<path>` 取证，
  不要 checkout、不要切分支。

## 审查范围

1. base = `origin/main`（`d29f844`），target = `b117393`，2 个提交
   （`79b4056` 删除 mock 与相关测试、`b117393` 交付报告）。
2. **提案逐项核对**：执行是否与 `contracts/module-a/proposals/20261130-remove-mocks.md`
   （accepted，additive/minor）一致——契约 `mocks` 节删除、`contracts/module-a/mocks/` 目录删除、
   `test_ledger_parity.py` 删除、`MOCK_PATH` / `test_mock_is_standalone` / mock 夹具清理。
   多删少删都要报。
3. **契约事实未被误改**：`contract.version: v1`、`status: approved`、`stability: stable`
   与其它节（methods / types / error_codes / error_surface / implementation / contract_tests）
   是否除 `mocks` 外零变化。用 `git diff <base>...<head> -- contracts/module-a/v1.yaml` 逐行看。
4. **实现零改动**：`modules/**` 不应出现在 diff 里。若实现也改了，记 High（本任务只该删 mock 与测试）。
5. **测试不是空转**：确认删除的是「只为核心为 mock 的用例」，真实实现的契约测试仍覆盖
   `create_account` / `record_entry` / `get_balance` / `list_entries` 与 6 个错误码；
   全仓 `pytest` 应 0 skipped。挑 1–2 个断言做删改前后对比（只读），确认没有顺带削弱断言。
6. **证据复核**：交付报告 `docs/reviews/deliveries/worker-module-a/TASK-MODULE-A-004-delivery.md`
   的命令与退出码是否可复现；重点 `uv run pytest`（117 passed, 0 skipped）、
   `contract-check`、`ownership-check`。
7. **门禁现实**：`integration` / `security` 仍 `TBD`，仓库无 `.github/workflows/`，PR 未开。
   这三项写 `NOT_CHECKED` 并注明原因，不得默认为通过。

## 输出

- 结论只能是 `APPROVE` / `APPROVE_WITH_FOLLOWUPS` / `REQUEST_CHANGES` / `BLOCKED`。
- 发现表（级别 / `file:line` / 问题 / 建议处置）+ 门禁验证表（命令 / 退出码 / 关键输出）。
- 你不写文件；结论由 orchestrator 落盘到 `docs/reviews/TASK-MODULE-A-004-review.md`。
- 末尾必须有「## 下一步」块。