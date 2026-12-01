"""module-a 账目域可导入包。

实现 `contracts/module-a/v1.yaml`（`LedgerService` v1）。入口由契约
`implementation` 唯一决定：`module_path: modules`，`factory: module_a:LedgerService`。
契约是唯一事实源，本包不重复声明方法、字段、错误码与语义。
"""

from modules.module_a.ledger import (
    Account,
    Balance,
    Entry,
    Kind,
    LedgerError,
    LedgerService,
)

__all__ = [
    "Account",
    "Balance",
    "Entry",
    "Kind",
    "LedgerError",
    "LedgerService",
]
