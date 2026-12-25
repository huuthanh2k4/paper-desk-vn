#!/usr/bin/env python3
"""Chạy Paper Desk qua HTTP trong ~1 giờ, bật bot SMA 5/20, ghi lại lãi/lỗ.

- Chỉ dùng file trong thư mục chat (DB test riêng, không đụng data/paper_desk.db).
- Không gọi API ngoài. Không broker.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.market import SyntheticMarket  # noqa: E402

TOTAL_SESSIONS = 300
START_INDEX = 30
STEPS = TOTAL_SESSIONS - START_INDEX - 1  # 269 lần advance


def http_json(url: str, method: str = "GET", body: dict | None = None, timeout: float = 10) -> tuple[int, dict]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"} if data is not None else {},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            payload = json.loads(exc.read().decode("utf-8"))
        except Exception:
            payload = {"detail": str(exc)}
        return exc.code, payload


def wait_health(base: str, timeout: float = 30) -> None:
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        try:
            code, payload = http_json(f"{base}/api/health", timeout=2)
            if code == 200 and payload.get("ok"):
                return
        except Exception as exc:  # noqa: BLE001
            last = exc
        time.sleep(0.3)
    raise RuntimeError(f"Server không lên: {last}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=3600.0, help="Tổng thời gian test (giây)")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--db", default=str(ROOT / "data" / "paper_1h_test.db"))
    ap.add_argument("--symbol", default="HPG")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--no-sleep", action="store_true", help="Chỉ dành cho smoke test script")
    args = ap.parse_args()

    base = f"http://127.0.0.1:{args.port}"
    db_path = Path(args.db)
    if db_path.exists():
        db_path.unlink()

    env = os.environ.copy()
    env["PAPER_DESK_DB"] = str(db_path)
    env["PAPER_DESK_HOST"] = "127.0.0.1"
    env["PAPER_DESK_PORT"] = str(args.port)

    log_path = ROOT / "data" / "paper_1h_server.log"
    log_file = open(log_path, "w", encoding="utf-8")
    server = subprocess.Popen(
        [sys.executable, "-m", "app.server"],
        cwd=str(ROOT),
        env=env,
        stdout=log_file,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )

    started_at = datetime.now(timezone.utc)
    t0 = time.monotonic()
    errors: list[dict] = []
    progress_path = ROOT / "data" / "paper_1h_progress.json"
    result_path = ROOT / "data" / "paper_1h_result.json"

    def save(path: Path, obj: dict) -> None:
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)

    try:
        wait_health(base)
        code, _ = http_json(f"{base}/api/reset", "POST", {})
        if code != 200:
            raise RuntimeError(f"reset failed: {code}")
        code, bot = http_json(f"{base}/api/bot", "POST", {"enabled": True, "symbol": args.symbol})
        if code != 200 or not bot.get("ok"):
            raise RuntimeError(f"bot failed: {code} {bot}")

        code, st = http_json(f"{base}/api/state?symbol={args.symbol}")
        start_state = st

        interval = 0.0 if args.no_sleep else args.duration / STEPS
        fills_total = 0
        bot_orders_total = 0
        sessions_done = 0
        last_state = start_state

        for step in range(1, STEPS + 1):
            if not args.no_sleep:
                target = t0 + step * interval
                delay = target - time.monotonic()
                if delay > 0:
                    time.sleep(delay)
            code, adv = http_json(f"{base}/api/advance", "POST", {}, timeout=30)
            if code != 200 or not adv.get("ok"):
                errors.append({"step": step, "code": code, "body": adv})
                if code == 200 and not adv.get("ok"):
                    # Hết dữ liệu mô phỏng: dừng bình thường.
                    break
                continue
            sessions_done = step
            fills_total += len(adv.get("fills") or [])
            bot_orders_total += len(adv.get("bot_orders") or [])
            last_state = adv.get("state") or last_state
            if step % 10 == 0 or step == 1 or step == STEPS:
                save(
                    progress_path,
                    {
                        "updated_at": datetime.now(timezone.utc).isoformat(),
                        "elapsed_seconds": round(time.monotonic() - t0, 1),
                        "sessions_done": sessions_done,
                        "sessions_total": STEPS,
                        "progress": last_state.get("progress"),
                        "nav": last_state.get("account", {}).get("nav"),
                        "pnl": last_state.get("account", {}).get("total_pnl"),
                        "pnl_pct": last_state.get("account", {}).get("total_pnl_pct"),
                        "token": (last_state.get("tokens") or {}).get("label"),
                        "fills_total": fills_total,
                        "bot_orders_total": bot_orders_total,
                        "errors": len(errors),
                    },
                )

        code, final_state = http_json(f"{base}/api/state?symbol={args.symbol}")
        if code != 200:
            errors.append({"final_state": code, "body": final_state})
            final_state = last_state
        elapsed = time.monotonic() - t0
        finished_at = datetime.now(timezone.utc)

        result = {
            "started_at": started_at.isoformat(),
            "finished_at": finished_at.isoformat(),
            "elapsed_seconds": round(elapsed, 1),
            "duration_requested_seconds": args.duration,
            "sessions_done": sessions_done,
            "sessions_total": STEPS,
            "interval_seconds": round(interval, 3),
            "symbol": args.symbol,
            "seed": args.seed,
            "db": str(db_path),
            "errors": errors,
            "final": {
                "account": final_state.get("account"),
                "metrics": final_state.get("metrics"),
                "tokens": final_state.get("tokens"),
                "progress": final_state.get("progress"),
                "positions": final_state.get("positions"),
                "orders": final_state.get("orders"),
                "trades": final_state.get("trades"),
                "journal": final_state.get("journal"),
            },
            "start": {
                "account": start_state.get("account"),
                "metrics": start_state.get("metrics"),
                "tokens": start_state.get("tokens"),
            },
        }
        save(result_path, result)

        acc = result["final"]["account"] or {}
        met = result["final"]["metrics"] or {}
        tok = result["final"]["tokens"] or {}
        def vnd(value):
            try:
                return f"{int(round(float(value))):,}".replace(",", ".") + " ₫"
            except Exception:
                return "—"

        lines = [
            "# Kết quả test web Paper Desk (~1 giờ)",
            "",
            f"- Bắt đầu: {result['started_at']}",
            f"- Kết thúc: {result['finished_at']}",
            f"- Thời gian chạy: {result['elapsed_seconds']} giây (yêu cầu {args.duration} giây)",
            f"- Số phiên đã chạy: {sessions_done}/{STEPS} (DB test riêng: `{db_path.name}`)",
            f"- Chiến lược: bot SMA 5/20 trên {args.symbol}, đặt lệnh phiên này khớp phiên sau",
            f"- Lỗi HTTP: {len(errors)}",
            "",
            "## Kết quả lãi/lỗ",
            f"- NAV ban đầu: {vnd(result['start']['account']['nav'])}",
            f"- NAV cuối: {vnd(acc.get('nav'))}",
            f"- P&L ròng: {vnd(acc.get('total_pnl'))}",
            f"- Tỷ lệ: {acc.get('total_pnl_pct', 0):.4f}%",
            f"- Drawdown tối đa: {met.get('max_drawdown_pct', 0):.4f}%",
            f"- Số lệnh khớp: {met.get('trades_count', 0)} (bán: {met.get('sell_count', 0)}, thắng: {met.get('win_rate', 0):.1f}%)",
            f"- Phí: {vnd(met.get('fees_paid'))}; thuế: {vnd(met.get('tax_paid'))}",
            f"- Vòng quay: {met.get('turnover_pct', 0):.1f}% NAV",
            f"- Token: {tok.get('balance')} ({tok.get('label')})",
            f"- Xếp hạng: {met.get('grade')} (điểm {met.get('score')})",
            "",
            "## Vị thế cuối",
        ]
        for p in result["final"]["positions"] or []:
            lines.append(f"- {p['symbol']}: {p['qty']} cp, khả dụng {p['available_qty']}, P&L {vnd(p.get('pnl', 0))}")
        if not result["final"]["positions"]:
            lines.append("- (không có)")
        lines += ["", "## Ghi chú", "- Dữ liệu là **tổng hợp** (seed 42), không phải giá thật; kết quả chỉ kiểm tra engine/web, không phải kết luận thị trường.", "- Không gọi API ngoài, không broker, không đụng `data/paper_desk.db`."]
        (ROOT / "ket-qua-test-1h.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(json.dumps({"ok": True, "elapsed": elapsed, "nav": acc.get("nav"), "pnl_pct": acc.get("total_pnl_pct"), "errors": len(errors)}, ensure_ascii=False))
        return 0
    finally:
        try:
            if server.poll() is None:
                os.killpg(os.getpgid(server.pid), signal.SIGTERM)
                time.sleep(1)
                if server.poll() is None:
                    os.killpg(os.getpgid(server.pid), signal.SIGKILL)
        except Exception:
            pass
        log_file.close()


if __name__ == "__main__":
    raise SystemExit(main())
