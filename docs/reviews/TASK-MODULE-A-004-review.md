# TASK-MODULE-A-004 评审

- 生成: 2026-12-01T10:19:55+08:00
- Reviewer session: ses_dd0a0d4ebffeIlN978OW2Wkd8d
- VERDICT: APPROVE_WITH_FOLLOWUPS

## Reviewer 输出

# 审查结论 TASK-MODULE-A-004

**基线 / 目标**

- worktree: `/Users/kyma/Downloads/git_repos/worktrees/worker-module-a`
- branch: `feature/module-a-TASK-MODULE-A-004`，HEAD `3fd87e59e566d1b0c7147a70680d53ee1f1ce781`
- base: `origin/main` `d9af73296215a3900eaf2da83f8de320e8f334ca`（inbox 称分支从 `e22336e` 起建；merge-base 无法在只读 harness 中确认，未假设）
- 审查方式：`git diff origin/main...HEAD` 全量读；`git status --short` 干净；只读审查，未改任何文件。
- 交付报告：`docs/reviews/deliveries/worker-module-a/TASK-MODULE-A-004-delivery.md`（已读全文 67 行，格式符合协议交付模板）

**变更文件（7，merge-base 对比 `origin/main...HEAD`）**

`contracts/module-a/CHANGELOG.md`、`contracts/module-a/mocks/ledger_service.py`（删）、`contracts/module-a/v1.yaml`、`docs/reviews/deliveries/worker-module-a/TASK-MODULE-A-004-delivery.md`（增）、`modules/module-a/README.md`、`tests/contracts/module-a/test_ledger_contract.py`、`tests/contracts/module-a/test_ledger_parity.py`（删）。

**任务核对（TASK-MODULE-A-004 `.agent/task-dag.yaml:222-254` + `.agent/inbox/worker-module-a.md`）**

- 任务要求四件事，全部达成：删 `v1.yaml` 的 `mocks` 节；删 `contracts/module-a/mocks/`；删 `tests/contracts/module-a/test_ledger_parity.py`；删 `test_mock_is_standalone` + 参数化 mock 引用 + `MOCK_PATH`/`_load_mock`。
- 契约其余不动：`version: v1` / `status: approved` / `stability: stable` 不变；实现 `modules/module-a/ledger.py` 未动。
- 契约变更走提案：`contracts/module-a/proposals/20261130-remove-mocks.md`（提案人 orchestrator，**accepted additive/minor**，不升 major）；inbox 也称提案已受理不要再写提案；CHANGELOG 记一条 minor。`contract-check` 实测通过。
- 全仓 `uv run pytest` 0 skipped → 实测等价 `.venv/bin/python -m pytest -p no:cacheprovider` **117 passed, 0 skipped**。

## 1. 发现表

