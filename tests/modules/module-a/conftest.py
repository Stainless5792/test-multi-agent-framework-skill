"""module-a 单元测试夹具。

仓库根放入 sys.path 以导入常规包 ``modules.module_a``；不注入 ``modules/module-a``，无裸模块名。
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from modules.module_a import ledger as ledger_module  # noqa: E402


@pytest.fixture(scope="session")
def ledger() -> ModuleType:
    return ledger_module


@pytest.fixture()
def service(ledger: ModuleType):
    return ledger.LedgerService()


@pytest.fixture()
def account(service) -> dict:
    return service.create_account(name="Cash", currency="CNY")["account"]
