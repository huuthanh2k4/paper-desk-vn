# VND Paper Desk Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

> **Trạng thái thực thi (24/12/2026):** Task 1–6 đã implement và kiểm thử: 25 pytest pass, `node --check` pass, smoke HTTP + QA Playwright desktop/mobile. Các bước "Commit" không thực hiện vì thư mục dự án chưa phải git repo. Kết quả và giới hạn: `chuc-nang-hoan-thien.md`, `README-paper-desk.md`.

**Goal:** Build a local web app that simulates a 10,000,000 VND Vietnamese equity account with realistic board rules, cash settlement, fees, a simple bot, and a trading-app-style dashboard.

**Architecture:** A small FastAPI service owns a SQLite ledger and a deterministic synthetic HOSE-like market. The browser is plain HTML/CSS/JS with SVG charts. Vibe-Trading is reference-only; no runtime dependency on it.

**Tech Stack:** Python 3.13, FastAPI, Uvicorn, SQLite, vanilla JS/CSS, pytest.

**Spec:** `docs/superpowers/specs/2026-12-24-paper-desk-design.md`

## Global Constraints

- Initial cash exactly `10_000_000` VND.
- Long-only; board lot `100`; no leverage; no same-day round trip.
- T+2 for shares and for sale proceeds.
- Buy at next open with adverse slippage `0.1%`; tick grid `10/50/100` VND; band `±7%`.
- Brokerage `0.15%` per side; sell tax `0.1%`; other fees excluded and labeled as assumptions.
- No network calls, no broker credentials, no real orders.
- UI must label data as synthetic and the account as simulated.
- Bind to `127.0.0.1` only.

## Review Focus

- A sell before T+2 must be rejected, not silently reduced.
- Sale proceeds must not be spendable before their settlement bar.
- A buy at the ceiling or sell at the floor must be rejected.
- A sub-lot order must be rejected, not rounded into a different order.
- Reset must restore exactly 10,000,000 VND and clear all pending state.

---

### Task 1: Market rules and synthetic bars

**Files:**
- Create: `app/market.py`
- Test: `tests/test_market.py`

**Interfaces:**
- `Bar` dataclass: `date: str, open: float, high: float, low: float, close: float, volume: int`
- `tick_size(price: float) -> float`
- `round_down(price: float) -> float`
- `round_up(price: float) -> float`
- `price_limits(reference: float, band: float = 0.07) -> tuple[float, float]`
- `apply_slippage(price: float, side: str) -> float`
- `SyntheticMarket(seed: int = 42).bars() -> dict[str, list[Bar]]`
- `SYMBOLS: dict[str, dict]` with `name`, `sector`, `base_price`

- [ ] **Step 1: Write failing tests** for tick bands, ceiling/floor rounding, and a 300-bar deterministic series where every OHLC bar is valid and every close stays inside the generated band.
- [ ] **Step 2: Run tests; expect import failure.**
- [ ] **Step 3: Implement `app/market.py`** with the exact signatures above. Generate bars with `random.Random(seed)`, round prices to tick, ensure `low <= min(open, close)` and `high >= max(open, close)`.
- [ ] **Step 4: Run tests; expect pass.**
- [ ] **Step 5: Commit** `add synthetic market rules`.

---

### Task 2: SQLite ledger, T+2, fees, cash settlement

**Files:**
- Create: `app/db.py`, `app/ledger.py`
- Test: `tests/test_ledger.py`

**Interfaces:**
- `connect(path: str) -> sqlite3.Connection`
- `init_schema(conn) -> None`
- `PaperLedger(path: str, market: dict[str, list[Bar]])`
- `reset() -> None`
- `account() -> dict`
- `positions(index: int) -> list[dict]`
- `queue_order(symbol: str, side: str, qty: int, index: int) -> dict`
- `execute_pending(index: int) -> list[dict]`
- `release_cash(index: int) -> None`
- `mark(index: int) -> dict`
- `metrics() -> dict`
- `state(index: int) -> dict`

