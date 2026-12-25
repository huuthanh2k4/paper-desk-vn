from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from app.ledger import PaperLedger
from app.market import Bar


def _bar(day: int, price: float = 26_000.0) -> Bar:
    return Bar(
        date=(date(2026, 1, 1) + timedelta(days=day)).isoformat(),
        open=price,
        high=price * 1.02,
        low=price * 0.98,
        close=price,
        volume=1_000_000,
    )


def _market(prices: list[float] | None = None) -> dict[str, list[Bar]]:
    prices = prices or [26_000.0] * 12
    return {"HPG": [_bar(i, p) for i, p in enumerate(prices)]}


def test_buy_lot_fee_and_cash(tmp_path: Path):
    ledger = PaperLedger(str(tmp_path / "ledger.db"), _market(), start_index=0)
    result = ledger.queue_order("HPG", "BUY", 100, 0)
    assert result["ok"] is True
    assert ledger.account()["cash_available"] == 10_000_000

    ledger.execute_pending(1)
    account = ledger.account()
    assert account["cash_available"] < 7_400_000
    positions = ledger.positions(1)
    assert positions[0]["qty"] == 100
    assert positions[0]["available_qty"] == 0


def test_t_plus_2_blocks_early_sell(tmp_path: Path):
    ledger = PaperLedger(str(tmp_path / "ledger.db"), _market(), start_index=0)
    ledger.queue_order("HPG", "BUY", 100, 0)
    ledger.execute_pending(1)
    assert ledger.positions(1)[0]["available_qty"] == 0
    assert ledger.positions(2)[0]["available_qty"] == 0
    assert ledger.positions(3)[0]["available_qty"] == 100

    early = ledger.queue_order("HPG", "SELL", 100, 2)
    assert early["ok"] is False
    assert "T+2" in early["reason"]

    accepted = ledger.queue_order("HPG", "SELL", 100, 3)
    assert accepted["ok"] is True
    result = ledger.execute_pending(4)
    assert result[0]["status"] == "FILLED"


def test_sale_proceeds_are_pending_until_t_plus_2(tmp_path: Path):
    ledger = PaperLedger(str(tmp_path / "ledger.db"), _market(), start_index=0)
    ledger.queue_order("HPG", "BUY", 100, 0)
    ledger.execute_pending(1)
    ledger.queue_order("HPG", "SELL", 100, 3)
    ledger.execute_pending(4)

    account = ledger.account()
    assert account["cash_pending"] > 2_500_000
    assert account["cash_available"] < 7_400_000

    assert ledger.release_cash(5) == 0
    assert ledger.account()["cash_pending"] > 0
    released = ledger.release_cash(6)
    assert released > 2_500_000
    assert ledger.account()["cash_pending"] == 0
    assert ledger.account()["cash_available"] > 9_900_000


def test_sub_lot_is_rejected(tmp_path: Path):
    ledger = PaperLedger(str(tmp_path / "ledger.db"), _market(), start_index=0)
    result = ledger.queue_order("HPG", "BUY", 99, 0)
    assert result["ok"] is False
    assert "100" in result["reason"]


def test_buy_at_ceiling_is_rejected(tmp_path: Path):
    prices = [26_000.0, 27_800.0, 27_800.0, 27_800.0]
    ledger = PaperLedger(str(tmp_path / "ledger.db"), _market(prices), start_index=0)
    ledger.queue_order("HPG", "BUY", 100, 0)
    result = ledger.execute_pending(1)
    assert result[0]["status"] == "REJECTED"
    assert "trần" in result[0]["reason"]


def test_reset_restores_initial_cash_and_clears_state(tmp_path: Path):
    ledger = PaperLedger(str(tmp_path / "ledger.db"), _market(), start_index=0)
    ledger.queue_order("HPG", "BUY", 100, 0)
    ledger.execute_pending(1)
    ledger.reset()
    account = ledger.account()
    assert account["cash_available"] == 10_000_000
    assert account["cash_pending"] == 0
    assert ledger.positions() == []
    assert ledger.orders() == []


def test_journal_uses_vietnamese_number_format(tmp_path: Path):
    ledger = PaperLedger(str(tmp_path / "ledger.db"), _market(), start_index=0)
    messages = [entry["message"] for entry in ledger.journal()]
    assert any("10.000.000 ₫" in message for message in messages)

    ledger.queue_order("HPG", "BUY", 300, 0)
    ledger.execute_pending(1)
    fill = [entry["message"] for entry in ledger.journal() if entry["kind"] == "FILL"][0]
    assert "Mua 300 HPG" in fill
    assert "₫" in fill
    assert "VND" not in fill
