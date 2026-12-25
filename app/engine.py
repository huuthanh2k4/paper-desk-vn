from __future__ import annotations

from typing import Dict, List, Optional

from app.ledger import INITIAL_CASH, LOT, PaperLedger
from app.market import SYMBOLS, Bar, SyntheticMarket

BOT_FAST = 5
BOT_SLOW = 20
BOT_ALLOCATION = 0.30

ASSUMPTIONS = {
    "initial_cash": INITIAL_CASH,
    "lot": LOT,
    "brokerage_pct": 0.15,
    "sell_tax_pct": 0.10,
    "band_pct": 7.0,
    "settlement": "T+2 cho chứng khoán và tiền bán",
    "slippage_pct": 0.10,
    "data": "Dữ liệu tổng hợp, không phải giá thị trường thật",
}


class Simulation:
    def __init__(
        self,
        db_path: str,
        seed: int = 42,
        market: Optional[Dict[str, List[Bar]]] = None,
    ) -> None:
        self.market = market or SyntheticMarket(seed=seed).bars()
        self.ledger = PaperLedger(db_path, self.market)
        self.seed = seed

    def reset(self) -> dict:
        self.ledger.reset()
        return self.state()

    def state(self, symbol: str = "HPG") -> dict:
        symbol = symbol.upper().strip()
        if symbol not in self.market:
            symbol = next(iter(self.market))
        index = self.ledger.account()["current_index"]
        base = self.ledger.state(index)
        base["watchlist"] = self._watchlist(index)
        base["series"] = {
            code: [bar.as_dict() for bar in bars[max(0, index - 179) : index + 1]]
            for code, bars in self.market.items()
        }
        base["selected"] = symbol
        base["selected_meta"] = SYMBOLS.get(symbol, {"name": symbol, "sector": ""})
        base["selected_position"] = next(
            (p for p in base["positions"] if p["symbol"] == symbol), None
        )
        base["bot"] = {
            "enabled": base["account"]["bot_enabled"],
            "symbol": base["account"]["bot_symbol"],
            "fast": BOT_FAST,
            "slow": BOT_SLOW,
            "allocation_pct": BOT_ALLOCATION * 100,
        }
        base["assumptions"] = ASSUMPTIONS
        base["progress"] = {
            "current": index + 1,
            "total": len(next(iter(self.market.values()))),
            "next_date": self._next_date(index),
        }
        base["tokens"] = self._tokens(base["metrics"])
        base["lessons"] = self._lessons(base)
        return base

    def _watchlist(self, index: int) -> list[dict]:
        rows = []
        for code, bars in self.market.items():
            last = bars[index]
            previous = bars[index - 1] if index > 0 else last
            change = last.close - previous.close
            rows.append(
                {
                    "symbol": code,
                    "name": SYMBOLS.get(code, {}).get("name", code),
                    "sector": SYMBOLS.get(code, {}).get("sector", ""),
                    "last": last.close,
                    "change": change,
                    "change_pct": (change / previous.close * 100.0) if previous.close else 0.0,
                    "spark": [bar.close for bar in bars[max(0, index - 29) : index + 1]],
                }
            )
        return rows

    def _next_date(self, index: int) -> Optional[str]:
        bars = next(iter(self.market.values()))
        return bars[index + 1].date if index + 1 < len(bars) else None

    def order(self, symbol: str, side: str, qty: int) -> dict:
        if self._tokens(self.ledger.metrics())["status"] == "dead":
            return {
                "ok": False,
                "reason": "Tài khoản đã chết token. Đặt lại ván mới để tiếp tục.",
            }
        index = self.ledger.account()["current_index"]
        return self.ledger.queue_order(symbol, side, qty, index)

    def set_bot(self, enabled: bool, symbol: str = "HPG") -> dict:
        result = self.ledger.set_bot(enabled, symbol)
        return {**result, "state": self.state(symbol)}

    def advance(self) -> dict:
        account = self.ledger.account()
        index = int(account["current_index"])
        bars = next(iter(self.market.values()))
        if index + 1 >= len(bars):
            return {"ok": False, "reason": "Đã hết dữ liệu mô phỏng.", "state": self.state()}

        next_index = index + 1
        with self.ledger.conn:
            self.ledger.conn.execute(
                "UPDATE account SET current_index=? WHERE id=1", (next_index,)
            )
        self.ledger.release_cash(next_index)
        fills = self.ledger.execute_pending(next_index)
        self.ledger.mark(next_index)
        bot_orders = self._run_bot(next_index)
        return {
            "ok": True,
            "fills": fills,
            "bot_orders": bot_orders,
            "state": self.state(),
        }

    def _run_bot(self, index: int) -> list[dict]:
        account = self.ledger.account()
        if not account["bot_enabled"]:
            return []
        if self._tokens(self.ledger.metrics())["status"] == "dead":
            return []
        symbol = account["bot_symbol"]
        if symbol not in self.market:
            return []
        if index + 1 >= len(next(iter(self.market.values()))):
            return []

        pending = self.ledger.conn.execute(
            "SELECT COUNT(*) FROM orders WHERE status='PENDING' AND symbol=?", (symbol,)
        ).fetchone()[0]
        if pending:
            return []

        closes = [bar.close for bar in self.market[symbol][: index + 1]]
        signal = self._sma_signal(closes)
        if signal == 0:
            return []

        positions = {p["symbol"]: p for p in self.ledger.positions(index)}
        position = positions.get(symbol)
        if signal > 0 and position is None:
            price = closes[-1]
            qty = int((account["cash_available"] * BOT_ALLOCATION) // (price * LOT)) * LOT
            if qty < LOT:
                return []
            result = self.ledger.queue_order(symbol, "BUY", qty, index)
            if result.get("ok"):
                self.ledger._journal(index, "BOT", f"SMA cắt lên: đặt mua {qty:,} {symbol}.")
            return [result]
        if signal < 0 and position is not None and position["available_qty"] >= LOT:
            qty = int(position["available_qty"] // LOT) * LOT
            result = self.ledger.queue_order(symbol, "SELL", qty, index)
            if result.get("ok"):
                self.ledger._journal(index, "BOT", f"SMA cắt xuống: đặt bán {qty:,} {symbol}.")
            return [result]
        return []

    @staticmethod
    def _sma_signal(closes: list[float]) -> int:
        if len(closes) < BOT_SLOW + 1:
            return 0
        fast = sum(closes[-BOT_FAST:]) / BOT_FAST
        slow = sum(closes[-BOT_SLOW:]) / BOT_SLOW
        previous_fast = sum(closes[-BOT_FAST - 1 : -1]) / BOT_FAST
        previous_slow = sum(closes[-BOT_SLOW - 1 : -1]) / BOT_SLOW
        if previous_fast <= previous_slow and fast > slow:
            return 1
        if previous_fast >= previous_slow and fast < slow:
            return -1
        return 0

    def _tokens(self, metrics: dict) -> dict:
        """Reward profitable, disciplined simulation; punish drawdown and churn."""
        fees_and_tax = int(metrics.get("fees_paid", 0)) + int(metrics.get("tax_paid", 0))
        earned = round(float(metrics.get("return_pct", 0.0)) * 10)
        drawdown_penalty = round(abs(float(metrics.get("max_drawdown_pct", 0.0))) * 5)
        cost_penalty = round(fees_and_tax / 50_000)
        balance = max(0, min(1_000, 100 + earned - drawdown_penalty - cost_penalty))
        if balance <= 0:
            status, label = "dead", "Chết token"
        elif metrics.get("return_pct", 0.0) < 0 or metrics.get("max_drawdown_pct", 0.0) < -5:
            status, label = "wounded", "Bị thương"
        else:
            status, label = "alive", "Sống"
        return {
            "balance": balance,
            "status": status,
            "label": label,
            "earned": earned,
            "drawdown_penalty": drawdown_penalty,
            "cost_penalty": cost_penalty,
            "rule": "+10 token mỗi 1% lợi nhuận; −5 token mỗi 1% drawdown; −1 token mỗi 50.000 ₫ phí/thuế.",
        }

    def _lessons(self, base: dict) -> list[str]:
        metrics = base["metrics"]
        lessons = []
        if metrics["return_pct"] >= 0:
            lessons.append("Đang có lãi ròng; kiểm tra xem lãi đến từ chọn mã hay từ may mắn thị trường.")
        else:
            lessons.append("Đang lỗ ròng; ưu tiên giảm drawdown trước khi tăng độ lớn vị thế.")
        if abs(metrics["max_drawdown_pct"]) > 8:
            lessons.append("Drawdown trên 8%: giảm kích thước vị thế hoặc siết điều kiện vào lệnh.")
        if metrics["fees_paid"] + metrics["tax_paid"] > 100_000:
            lessons.append("Phí/thuế đã vượt 100.000 ₫: kiểm tra turnover có đang quá cao.")
        if metrics["trades_count"] == 0:
            lessons.append("Chưa có giao dịch: chạy vài phiên hoặc bật bot để tạo dữ liệu học.")
        if base["account"]["cash_pending"] > 0:
            lessons.append("Có tiền bán đang chờ T+2; không dùng số này để tính sức mua.")
        if not lessons:
            lessons.append("Chưa đủ dữ liệu để rút ra bài học có ý nghĩa.")
        return lessons