- [ ] **Step 1: Write failing tests** for: buy 100 HPG debits notional + 0.15%; sell before T+2 rejected; sell at T+2 succeeds but cash is pending; cash becomes available at T+2; reset restores 10,000,000.
- [ ] **Step 2: Run tests; expect failure.**
- [ ] **Step 3: Implement schema and ledger.** Use integer VND for cash and FIFO lots. A sell consumes only lots with `available_index <= index`. Sale proceeds create a `cash_events` row with `available_index = index + 2`. Buys may only use `cash_available`.
- [ ] **Step 4: Run tests; expect pass.**
- [ ] **Step 5: Commit** `add paper ledger with T+2 and fees`.

---

### Task 3: Simulation engine, bot, metrics

**Files:**
- Create: `app/engine.py`
- Test: `tests/test_engine.py`

**Interfaces:**
- `Simulation(db_path: str, seed: int = 42)`
- `reset() -> dict`
- `state() -> dict`
- `order(symbol: str, side: str, qty: int) -> dict`
- `advance() -> dict`
- `set_bot(enabled: bool, symbol: str = "HPG") -> dict`

- [ ] **Step 1: Write failing tests** for advancing one bar, executing a queued buy at next open, bot producing a buy/sell cycle, and metrics containing `nav`, `return_pct`, `max_drawdown_pct`, `fees_paid`, `tax_paid`.
- [ ] **Step 2: Run tests; expect failure.**
- [ ] **Step 3: Implement engine.** `advance()` increments index, releases cash, executes pending orders, marks to market, optionally queues one bot order for the next bar, and records equity.
- [ ] **Step 4: Run tests; expect pass.**
- [ ] **Step 5: Commit** `add simulation engine and SMA bot`.

---

### Task 4: FastAPI routes and state payload

**Files:**
- Create: `app/server.py`, `app/__init__.py`
- Test: `tests/test_server.py`

**Interfaces:**
- `create_app(db_path: str | None = None) -> FastAPI`
- `GET /api/state`
- `POST /api/order` body `{symbol, side, qty}`
- `POST /api/advance`
- `POST /api/reset`
- `POST /api/bot` body `{enabled, symbol}`
- Static files at `/`

- [ ] **Step 1: Write failing tests** with `fastapi.testclient.TestClient` for state shape, order rejection, advance, and reset.
- [ ] **Step 2: Run tests; expect failure.**
- [ ] **Step 3: Implement routes.** Return JSON-safe dicts; bind only when run as `__main__`.
- [ ] **Step 4: Run tests; expect pass.**
- [ ] **Step 5: Commit** `add paper desk API`.

---

### Task 5: Trading dashboard UI

**Files:**
- Create: `web/index.html`, `web/styles.css`, `web/app.js`
- Test: manual smoke via `curl` and browser screenshot if available.

**Interfaces:**
- Consumes `/api/state`, `/api/order`, `/api/advance`, `/api/reset`, `/api/bot`.

- [ ] **Step 1: Build layout** with header NAV/P&L, watchlist, SVG chart, order ticket, positions, orders, equity curve, metrics, journal, and synthetic-data badge.
- [ ] **Step 2: Wire actions** with `fetch`, disable buttons while pending, show toast for accept/reject.
- [ ] **Step 3: Verify** page loads, order flow works, green/red states render, mobile layout stacks.
- [ ] **Step 4: Commit** `add trading dashboard`.

---

### Task 6: Runbook and smoke test

**Files:**
- Create: `README-paper-desk.md`
- Modify: `ke-hoach.md`, `lich-su-tiep-tuc.md`

- [ ] **Step 1: Document** `python3 -m app.server`, reset, data limitations, no-live guardrail, and token scorecard.
- [ ] **Step 2: Run** `pytest -q` and a local `curl` smoke test.
- [ ] **Step 3: Record** results and remaining gaps.
- [ ] **Step 4: Commit** `document paper desk MVP`.
