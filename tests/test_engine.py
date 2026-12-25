from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from app.engine import Simulation
from app.market import Bar, SyntheticMarket


def _bar(day: int, price: float = 26_000.0) -> Bar:
    return Bar(
        date=(date(2026, 1, 1) + timedelta(days=day)).isoformat(),
        open=price,
        high=price * 1.01,
        low=price * 0.99,
        close=price,
        volume=500_000,
    )


def _flat_market(sessions: int = 60, price: float = 26_000.0) -> dict[str, list[Bar]]:
    return {"HPG": [_bar(i, price) for i in range(sessions)]}


def test_initial_state_is_a_ten_million_vnd_simulated_account(tmp_path: Path):
    sim = Simulation(str(tmp_path / "paper.db"))
    state = sim.state()

    assert state["account"]["nav"] == 10_000_000
    assert state["account"]["cash_available"] == 10_000_000
    assert state["positions"] == []
    assert state["watchlist"]
    assert len(state["series"]["HPG"]) == 31
    assert state["progress"]["current"] == 31
    assert state["progress"]["total"] == 300
    assert state["assumptions"]["data"].startswith("Dữ liệu tổng hợp")
    assert state["bot"]["enabled"] is False


def test_queued_buy_fills_at_next_open_with_fee_and_t_plus_2(tmp_path: Path):
    sim = Simulation(str(tmp_path / "paper.db"), market=_flat_market())
    result = sim.order("HPG", "BUY", 100)
    assert result["ok"] is True

    advanced = sim.advance()
    assert advanced["ok"] is True
    assert advanced["fills"][0]["status"] == "FILLED"
    state = advanced["state"]
    assert state["positions"][0]["qty"] == 100
    assert state["positions"][0]["available_qty"] == 0
    assert state["account"]["cash_available"] < 10_000_000
    assert state["metrics"]["fees_paid"] > 0


def test_sell_before_t_plus_2_is_rejected_end_to_end(tmp_path: Path):
    sim = Simulation(str(tmp_path / "paper.db"), market=_flat_market())
    sim.order("HPG", "BUY", 100)
    sim.advance()
    early = sim.order("HPG", "SELL", 100)
    assert early["ok"] is False
    assert "T+2" in early["reason"]


def test_advance_stops_at_the_end_of_simulated_data(tmp_path: Path):
    sim = Simulation(str(tmp_path / "paper.db"), market=_flat_market(sessions=32))
    assert sim.advance()["ok"] is True
    exhausted = sim.advance()
    assert exhausted["ok"] is False
    assert "hết dữ liệu" in exhausted["reason"]


def test_reset_restores_cash_and_clears_positions_and_orders(tmp_path: Path):
    sim = Simulation(str(tmp_path / "paper.db"), market=_flat_market())
    sim.order("HPG", "BUY", 100)
    sim.advance()
    reset = sim.reset()
    assert reset["account"]["nav"] == 10_000_000
    assert reset["account"]["cash_available"] == 10_000_000
    assert reset["positions"] == []
    assert reset["orders"] == []
    assert reset["progress"]["current"] == 31


def test_bot_toggle_is_reflected_in_state(tmp_path: Path):
    sim = Simulation(str(tmp_path / "paper.db"), market=_flat_market())
    result = sim.set_bot(True, "HPG")
    assert result["enabled"] is True
    assert result["state"]["bot"]["enabled"] is True
    assert result["state"]["bot"]["symbol"] == "HPG"


def test_sma_signal_detects_crosses():
    jump_up = [100.0] * 20 + [200.0]
    assert Simulation._sma_signal(jump_up) == 1

    drop_down = [100.0] * 20 + [0.0]
    assert Simulation._sma_signal(drop_down) == -1
    assert Simulation._sma_signal([100.0] * 10) == 0


def test_bot_places_a_buy_when_fast_sma_crosses_up(tmp_path: Path):
    closes = [100.0] * 31 + [110.0, 115.0, 120.0, 125.0, 130.0] + [130.0] * 24
    bars = []
    for i, price in enumerate(closes):
        bars.append(
            Bar(
                date=(date(2026, 1, 1) + timedelta(days=i)).isoformat(),
                open=price,
                high=price,
                low=price,
                close=price,
                volume=500_000,
            )
        )
    market = {"HPG": bars}
    sim = Simulation(str(tmp_path / "paper.db"), market=market)
    sim.set_bot(True, "HPG")
    advanced = sim.advance()
    queued = advanced["bot_orders"]
    assert queued and queued[0]["ok"] is True
    assert queued[0]["status"] == "PENDING"


def _crash_market(sessions: int = 60) -> dict[str, list[Bar]]:
    bars = []
    for i in range(sessions):
        if i <= 30:
            price = 26_000.0
        elif i == 31:
            price = 24_200.0
        elif i == 32:
            price = 22_500.0
        else:
            price = 20_900.0
        bars.append(
            Bar(
                date=(date(2026, 1, 1) + timedelta(days=i)).isoformat(),
                open=price,
                high=price * 1.005,
                low=price * 0.995,
                close=price,
                volume=500_000,
            )
        )
    return {"HPG": bars}


def test_token_formula_rewards_profit_and_punishes_drawdown_and_costs(tmp_path: Path):
    sim = Simulation(str(tmp_path / "paper.db"), market=_flat_market())
    tokens = sim._tokens(
        {
            "return_pct": 5.5,
            "max_drawdown_pct": -2.0,
            "fees_paid": 100_000,
            "tax_paid": 50_000,
        }
    )
    assert tokens["earned"] == 55
    assert tokens["drawdown_penalty"] == 10
    assert tokens["cost_penalty"] == 3
    assert tokens["balance"] == 142
    assert tokens["status"] == "alive"

    wounded = sim._tokens(
        {"return_pct": -1.0, "max_drawdown_pct": -2.0, "fees_paid": 0, "tax_paid": 0}
    )
    assert wounded["status"] == "wounded"

    dead = sim._tokens(
        {"return_pct": -10.0, "max_drawdown_pct": -12.0, "fees_paid": 0, "tax_paid": 0}
    )
    assert dead["balance"] == 0
    assert dead["status"] == "dead"


def test_dead_token_blocks_new_orders(tmp_path: Path):
    sim = Simulation(str(tmp_path / "paper.db"), market=_crash_market())
    assert sim.order("HPG", "BUY", 300)["ok"] is True
    sim.advance()
    sim.advance()
    sim.advance()

    state = sim.state()
    assert state["tokens"]["status"] == "dead"
    assert state["tokens"]["balance"] == 0
    assert state["account"]["total_pnl"] < 0

    blocked = sim.order("HPG", "BUY", 100)
    assert blocked["ok"] is False
    assert "chết token" in blocked["reason"]