| 严重度 | 文件:行 | 问题 |
|---|---|---|
| **Medium** | `modules/module-a/README.md:79-95`（变更区）；边界依据 `.agent/task-dag.yaml:229-238`、`.agent/inbox/worker-module-a.md:32-33` | **任务级越界**。TASK-MODULE-A-004 `allowed_paths` 仅 `contracts/module-a/**` + `tests/contracts/module-a/**`，`forbidden_paths` 含 `modules/**`；inbox 明确「不要动 modules/**（实现已合入，本任务不改实现）」。改动仅为清理指向已删 mock 的过期文案（删 `contracts/module-a/mocks/ledger_service.py` 指向、删「mock 与真实实现的类不同」、补 `implementation` 接入说明），无功能影响，且消除了 origin/main 上 README 对已删文件的悬空引用。但 repo 级 `ownership-check`（`.agent/file-ownership.md:9` worker-module-a 拥有 `modules/module-a/**`）会放行，故本 finding 不来自门禁脚本。建议 orchestrator 显式接受范围例外，或要求 worker 回退本 README 改动、另开清理任务。（注：实现前主线已前进，origin/main 上同一 README 仍含 mock 引用；三点 diff 不把这算作本分支改动。） |
| **Medium** | `docs/reviews/deliveries/worker-module-a/TASK-MODULE-A-004-delivery.md:18`（CROSS-MODULE）vs `:9`/`:22-24`（CHANGED/补记）；`:16` vs `:53-54` | **交付自报不一致**。CROSS-MODULE 写「未改 contracts/module-b/**、modules/**、shared/**」，但本分支改了 `modules/module-a/README.md`（CHANGED 第 6 项 + 补记已承认）；字面「未改 modules/**」与 diff 冲突（对 `worker-module-b` 关键的是 `modules/module-b/**` 未动，事实成立）。另：原 VERIFY 行 `ownership-check … 全部 5 个文件`，最终实测为 7 个文件；补记 `:54` 已更正为 7，但 `:16` 原行未改。建议修订自报。 |
| **Low** | `.opencode/agents/worker-module-a.md:19`；`.opencode/agents/worker-module-b.md:12`；`.agent/inbox/worker-module-b.md:9-15`；`.agent/task-dag.yaml:46,154,175`；`contracts/module-a/CHANGELOG.md:20`；历史交付/提案文档 | **残留 mock 引用（不在本 diff，不可由本任务改）**。mock 删除后，orchestrator 所有的 agent 指令/收件箱、历史记录仍提及 `contracts/module-a/mocks/**`。origin/main 版本措辞较软（mock 为可选脚手架、上游已合入不用、`替换后不要保留对 mock 的引用`），但 `.opencode/agents/worker-module-a.md:19` 仍写「提供下游 mock：`contracts/module-a/mocks/ledger_service.py`」。`.opencode/**`、`.agent/**` 禁止本 worker 改。CROSS-MODULE 已写明 B 已脱离；建议 orchestrator 后续清理。最终合并态未验证。 |
| **Low** | `docs/reviews/deliveries/worker-module-a/TASK-MODULE-A-004-delivery.md:19`（RISKS）vs `.agent/workers/worker-module-a.json:8` | **推送/PR 记录矛盾**。交付 RISKS 称「未 push、未开 PR（需用户明确确认）」、下一步建议 push+PR；心跳（git-ignored，不在 diff）称「分支已 push，PR #6 OPEN」。本只读 harness 不查远端、不查 CI/PR，无法核实；与本任务 diff 正确性无关，建议 orchestrator 核对。 |
| Info | `contracts/module-a/v1.yaml` | `mocks` 节删除是接口面收缩，但 mocks 非接口约定（协议 Mock 规则 + 提案），唯一消费者 `worker-module-b` 已按 `implementation` 接入真实实现（TASK-MODULE-B-002），无 breaking。另：文件末尾无换行为既有状态，未改。 |

**无发现**：无 Blocker；无未受理 breaking 变更；无 `shared/**`、锁文件（`uv.lock`/`*.lock`）、CI（`ci/**`、`.github/workflows/**`、`.gitlab-ci.yml`）、`scripts/**`、`.agent/**`、`.opencode/**`、`contracts/module-b/**`、`modules/module-b/**`、`tests/modules/**` 改动；无「两个 Agent 互相读源码」（改动不读 `modules/module-b`）；无「共享路径双写」；无 `shared/` 双写。

## 2. 契约核对（checklist 2）

- **每个方法可达**：`LedgerService` 暴露 `create_account` / `record_entry` / `get_balance` / `list_entries`（`modules/module-a/ledger.py:156,175,203,218`）；实现本任务未动；契约测试实测 **33 passed**。
- **`list_entries` `from` 形态**：契约 `from_parameter`；`**{"from": ...}` 与 `from_` 等价（`ledger.py:218-226`）；契约测试锁死。
- **错误码**：契约 6 个错误码 `INVALID_CURRENCY / DUPLICATE_ACCOUNT_NAME / ACCOUNT_NOT_FOUND / INVALID_AMOUNT / INVALID_CATEGORY / INVALID_DATE_RANGE`；实现 `ERROR_HTTP_STATUS` 与 `LedgerError` 暴露 `code/http_status/retryable`，`code` 取值域 = `error_codes`（`ledger.py:18-42`）；错误码可触发性由契约测试覆盖（`test_error_tables_match_contract` 等，33 passed）。本任务未动实现/错误码。
- **`error_surface`**：未改。
- **无未走提案的 breaking 变更**：`v1.yaml` diff 仅删 `mocks`；proposal accepted additive/minor；`contract-check`（含 `--base origin/main`）exit 0「契约: 2 份，失败 0」；无新提案被本分支越权自写（已有 orchestrator 提案被执行）。
- **Mock 规则**：上游实现已合入且唯一消费者已切真实实现 → 删 mock + `mocks` 节；删除只为 mock 存在的测试；无「mock 与真实实现同时存在」。真实实现契约测试覆盖不降（33 passed；全仓 117）。
- **测试弱化核查**：`test_ledger_contract.py` 仅去掉 mock 参数化与 mock-only 断言，真实实现断言不变；`test_ledger_parity.py` 仅在 mock 删除后删除；全仓 117 passed 0 skipped；未发现「让测试通过但不修根因」。

## 3. 边界核对（checklist 3）

- repo 级：`scripts/ownership-check.sh origin/main HEAD` **exit 0「全部 7 个文件都在所有权范围内」**；`--owner worker-module-a` **exit 0**。`.agent/file-ownership.md` 下各文件所有者均 `worker-module-a`。
- 未碰 `shared/**`、`contracts/module-b/**`、`modules/module-b/**`、`tests/modules/**`、`tests/contracts/module-b/**`、`scripts/**`、`.agent/**`、`.opencode/**`、`ci/**`、CI 工作流、`pyproject.toml`、`uv.lock`、任何 `*.lock`、`migrations/**`、`AGENTS.md`、`.gitignore`。
- **任务级越界**见发现表 Medium 第 1 条：`modules/module-a/README.md` 不在本任务 `allowed_paths`、且 `modules/**` 在 `forbidden_paths`/inbox 禁区内。repo 级门禁不判任务级范围，故门禁绿 ≠ 任务边界合规。
- 交付报告落在预留 `docs/reviews/deliveries/worker-module-a/**`。无 shared 双写、无跨 worker 读源码（本分支层面）。

## 4. 证据可复现性（checklist 4）

- 交付 `VERIFY` 中 contract-check / ownership-check 两条**独立复现**（输出吻合）。
- `uv run pytest exit=0 117 passed … 0 skipped`：`uv run` 在本审查 harness 被拒，**不能逐字复现 uv 变体**；等价 `.venv/bin/python -m pytest -p no:cacheprovider` **exit 0, 117 passed**；A 契约子集 33 passed；B 跨模块子集 43 passed（验证「删 mock 后 B 套件绿」前置）。计数/exit 与交付吻合，但 ruff/mypy 计数未独立复现。
- `uv run ruff check .` / `uv run ruff format --check .` / `uv run mypy .`：本 harness **不允许**运行，未独立复现（交付自报 exit=0；标 NOT_VERIFIED，非判失败）。
- 交付 `grep -rn module-a/mocks modules/` exit=1 零命中：用只读 grep 复现 `modules/` 零命中；但仓库其他 orchestrator 路径仍有残留（见 Low finding）。
- 交付 `git diff`/`git status` 快照：与我事后 `git diff origin/main...HEAD`（7 文件）、`git status --short`（干净）吻合；补记中「本轮未动 contracts/tests」指该轮工作区，对 `origin/main` 总体仍有本分支先前提交的 contracts/tests 改动。
- HEAD 表述：`79b4056…` 为代码提交，最终分支末端 `3fd87e5…`（docs 提交），与实际 `git log -1` 吻合。
- **CI 是否真的绿：NOT_VERIFIED**。本只读审查无 CI/PR 访问；worktree 内 `ci/**` 仅模板且未改；PR #6 状态无法核实（见 Low finding）。

## 5. 门禁验证表

| 命令 | 退出码 | 关键输出 |
|---|---|---|
| `git diff origin/main...HEAD`（全量） | 0 | 7 文件；仅 contracts/module-a + tests/contracts/module-a + modules/module-a/README + delivery doc；无 shared/锁/CI/scripts/.agent/.opencode |
| `git status --short` | 0 | （空，干净；审查后仍干净） |
| `bash scripts/contract-check.sh` | 0 | `契约: 2 份，失败 0` |
| `bash scripts/contract-check.sh --base origin/main` | 0 | `契约: 2 份，失败 0`；无未批准 breaking |
| `bash scripts/ownership-check.sh origin/main HEAD` | 0 | `全部 7 个文件都在所有权范围内` |
| `bash scripts/ownership-check.sh origin/main HEAD --owner worker-module-a` | 0 | `全部 7 个文件都在所有权范围内` |
| `.venv/bin/python -m pytest -p no:cacheprovider` | 0 | `117 passed in 0.64s`，0 skipped（满足任务「全仓 0 skipped」） |
| `.venv/bin/python -m pytest -p no:cacheprovider tests/contracts/module-a` | 0 | `33 passed` |
| `.venv/bin/python -m pytest -p no:cacheprovider tests/modules/module-b tests/contracts/module-b` | 0 | `43 passed`（删 mock 后跨模块 B 套件绿） |

**NOT_VERIFIED（未验证，非判定为通过）**

- `uv run ruff check .`（lint，pre-review 门禁）— harness 拒绝 `uv run`/ruff；worker 自报 exit=0。
- `uv run ruff format --check .`（format 门禁）— 同上。
- `uv run mypy .`（typecheck 门禁）— 同上。
- 逐字 `uv run pytest` 变体 — `uv run` 被拒；已用 `.venv/bin/python -m pytest -p no:cacheprovider` 复现等价结果 117 passed 0 skipped。
- `uv run pytest tests/contracts/module-a`（契约 `contract_tests.command`）— uv 变体未跑；等价 `.venv` 跑 33 passed。
- integration 门禁（`.agent/quality-gates.yaml` `command: TBD`，`blocked_if_tbd: true`；任务 A-004 verify_cmds 未含）— NOT_VERIFIED；若按 quality-gates「TBD=BLOCKED」严格判，合并阶段需 orchestrator 解除。
- security 门禁（`command: TBD`）— NOT_VERIFIED。
- `bash scripts/merge-ready.sh TASK-MODULE-A-004` / `scripts/integration-check.sh`（pre-merge；九条 + NOT_CHECKED 语义）— 不在本只读审查 harness 白名单；NOT_VERIFIED；合并前必须由 orchestrator/人跑。
- CI 真实绿色（PR/CI 状态）— 无 CI 访问；NOT_VERIFIED（且不默认为通过）。
- push / PR #6 / 远端状态 — 无远端访问；NOT_VERIFIED。
- 被拒命令不重试换写法（`git rev-parse`/`git ls-files`/`ls`/`git merge-base` 等被拒），相关信息已尽量用允许的只读 git + read + grep 获取；无法获取者记 NOT_VERIFIED。

## 下一步
1. 由 orchestrator 落盘评审结论 → `docs/reviews/TASK-MODULE-A-004-review.md`；处理 Medium 任务越界（接受 README 范围例外或回退）与交付自报修订。
2. 合并前运行 `bash scripts/merge-ready.sh TASK-MODULE-A-004` → `bash scripts/merge-ready.sh TASK-MODULE-A-004`；并核实 CI 真实绿与 PR 状态（本审查 NOT_VERIFIED）。
3. 人工合并（Agent 不合并）；合并后清理 orchestrator 所有的残留 mock 引用（`.opencode/agents/*`、`.agent/inbox/*` 等）。
- 等你决定：Medium 任务越界处理方式（建议默认：接受本 README 清理为「删 mock」任务配套，但记录范围例外；或回退 `modules/module-a/README.md` 改动另开清理任务）；integration/security TBD 门禁是否阻塞合并（建议默认：按 quality-gates 严格判，合并前必须由 orchestrator 解除）。
- 当前阻塞：无硬阻塞；但 lint/format/typecheck、merge-ready、integration、security、CI、push/PR 均 NOT_VERIFIED，合并前需补验。
VERDICT: APPROVE_WITH_FOLLOWUPS
