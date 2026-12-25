from __future__ import annotations

import math
import random
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Dict, List

# HOSE-like quotation ticks. The exact legal table is still pending in the
# project's market-rule research; this app labels the assumption in the UI.
TICK_TABLE = ((0.0, 10.0), (10_000.0, 50.0), (50_000.0, 100.0))

SYMBOLS: Dict[str, dict] = {
    "HPG": {"name": "Hòa Phát", "sector": "Thép", "base_price": 26_000.0},
    "SSI": {"name": "SSI", "sector": "Chứng khoán", "base_price": 35_000.0},
    "VND": {"name": "VNDirect", "sector": "Chứng khoán", "base_price": 20_000.0},
    "MWG": {"name": "Thế Giới Di Động", "sector": "Bán lẻ", "base_price": 55_000.0},
    "FPT": {"name": "FPT", "sector": "Công nghệ", "base_price": 120_000.0},
    "VNM": {"name": "Vinamilk", "sector": "Tiêu dùng", "base_price": 65_000.0},
    "VCB": {"name": "Vietcombank", "sector": "Ngân hàng", "base_price": 90_000.0},
    "VIC": {"name": "Vingroup", "sector": "Bất động sản", "base_price": 45_000.0},
}


@dataclass(frozen=True)
class Bar:
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int

    def as_dict(self) -> dict:
        return {
            "date": self.date,
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "close": self.close,
            "volume": self.volume,
        }


def tick_size(price: float) -> float:
    if price < 0:
        return TICK_TABLE[0][1]
    tick = TICK_TABLE[0][1]
    for floor, size in TICK_TABLE:
        if price >= floor:
            tick = size
    return tick


def round_down(price: float) -> float:
    tick = tick_size(price)
    return float(math.floor((price + 1e-9) / tick) * tick)


def round_up(price: float) -> float:
    tick = tick_size(price)
    value = round_down(price)
    if abs(value - price) < 1e-9:
        return value
    return float(value + tick)


def price_limits(reference: float, band: float = 0.07) -> tuple[float, float]:
    """Return (ceiling, floor) rounded onto the tick grid."""
    return round_down(reference * (1.0 + band)), round_up(reference * (1.0 - band))


def apply_slippage(price: float, side: str) -> float:
    if side == "BUY":
        return round_up(price * 1.001)
    return round_down(price * 0.999)


def _business_days(start: date, count: int) -> list[date]:
    days: list[date] = []
    cursor = start
    while len(days) < count:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor += timedelta(days=1)
    return days


class SyntheticMarket:
    """Deterministic HOSE-like daily bars for a paper-trading demo.

    The series is *not* market data. It exists so the accounting, settlement and
    UI can be exercised without a licensed feed.
    """

    def __init__(self, seed: int = 42, sessions: int = 300) -> None:
        self.seed = seed
        self.sessions = sessions

    def bars(self) -> dict[str, list[Bar]]:
        rng = random.Random(self.seed)
        days = _business_days(date(2025, 1, 2), self.sessions)
        result: dict[str, list[Bar]] = {}

        for order, (symbol, meta) in enumerate(SYMBOLS.items()):
            price = float(meta["base_price"])
            phase = order * 0.7
            symbol_bars: list[Bar] = []
            for i, day in enumerate(days):
                previous = price
                ceiling, floor = price_limits(previous, 0.07)
                cycle = math.sin((i / 21.0) + phase) * 0.0012
                gap = max(-0.02, min(0.02, rng.gauss(0.0, 0.0035)))
                open_price = previous * (1.0 + gap)
                daily = max(-0.06, min(0.06, rng.gauss(0.0002 + cycle, 0.009)))
                close_price = open_price * (1.0 + daily)

                open_price = max(floor, min(ceiling, open_price))
                close_price = max(floor, min(ceiling, close_price))
                open_price = _nearest_tick(open_price)
                close_price = _nearest_tick(close_price)

                high = max(open_price, close_price) * (1.0 + abs(rng.gauss(0.0, 0.004)))
                low = min(open_price, close_price) * (1.0 - abs(rng.gauss(0.0, 0.004)))
                high = min(ceiling, max(high, max(open_price, close_price)))
                low = max(floor, min(low, min(open_price, close_price)))
                high = max(round_up(high), max(open_price, close_price))
                low = min(round_down(low), min(open_price, close_price))
                if high > ceiling:
                    high = ceiling
                if low < floor:
                    low = floor
                if high < max(open_price, close_price):
                    high = max(open_price, close_price)
                if low > min(open_price, close_price):
                    low = min(open_price, close_price)

                volume = int(rng.uniform(350_000, 2_800_000))
                symbol_bars.append(
                    Bar(
                        date=day.isoformat(),
                        open=open_price,
                        high=high,
                        low=low,
                        close=close_price,
                        volume=volume,
                    )
                )
                price = close_price
            result[symbol] = symbol_bars
        return result


def _nearest_tick(price: float) -> float:
    tick = tick_size(price)
    return float(round(price / tick) * tick)
