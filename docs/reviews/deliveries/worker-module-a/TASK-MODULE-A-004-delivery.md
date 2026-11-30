TASK: TASK-MODULE-A-004
BRANCH: feature/module-a-TASK-MODULE-A-004  HEAD: 79b40563044d4392d1c8424ef64c1a1be5a02b90
CHANGED:
  contracts/module-a/v1.yaml                       删除顶层 mocks 节；version=v1 / status=approved / stability=stable 不变，其余不动
  contracts/module-a/mocks/ledger_service.py       删除（整个 mocks/ 目录移除）
  contracts/module-a/CHANGELOG.md                  记一条 minor（提案 20261130-remove-mocks, accepted, additive/minor）
  tests/contracts/module-a/test_ledger_parity.py   删除（mock 删除后 parity 无比对对象）
  tests/contracts/module-a/test_ledger_contract.py 删除 test_mock_is_standalone + 参数化 mock 引用 + MOCK_PATH + _load_mock；ledger fixture 去 params 只跑真实实现；清 import re / importlib.util；修 docstring
CONTRACTS: contracts/module-a/v1.yaml v1 | deltas: 20261130-remove-mocks（accepted additive/minor，不升版；CHANGELOG 一条 minor）
VERIFY:
  uv run pytest  exit=0  117 passed in 0.79s, 0 skipped（修复前 1 skipped @ test_ledger_contract.py:246）
  uv run ruff check .  exit=0  All checks passed!
  uv run mypy .  exit=0  Success: no issues found in 7 source files
  bash scripts/contract-check.sh --base origin/main  exit=0  契约: 2 份，失败 0
  bash scripts/ownership-check.sh origin/main HEAD --owner worker-module-a  exit=0  全部 5 个文件都在所有权范围内（含 2 删除，owner=worker-module-a）
  uv run ruff format --check .  exit=0  7 files already formatted
CROSS-MODULE: worker-module-b 唯一消费者依赖 contracts/module-a/v1.yaml 的 methods/types/error_codes/error_surface/implementation；mocks 非接口约定。前置 TASK-MODULE-B-002 已合并（inbox：删 mock 后 B 套件 43 passed，由 orchestrator 复现）；本分支全仓 uv run pytest 含 tests/modules/module-b + tests/contracts/module-b 共 117 passed，未改 contracts/module-b/**、modules/**、shared/**
RISKS: 未跑 scripts/merge-ready.sh / integration-check.sh（本任务 verify_cmds 未要求；quality-gates integration=TBD）；未 push、未开 PR（需用户明确确认）；orchestrator-owned 文件中历史/模板提及 mocks 未改（contracts/_contract-template.yaml、contracts/README.md、docs/architecture/dependency-graph.md、contracts/module-b/** 历史提案、CHANGELOG 历史条目）；historical proposals 20261127-* 不改。heartbeat .agent/workers/worker-module-a.json git-ignored，未入 diff
READY_FOR_REVIEW: yes

## 下一步
1. 审阅本分支 diff → `git diff origin/main...HEAD`
2. 确认后推送开 PR → `git push -u origin feature/module-a-TASK-MODULE-A-004` + `gh pr create --fill`
3. 合并由人执行；合并前跑 `bash scripts/merge-ready.sh TASK-MODULE-A-004`
