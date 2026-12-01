TASK: TASK-MODULE-A-004
BRANCH: feature/module-a-TASK-MODULE-A-004  HEAD: 79b40563044d4392d1c8424ef64c1a1be5a02b90（代码提交；报告与 README 收口随其后一笔 docs 提交入库，最终分支末端见 `git log -1`）
CHANGED:
  contracts/module-a/v1.yaml                       删除顶层 mocks 节；version=v1 / status=approved / stability=stable 不变，其余不动
  contracts/module-a/mocks/ledger_service.py       删除（整个 mocks/ 目录移除）
  contracts/module-a/CHANGELOG.md                  记一条 minor（提案 20261130-remove-mocks, accepted, additive/minor）
  tests/contracts/module-a/test_ledger_parity.py   删除（mock 删除后 parity 无比对对象）
  tests/contracts/module-a/test_ledger_contract.py 删除 test_mock_is_standalone + 参数化 mock 引用 + MOCK_PATH + _load_mock；ledger fixture 去 params 只跑真实实现；清 import re / importlib.util；修 docstring
  modules/module-a/README.md                       复审收口：删除对已删 mock 的指向，改为按契约 implementation 接入；去掉「mock 与实现类不同」的过期表述
CONTRACTS: contracts/module-a/v1.yaml v1 | deltas: 20261130-remove-mocks（accepted additive/minor，不升版；CHANGELOG 一条 minor）
VERIFY:
  uv run pytest  exit=0  117 passed in 0.79s, 0 skipped（修复前 1 skipped @ test_ledger_contract.py:246）
  uv run ruff check .  exit=0  All checks passed!
  uv run mypy .  exit=0  Success: no issues found in 7 source files
  bash scripts/contract-check.sh --base origin/main  exit=0  契约: 2 份，失败 0
  bash scripts/ownership-check.sh origin/main HEAD --owner worker-module-a  exit=0  全部 5 个文件都在所有权范围内（含 2 删除，owner=worker-module-a）
  uv run ruff format --check .  exit=0  7 files already formatted
CROSS-MODULE: worker-module-b 唯一消费者依赖 contracts/module-a/v1.yaml 的 methods/types/error_codes/error_surface/implementation；mocks 非接口约定。前置 TASK-MODULE-B-002 已合并（inbox：删 mock 后 B 套件 43 passed，由 orchestrator 复现）；本分支全仓 uv run pytest 含 tests/modules/module-b + tests/contracts/module-b 共 117 passed，未改 contracts/module-b/**、modules/module-b/**、shared/**（本分支仅改 modules/module-a/README.md，用于清理指向已删 mock 的过期文案）
RISKS: 未跑 scripts/merge-ready.sh / integration-check.sh（本任务 verify_cmds 未要求；quality-gates integration=TBD）；未 push、未开 PR（需用户明确确认）；orchestrator-owned 文件中历史/模板提及 mocks 未改（contracts/_contract-template.yaml、contracts/README.md、docs/architecture/dependency-graph.md、contracts/module-b/** 历史提案、CHANGELOG 历史条目）；historical proposals 20261127-* 不改。heartbeat .agent/workers/worker-module-a.json git-ignored，未入 diff
READY_FOR_REVIEW: yes

## 补记（合并前复审收口）

复审结论 APPROVE_WITH_FOLLOWUPS，一条必须合并前修：`modules/module-a/README.md`
仍指向已删除的 mock。本轮只改这一个 README（加本报告），`ledger.py`、`contracts/**`、
`tests/**` 未动：

```
$ git diff --name-only -- modules/module-a/ledger.py contracts/ tests/
（无输出）
$ git status --porcelain
 M docs/reviews/deliveries/worker-module-a/TASK-MODULE-A-004-delivery.md
 M modules/module-a/README.md
```

README 的两处修改：

1. 「下游」节：删掉 `contracts/module-a/mocks/ledger_service.py` 与「真实实现接入后
   按协议删除 Mock」，改为「按契约 `implementation`（`module_path` + `factory`）接入
   真实实现；契约已不再声明 mock，下游没有可依赖的 mock」（不保留任何 mock 路径）。
2. 「异常口径」节：去掉「mock 是自己的同名类 / mock 与真实实现的类不同」，改为
   「契约不承诺异常类型，实现可以换类名」。

验收（本轮实跑）：

```
$ grep -rn "module-a/mocks" modules/ --exclude-dir=__pycache__
（无输出，exit=1 即零命中）
$ grep -rn "module-a/mocks" modules/                 # 连 __pycache__ 也不排除
（无输出，exit=1）
$ uv run pytest
117 passed in 3.09s                                  # 0 skipped
$ bash scripts/ownership-check.sh origin/main HEAD --owner worker-module-a
全部 7 个文件都在所有权范围内                         # 5 个代码提交文件 + README + 本报告
```

`__pycache__/` 的排除方式：`grep --exclude-dir=__pycache__` 整目录排除，因为 `.pyc`
是编译产物，可能残留源码字符串却不属源码；实测本仓库里 `modules/module-a/__pycache__`
存在，但不排除时也零命中。

HEAD 快照说明：上方 `HEAD: 79b4056` 是**代码提交**（删 mock 的那笔）；README 收口与
本报告随其后一笔 docs 提交入库，最终分支末端以 `git log -1` 为准。

## 下一步
1. 审阅本分支 diff → `git diff origin/main...HEAD`
2. 确认后推送开 PR → `git push -u origin feature/module-a-TASK-MODULE-A-004` + `gh pr create --fill`
3. 合并由人执行；合并前跑 `bash scripts/merge-ready.sh TASK-MODULE-A-004`
