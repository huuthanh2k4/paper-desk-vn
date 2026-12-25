#!/usr/bin/env python3
"""Mô phỏng nhiều kịch bản synthetic để trả lời: bot SMA 5/20 lãi hay lỗ trong 1 tuần?

- Mỗi seed = 1 thị trường tổng hợp 300 phiên (bắt đầu giao dịch từ index 30 -> 269 phiên).
- Bot SMA 5/20 trên HPG, vốn 10.000.000 ₫, phí/thuế/T+2/biên ±7% như app.
- "1 tuần" = 5 phiên giao dịch; thống kê mọi cửa sổ 5 phiên trượt.
- So sánh với mua-nắm-giữ HPG (benchmark).
- Không ghi file DB (dùng SQLite :memory:), không gọi mạng.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.engine import Simulation  # noqa: E402
from app.ledger import LOT  # noqa: E402
from app.market import SyntheticMarket  # noqa: E402

START_INDEX = 30
SESSIONS = 300


def _fast_advance(sim: Simulation) -> bool:
    """Giống engine.advance nhưng bỏ bước build state() nặng cho UI."""
    ledger = sim.ledger
    index = int(ledger.account()["current_index"])
    total = len(next(iter(sim.market.values())))
    if index + 1 >= total:
        return False
    ni = index + 1
    with ledger.conn:
        ledger.conn.execute("UPDATE account SET current_index=? WHERE id=1", (ni,))
    ledger.release_cash(ni)
    ledger.execute_pending(ni)
    ledger.mark(ni)
    sim._run_bot(ni)
    return True


def _pct(values: list[float], q: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * q
    lo = math.floor(k)
    hi = math.ceil(k)
    if lo == hi:
        return s[lo]
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def _stats(values: list[float]) -> dict:
    if not values:
        return {}
    return {
        "n": len(values),
        "mean": round(statistics.fmean(values), 3),
        "median": round(statistics.median(values), 3),
        "min": round(min(values), 3),
        "max": round(max(values), 3),
        "p05": round(_pct(values, 0.05), 3),
        "p95": round(_pct(values, 0.95), 3),
        "pct_negative": round(100.0 * sum(1 for v in values if v < 0) / len(values), 2),
        "pct_positive": round(100.0 * sum(1 for v in values if v > 0) / len(values), 2),
    }


def _weekly(values: list[float], step: int = 5) -> list[float]:
    out = []
    for i in range(0, len(values) - step):
        base = values[i]
        if base:
            out.append((values[i + step] / base - 1.0) * 100.0)
    return out


def run_seed(seed: int, symbol: str = "HPG") -> dict:
    market = SyntheticMarket(seed=seed).bars()
    sim = Simulation(":memory:", seed=seed, market=market)
    sim.set_bot(True, symbol)
    steps = 0
    while _fast_advance(sim):
        steps += 1

    ledger = sim.ledger
    m = ledger.metrics()
    tok = sim._tokens(m)
    rows = ledger.conn.execute(
        "SELECT index_no, nav FROM equity ORDER BY index_no"
    ).fetchall()
    navs = [float(r["nav"]) for r in rows]
    closes = [float(b.close) for b in market[symbol]]
    # Buy & hold: mua tối đa lô tại close[start] chịu phí mua 0.15%, giữ tới cuối.
    entry = closes[START_INDEX]
    shares = int((10_000_000 // (entry * LOT)) * LOT)
    fee_rate = 0.0015
    leftover = 10_000_000 - shares * entry * (1 + fee_rate)
    bh_end_value = shares * closes[-1] + leftover
    bh_return = (bh_end_value / 10_000_000 - 1.0) * 100.0
    bh_series = closes[START_INDEX:]

    return {
        "seed": seed,
        "steps": steps,
        "nav": int(m["nav"]),
        "return_pct": float(m["return_pct"]),
        "max_drawdown_pct": float(m["max_drawdown_pct"]),
        "trades_count": int(m["trades_count"]),
        "sell_count": int(m["sell_count"]),
        "fees_paid": int(m["fees_paid"]),
        "tax_paid": int(m["tax_paid"]),
        "token_balance": int(tok["balance"]),
        "token_status": tok["status"],
        "bh_return_pct": bh_return,
        "bh_shares": shares,
        "weekly_bot": _weekly(navs),
        "weekly_bh": _weekly(bh_series),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=500)
    ap.add_argument("--symbol", default="HPG")
    ap.add_argument("--out-json", default=str(ROOT / "data" / "week_test_result.json"))
    ap.add_argument("--out-md", default=str(ROOT / "ket-qua-test-1-tuan.md"))
    args = ap.parse_args()

    t0 = time.time()
    results = []
    for seed in range(1, args.seeds + 1):
        results.append(run_seed(seed, args.symbol))
        if seed % 100 == 0:
            print(f"... {seed}/{args.seeds} seeds ({time.time() - t0:.1f}s)", flush=True)
    elapsed = time.time() - t0

    full_bot = [r["return_pct"] for r in results]
    full_bh = [r["bh_return_pct"] for r in results]
    dd = [r["max_drawdown_pct"] for r in results]
    trades = [r["trades_count"] for r in results]
    costs = [r["fees_paid"] + r["tax_paid"] for r in results]
    weekly_bot = [w for r in results for w in r["weekly_bot"]]
    weekly_bh = [w for r in results for w in r["weekly_bh"]]
    first_week_bot = [r["weekly_bot"][0] for r in results if r["weekly_bot"]]
    first_week_bh = [r["weekly_bh"][0] for r in results if r["weekly_bh"]]
    tokens: dict[str, int] = {}
    for r in results:
        tokens[r["token_status"]] = tokens.get(r["token_status"], 0) + 1
    beat = sum(1 for r in results if r["return_pct"] > r["bh_return_pct"])

    summary = {
        "seeds": args.seeds,
        "symbol": args.symbol,
        "sessions_per_seed": results[0]["steps"],
        "elapsed_seconds": round(elapsed, 1),
        "bot_full": _stats(full_bot),
        "buyhold_full": _stats(full_bh),
        "bot_beats_buyhold_pct": round(100.0 * beat / len(results), 1),
        "max_drawdown_pct": _stats(dd),
        "trades_per_seed": _stats([float(t) for t in trades]),
        "costs_per_seed": _stats([float(c) for c in costs]),
        "token_status": tokens,
        "bot_week": _stats(weekly_bot),
        "buyhold_week": _stats(weekly_bh),
        "first_week_bot": _stats(first_week_bot),
        "first_week_buyhold": _stats(first_week_bh),
    }
    Path(args.out_json).write_text(
        json.dumps({"summary": summary, "per_seed": [{k: v for k, v in r.items() if not k.startswith("weekly")} for r in results]}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    s = summary
    def line(label, st):
        return f"| {label} | {st['mean']:.2f}% | {st['median']:.2f}% | {st['min']:.2f}% → {st['max']:.2f}% | {st['p05']:.2f}% / {st['p95']:.2f}% | {st['pct_negative']:.1f}% / {st['pct_positive']:.1f}% |"

    md = [
        f"# Kết quả mô phỏng 1 tuần (5 phiên) — {args.symbol}, bot SMA 5/20",
        "",
        f"- Chạy {args.seeds} kịch bản synthetic (seed 1..{args.seeds}), mỗi kịch bản {results[0]['steps']} phiên (300 phiên, bắt đầu từ index 30).",
        f"- Thời gian chạy: {elapsed:.1f} giây. DB :memory:, không gọi mạng, không đụng dữ liệu thật.",
        "- Mỗi kịch bản: vốn 10.000.000 ₫, phí mua/bán 0,15%, thuế bán 0,1%, T+2, biên ±7%, bước giá như app.",
        "",
        "## 1) Toàn kỳ 269 phiên",
        "",
        "| Chỉ số | Trung bình | Trung vị | Nhỏ nhất → Lớn nhất | P5 / P95 | % kịch bản lỗ / lãi |",
        "|---|---|---|---|---|---|",
        line("Bot SMA 5/20", s["bot_full"]),
        line(f"Mua-nắm-giữ {args.symbol} (phí mua)", s["buyhold_full"]),
        "",
        f"- Bot thắng mua-nắm-giữ: **{s['bot_beats_buyhold_pct']:.1f}%** kịch bản.",
        f"- Drawdown tối đa trung bình: {s['max_drawdown_pct']['mean']:.2f}% (xấu nhất {s['max_drawdown_pct']['min']:.2f}%).",
        f"- Số lệnh khớp/kịch bản: trung bình {s['trades_per_seed']['mean']:.1f} (nhỏ nhất {s['trades_per_seed']['min']:.0f}, lớn nhất {s['trades_per_seed']['max']:.0f}).",
        f"- Phí+thuế trung bình/kịch bản: {s['costs_per_seed']['mean']:,.0f} ₫".replace(",", "."),
        f"- Trạng thái token cuối: {tokens}",
        "",
        "## 2) 1 tuần = 5 phiên (gộp mọi cửa sổ 5 phiên trượt)",
        "",
        "| Chiến lược | Trung bình | Trung vị | Nhỏ nhất → Lớn nhất | P5 / P95 | % tuần lỗ / lãi |",
        "|---|---|---|---|---|---|",
        line("Bot SMA 5/20 (nav)", s["bot_week"]),
        line("Mua-nắm-giữ (giá, chưa phí)", s["buyhold_week"]),
        "",
        f"- Tổng số cửa sổ 5 phiên: **{s['bot_week']['n']:,}** (bot) / **{s['buyhold_week']['n']:,}** (mua-giữ).".replace(",", "."),
        "",
        "## 3) Riêng tuần đầu tiên sau khi bắt đầu (5 phiên đầu)",
        "",
        "| Chiến lược | Trung bình | Trung vị | Nhỏ nhất → Lớn nhất | P5 / P95 | % lỗ / lãi |",
        "|---|---|---|---|---|---|",
        line("Bot SMA 5/20", s["first_week_bot"]),
        line("Mua-nắm-giữ", s["first_week_buyhold"]),
        "",
        "## Ghi chú",
        "- Dữ liệu synthetic theo seed (random walk + chu kỳ sin), không phải giá thật; kết quả chỉ để hiểu hành vi chiến lược trong simulator, không phải dự báo thị trường.",
        "- Kết quả chi tiết từng seed: `data/week_test_result.json`.",
    ]
    Path(args.out_md).write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
