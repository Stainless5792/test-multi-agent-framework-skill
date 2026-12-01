# Delivery: TASK-MODULE-B-004

TASK: TASK-MODULE-B-004
BRANCH: feature/module-b-TASK-MODULE-B-004  HEAD: 8d0d379dfc236eb8bd0c6c0bd679a1c456f581b2
CHANGED:
- tests/modules/module-b/
  - test_report_service.py: remove hardcoded `LEDGER_CONTRACT = ROOT / "contracts/module-a/v1.yaml"`;
    `_load_ledger_class` now reads `CONTRACT_PATH = ROOT / "contracts/module-b/v1.yaml"` and resolves
    upstream A contract at `(ROOT / contract["implementation"]["requires"][0]["from"]).resolve()`;
    `_resolve_module` asserts `Path(module.__file__).resolve().is_relative_to((ROOT / implementation["module_path"]).resolve())`
    and `module.__file__` is not None; add regression `test_resolve_module_rejects_shadowed_bare_module_name`.
- tests/contracts/module-b/
  - test_report_contract.py: same `_resolve_module` `implementation.module_path` assertion
    (second loader left intact; merging two loaders is TASK-MODULE-B-005).
- docs/reviews/deliveries/worker-module-b/
  - TASK-MODULE-B-004-delivery.md (this report, reserved self-signed directory).
CONTRACTS: contracts/module-b/v1.yaml v1 (no change) | deltas: none
VERIFY:
  uv run pytest  exit=0  118 passed, 0 skipped
  uv run ruff check .  exit=0  All checks passed!
  uv run mypy .  exit=0  Success: no issues found in 7 source files
  uv run ruff format --check .  exit=0  7 files already formatted
  bash scripts/ownership-check.sh origin/main HEAD --owner worker-module-b  exit=0  全部 2 个文件都在所有权范围内 (delivery doc committed afterwards, reserved docs/reviews/deliveries/worker-module-b/**)
CROSS-MODULE: only contract facts from contracts/module-b/v1.yaml `implementation.requires[0].from`
  -> `contracts/module-a/v1.yaml`, and upstream `implementation.module_path` / `implementation.factory`
  (`ledger:LedgerService`) read from contracts/module-a/v1.yaml; no reading of modules/module-a/** source;
  no contract changes; upstream call still only list_entries per contract.
RISKS:
  - TASK-MODULE-B-003 (honor implementation.bootstrap) is a declared dependency but is not present in
    this branch (origin/main base e93c9b3); this task's checks pass without it, but `_resolve_module`
    here still inserts sys.path unconditionally (B-003/B-005 scope, not changed here).
  - Two `_resolve_module` copies remain (test_report_service vs test_report_contract); assertion added
    to both, loader dedup deferred to TASK-MODULE-B-005.
  - Bare-name shadowing guard relies on `module.__file__`; namespace packages without `__file__` are
    rejected by assertion. Confirmed via monkeypatched sys.modules regression test; not against a real
    second on-disk `ledger`/`report`.
  - integration / security gates are TBD/NOT_CHECKED per .agent/quality-gates.yaml; no CI on repo.
READY_FOR_REVIEW: yes
