"""Account totals supplied by the bureau (never recomputed here)."""

from ..utils.formatting import date_text, money, text
from ..utils.validation import mapping


def summary_block(bureau, key) -> dict:
    return mapping(mapping(mapping(bureau, "response"), "consumerSummaryresp"), key)


def build(bureau) -> list:
    s = summary_block(bureau, "accountSummary")
    if not s:
        return []
    return [
        [
            ("Total Accounts", text(s.get("totalAccounts"))),
            ("Zero Balance Accounts", text(s.get("zeroBalanceAccounts"))),
            ("Overdue Accounts", text(s.get("overdueAccounts"))),
            ("Overdue Balance", money(s.get("overdueBalance"))),
        ],
        [
            ("High Credit Amount", money(s.get("highCreditAmount"))),
            ("Current Balance", money(s.get("currentBalance"))),
            ("Recent Date Opened", date_text(s.get("recentDateOpened"))),
            ("Oldest Date Opened", date_text(s.get("oldestDateOpened"))),
        ],
    ]
