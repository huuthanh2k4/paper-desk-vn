from __future__ import annotations

import sqlite3
from typing import Dict, List, Optional

from app.db import connect, init_schema
from app.market import Bar, apply_slippage, price_limits

INITIAL_CASH = 10_000_000
START_INDEX = 30
BROKERAGE = 0.0015
SELL_TAX = 0.001
LOT = 100


def num(value: float | int) -> str:
    """Format a count the Vietnamese way: 1.000."""
    return f"{round(value):,}".replace(",", ".")


def vnd(value: float | int) -> str:
    """Format a VND amount the Vietnamese way: 10.000.000 ₫."""
    return f"{num(value)} ₫"


class PaperLedger:
    """SQLite-backed paper ledger for a long-only Vietnamese equity account."""

    def __init__(
        self,
        path: str,
        market: Dict[str, List[Bar]],
        initial_cash: int = INITIAL_CASH,
        start_index: int = START_INDEX,
    ) -> None:
        self.path = path
        self.market = market
        self.initial_cash = int(initial_cash)
        self.start_index = int(start_index)
        self.conn = connect(path)
        init_schema(self.conn)
        if self.conn.execute("SELECT COUNT(*) FROM account").fetchone()[0] == 0:
            self.reset()

    # ------------------------------------------------------------------
    # lifecycle
    # ------------------------------------------------------------------
    def reset(self) -> None:
        with self.conn:
            for table in ("lots", "orders", "trades", "cash_events", "equity", "journal", "account"):
                self.conn.execute(f"DELETE FROM {table}")
            self.conn.execute(
                """
                INSERT INTO account
                    (id, initial_cash, cash_available, cash_pending, current_index, bot_enabled, bot_symbol)
                VALUES (1, ?, ?, 0, ?, 0, 'HPG')
                """,
                (self.initial_cash, self.initial_cash, self.start_index),
            )
            self.conn.execute(
                "INSERT INTO equity (index_no, date, nav, cash_available, cash_pending, positions_value, drawdown) "
                "VALUES (?, ?, ?, ?, 0, 0, 0)",
                (
                    self.start_index,
                    self._bar(next(iter(self.market)), self.start_index).date,
                    self.initial_cash,
                    self.initial_cash,
                ),
            )
            self._journal(
                self.start_index,
                "RESET",
                f"Tài khoản mô phỏng được đặt lại: {vnd(self.initial_cash)}.",
            )

    def _account_row(self) -> sqlite3.Row:
        row = self.conn.execute("SELECT * FROM account WHERE id = 1").fetchone()
        if row is None:
            raise RuntimeError("paper ledger is not initialized")
        return row

    def _bar(self, symbol: str, index: int) -> Bar:
        bars = self.market.get(symbol)
        if not bars:
            raise ValueError(f"unknown symbol: {symbol}")
        if index < 0 or index >= len(bars):
            raise ValueError(f"index {index} is outside the market data")
        return bars[index]

    def _journal(self, index: int, kind: str, message: str) -> None:
        bar = self._bar(next(iter(self.market)), index)
        self.conn.execute(
            "INSERT INTO journal (index_no, date, kind, message) VALUES (?, ?, ?, ?)",
            (index, bar.date, kind, message),
        )

    # ------------------------------------------------------------------
    # read models
    # ------------------------------------------------------------------
    def account(self) -> dict:
        row = self._account_row()
        index = int(row["current_index"])
        nav, positions_value = self._nav(index)
        return {
            "initial_cash": int(row["initial_cash"]),
            "cash_available": int(row["cash_available"]),
            "cash_pending": int(row["cash_pending"]),
            "current_index": index,
            "as_of": self._bar(next(iter(self.market)), index).date,
            "bot_enabled": bool(row["bot_enabled"]),
            "bot_symbol": str(row["bot_symbol"]),
            "positions_value": positions_value,
            "nav": nav,
            "total_pnl": nav - int(row["initial_cash"]),
            "total_pnl_pct": (nav / int(row["initial_cash"]) - 1.0) * 100.0,
        }

    def positions(self, index: Optional[int] = None) -> list[dict]:
        if index is None:
            index = int(self._account_row()["current_index"])
        rows = self.conn.execute(
            "SELECT symbol, qty, price, buy_index, available_index FROM lots ORDER BY id"
        ).fetchall()
        grouped: dict[str, dict] = {}
        for row in rows:
            symbol = str(row["symbol"])
            item = grouped.setdefault(
                symbol,
                {"symbol": symbol, "qty": 0, "cost": 0.0, "available_qty": 0, "oldest_index": index},
            )
            qty = int(row["qty"])
            item["qty"] += qty
            item["cost"] += qty * float(row["price"])
            if int(row["available_index"]) <= index:
                item["available_qty"] += qty
            item["oldest_index"] = min(item["oldest_index"], int(row["buy_index"]))

        result = []
        for symbol, item in grouped.items():
            if item["qty"] <= 0:
                continue
            last = self._bar(symbol, index).close
            avg = item["cost"] / item["qty"]
            value = last * item["qty"]
            pnl = value - item["cost"]
            result.append(
                {
                    "symbol": symbol,
                    "qty": item["qty"],
                    "available_qty": item["available_qty"],
                    "avg_cost": avg,
                    "last_price": last,
                    "market_value": value,
                    "cost_basis": item["cost"],
                    "pnl": pnl,
                    "pnl_pct": (pnl / item["cost"] * 100.0) if item["cost"] else 0.0,
                    "oldest_index": item["oldest_index"],
                }
            )
        return sorted(result, key=lambda x: x["symbol"])

    def _nav(self, index: int) -> tuple[int, int]:
        row = self._account_row()
        positions_value = int(round(sum(p["market_value"] for p in self.positions(index))))
        nav = int(row["cash_available"]) + int(row["cash_pending"]) + positions_value
        return nav, positions_value

    def orders(self, limit: int = 30) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [
            {
                "id": int(r["id"]),
                "symbol": r["symbol"],
                "side": r["side"],
                "qty": int(r["qty"]),
                "status": r["status"],
                "created_index": int(r["created_index"]),
                "fill_index": r["fill_index"],
                "fill_price": r["fill_price"],
                "fee": int(r["fee"] or 0),
                "tax": int(r["tax"] or 0),
                "reason": r["reason"],
            }
            for r in rows
        ]

    def trades(self, limit: int = 40) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM trades ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [
            {
                "id": int(r["id"]),
                "symbol": r["symbol"],
                "side": r["side"],
                "qty": int(r["qty"]),
                "price": float(r["price"]),
                "fee": int(r["fee"]),
                "tax": int(r["tax"]),
                "index": int(r["index_no"]),
                "realized_pnl": int(r["realized_pnl"]),
                "note": r["note"],
            }
            for r in rows
        ]

    def journal(self, limit: int = 30) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM journal ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [
            {
                "index": int(r["index_no"]),
                "date": r["date"],
                "kind": r["kind"],
                "message": r["message"],
            }
            for r in rows
        ]

    # ------------------------------------------------------------------
    # writes
    # ------------------------------------------------------------------
    def queue_order(self, symbol: str, side: str, qty: int, index: int) -> dict:
        side = side.upper().strip()
        symbol = symbol.upper().strip()
        qty = int(qty)
        if symbol not in self.market:
            return self._reject(symbol, side, qty, index, "Mã không có trong dữ liệu mô phỏng.")
        if side not in {"BUY", "SELL"}:
            return self._reject(symbol, side, qty, index, "Chiều lệnh không hợp lệ.")
        if qty <= 0 or qty % LOT != 0:
            return self._reject(symbol, side, qty, index, "Khối lượng phải là bội số 100 cp.")

        row = self._account_row()
        if side == "SELL":
            available = sum(
                p["available_qty"] for p in self.positions(index) if p["symbol"] == symbol
            )
            if available < qty:
                return self._reject(
                    symbol,
                    side,
                    qty,
                    index,
                    f"T+2: chỉ có {available:,} cp khả dụng để bán.",
                )
        else:
            last = self._bar(symbol, index).close
            estimate = int(round(last * qty * (1.0 + BROKERAGE)))
            if estimate > int(row["cash_available"]):
                return self._reject(
                    symbol,
                    side,
                    qty,
                    index,
                    "Không đủ tiền mặt khả dụng cho lệnh mua.",
                )

        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO orders (symbol, side, qty, status, created_index) "
                "VALUES (?, ?, ?, 'PENDING', ?)",
                (symbol, side, qty, index),
            )
            order_id = int(cur.lastrowid)
            self._journal(
                index,
                "ORDER",
                f"Đã đặt {'mua' if side == 'BUY' else 'bán'} {num(qty)} {symbol} cho phiên kế tiếp.",
            )
        return {"ok": True, "order_id": order_id, "status": "PENDING"}

    def _reject(self, symbol: str, side: str, qty: int, index: int, reason: str) -> dict:
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO orders (symbol, side, qty, status, created_index, reason) "
                "VALUES (?, ?, ?, 'REJECTED', ?, ?)",
                (symbol, side, qty, index, reason),
            )
            self._journal(index, "REJECT", f"Từ chối {side} {qty:,} {symbol}: {reason}")
        return {"ok": False, "order_id": int(cur.lastrowid), "status": "REJECTED", "reason": reason}

    def execute_pending(self, index: int) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM orders WHERE status = 'PENDING' ORDER BY id"
        ).fetchall()
        results = []
        for row in rows:
            result = self._execute_one(row, index)
            results.append(result)
        return results

    def _execute_one(self, row: sqlite3.Row, index: int) -> dict:
        order_id = int(row["id"])
        symbol = str(row["symbol"])
        side = str(row["side"])
        qty = int(row["qty"])
        bar = self._bar(symbol, index)
        reference = self._bar(symbol, index - 1).close
        ceiling, floor = price_limits(reference, 0.07)

        if side == "BUY":
            price = apply_slippage(bar.open, "BUY")
            if price >= ceiling:
                return self._reject_existing(order_id, index, "Giá trần: không có bên bán.")
            notional = int(round(price * qty))
            fee = int(round(notional * BROKERAGE))
            total = notional + fee
            account = self._account_row()
            if total > int(account["cash_available"]):
                return self._reject_existing(order_id, index, "Không đủ tiền mặt khả dụng.")
            with self.conn:
                self.conn.execute(
                    "UPDATE account SET cash_available = cash_available - ? WHERE id = 1",
                    (total,),
                )
                self.conn.execute(
                    "INSERT INTO lots (symbol, qty, price, buy_index, available_index) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (symbol, qty, price, index, index + 2),
                )
                self.conn.execute(
                    "UPDATE orders SET status='FILLED', fill_index=?, fill_price=?, fee=?, tax=0 "
                    "WHERE id=?",
                    (index, price, fee, order_id),
                )
                self.conn.execute(
                    "INSERT INTO trades (symbol, side, qty, price, fee, tax, index_no, realized_pnl, note) "
                    "VALUES (?, 'BUY', ?, ?, ?, 0, ?, 0, 'Khớp mua')",
                    (symbol, qty, price, fee, index),
                )
                self._journal(
                    index,
                    "FILL",
                    f"Mua {num(qty)} {symbol} @ {vnd(price)} · phí {vnd(fee)}.",
                )
            return {"ok": True, "order_id": order_id, "status": "FILLED", "side": "BUY", "price": price}

        price = apply_slippage(bar.open, "SELL")
        if price <= floor:
            return self._reject_existing(order_id, index, "Giá sàn: không có bên mua.")
        lots = self.conn.execute(
            "SELECT * FROM lots WHERE symbol=? AND available_index<=? ORDER BY id",
            (symbol, index),
        ).fetchall()
        available = sum(int(lot["qty"]) for lot in lots)
        if available < qty:
            return self._reject_existing(
                order_id, index, f"T+2: chỉ có {available:,} cp khả dụng để bán."
            )

        remaining = qty
        cost_basis = 0.0
        with self.conn:
            for lot in lots:
                if remaining <= 0:
                    break
                take = min(remaining, int(lot["qty"]))
                cost_basis += take * float(lot["price"])
                left = int(lot["qty"]) - take
                if left == 0:
                    self.conn.execute("DELETE FROM lots WHERE id=?", (int(lot["id"]),))
                else:
                    self.conn.execute("UPDATE lots SET qty=? WHERE id=?", (left, int(lot["id"])))
                remaining -= take

            notional = int(round(price * qty))
            fee = int(round(notional * BROKERAGE))
            tax = int(round(notional * SELL_TAX))
            proceeds = notional - fee - tax
            realized = int(round(notional - cost_basis - fee - tax))
            self.conn.execute(
                "UPDATE account SET cash_pending = cash_pending + ? WHERE id = 1",
                (proceeds,),
            )
            self.conn.execute(
                "INSERT INTO cash_events (amount, available_index, released) VALUES (?, ?, 0)",
                (proceeds, index + 2),
            )
            self.conn.execute(
                "UPDATE orders SET status='FILLED', fill_index=?, fill_price=?, fee=?, tax=? "
                "WHERE id=?",
                (index, price, fee, tax, order_id),
            )
            self.conn.execute(
                "INSERT INTO trades (symbol, side, qty, price, fee, tax, index_no, realized_pnl, note) "
                "VALUES (?, 'SELL', ?, ?, ?, ?, ?, ?, 'Khớp bán')",
                (symbol, qty, price, fee, tax, index, realized),
            )
            self._journal(
                index,
                "FILL",
                f"Bán {num(qty)} {symbol} @ {vnd(price)} · phí {vnd(fee)} · thuế {vnd(tax)}.",
            )
        return {
            "ok": True,
            "order_id": order_id,
            "status": "FILLED",
            "side": "SELL",
            "price": price,
            "realized_pnl": realized,
        }

    def _reject_existing(self, order_id: int, index: int, reason: str) -> dict:
        with self.conn:
            self.conn.execute(
                "UPDATE orders SET status='REJECTED', fill_index=?, reason=? WHERE id=?",
                (index, reason, order_id),
            )
            self._journal(index, "REJECT", f"Lệnh #{order_id} bị từ chối: {reason}")
        return {"ok": False, "order_id": order_id, "status": "REJECTED", "reason": reason}

    def release_cash(self, index: int) -> int:
        rows = self.conn.execute(
            "SELECT id, amount FROM cash_events WHERE released=0 AND available_index<=?",
            (index,),
        ).fetchall()
        total = sum(int(row["amount"]) for row in rows)
        if total:
            with self.conn:
                self.conn.execute(
                    "UPDATE account SET cash_pending = cash_pending - ?, "
                    "cash_available = cash_available + ? WHERE id = 1",
                    (total, total),
                )
                self.conn.execute(
                    "UPDATE cash_events SET released=1 WHERE released=0 AND available_index<=?",
                    (index,),
                )
                self._journal(index, "CASH", f"Tiền bán T+2 về tài khoản: {vnd(total)}.")
        return total

    def mark(self, index: int) -> dict:
        nav, positions_value = self._nav(index)
        account = self._account_row()
        peak = self.conn.execute("SELECT MAX(nav) FROM equity").fetchone()[0] or nav
        peak = max(int(peak), nav)
        drawdown = (nav / peak - 1.0) * 100.0 if peak else 0.0
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO equity "
                "(index_no, date, nav, cash_available, cash_pending, positions_value, drawdown) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    index,
                    self._bar(next(iter(self.market)), index).date,
                    nav,
                    int(account["cash_available"]),
                    int(account["cash_pending"]),
                    positions_value,
                    drawdown,
                ),
            )
        return {"nav": nav, "positions_value": positions_value, "drawdown": drawdown}

    def set_bot(self, enabled: bool, symbol: str = "HPG") -> dict:
        symbol = symbol.upper().strip()
        if symbol not in self.market:
            raise ValueError(f"unknown symbol: {symbol}")
        with self.conn:
            self.conn.execute(
                "UPDATE account SET bot_enabled=?, bot_symbol=? WHERE id=1",
                (1 if enabled else 0, symbol),
            )
        return {"enabled": bool(enabled), "symbol": symbol}

    def metrics(self) -> dict:
        rows = self.conn.execute("SELECT * FROM equity ORDER BY index_no").fetchall()
        trades = self.conn.execute("SELECT * FROM trades").fetchall()
        first_nav = int(rows[0]["nav"]) if rows else self.initial_cash
        last_nav = int(rows[-1]["nav"]) if rows else self.initial_cash
        max_dd = min((float(r["drawdown"]) for r in rows), default=0.0)
        wins = [int(r["realized_pnl"]) for r in trades if r["side"] == "SELL" and int(r["realized_pnl"]) > 0]
        losses = [int(r["realized_pnl"]) for r in trades if r["side"] == "SELL" and int(r["realized_pnl"]) < 0]
        fees = sum(int(r["fee"]) for r in trades)
        tax = sum(int(r["tax"]) for r in trades)
        turnover = sum(float(r["price"]) * int(r["qty"]) for r in trades)
        avg_nav = sum(int(r["nav"]) for r in rows) / len(rows) if rows else self.initial_cash
        return_pct = (last_nav / first_nav - 1.0) * 100.0 if first_nav else 0.0
        win_rate = (len(wins) / (len(wins) + len(losses)) * 100.0) if (wins or losses) else 0.0
        gross_loss = abs(sum(losses))
        profit_factor = (sum(wins) / gross_loss) if gross_loss else None
        fee_ratio = ((fees + tax) / self.initial_cash) * 100.0
        raw_score = 50.0 + return_pct * 2.0 - abs(max_dd) * 1.5 - fee_ratio * 2.0
        score = max(0, min(100, round(raw_score, 1)))
        grade = "A" if score >= 80 else "B" if score >= 65 else "C" if score >= 50 else "D"
        return {
            "nav": last_nav,
            "return_pct": return_pct,
            "max_drawdown_pct": max_dd,
            "win_rate": win_rate,
            "profit_factor": profit_factor,
            "fees_paid": fees,
            "tax_paid": tax,
            "turnover": int(round(turnover)),
            "turnover_pct": (turnover / avg_nav * 100.0) if avg_nav else 0.0,
            "trades_count": len(trades),
            "sell_count": len(wins) + len(losses),
            "score": score,
            "grade": grade,
        }

    def state(self, index: Optional[int] = None) -> dict:
        account = self.account()
        if index is None:
            index = int(account["current_index"])
        return {
            "account": account,
            "positions": self.positions(index),
            "orders": self.orders(),
            "trades": self.trades(),
            "equity": [
                {
                    "index": int(r["index_no"]),
                    "date": r["date"],
                    "nav": int(r["nav"]),
                    "drawdown": float(r["drawdown"]),
                }
                for r in self.conn.execute("SELECT * FROM equity ORDER BY index_no").fetchall()
            ],
            "metrics": self.metrics(),
            "journal": self.journal(),
        }
