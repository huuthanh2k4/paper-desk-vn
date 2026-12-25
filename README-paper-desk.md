# Paper Desk — sàn mô phỏng cổ phiếu Việt Nam (10.000.000 ₫)

Ứng dụng web chạy local, mô phỏng một tài khoản cổ phiếu Việt Nam **10.000.000 ₫** bằng dữ liệu tổng hợp. Không kết nối broker, không gửi lệnh thật, không dùng tiền thật, không phải tư vấn đầu tư.

- Trạng thái: MVP chạy được, đã kiểm thử tự động + kiểm tra giao diện bằng trình duyệt headless.
- Dữ liệu: 8 mã tổng hợp, 300 phiên, sinh tất định từ `seed=42` (`app/market.py`).
- Mọi con số hiển thị là **mô phỏng**; giá không phải giá thị trường.

## Chạy ứng dụng

```bash
python3 -m pip install fastapi uvicorn pytest httpx
python3 -m app.server
# mở http://127.0.0.1:8000
```

- Chỉ bind `127.0.0.1`, không mở ra mạng ngoài.
- DB mặc định: `data/paper_desk.db`. Đổi bằng biến môi trường:
  ```bash
  PAPER_DESK_DB=/tmp/paper.db python3 -m app.server
  ```
- Nút **Đặt lại** đưa tài khoản về đúng 10.000.000 ₫ và xoá lệnh/vị thế/nhật ký.
- Cách chạy khác (không qua `__main__`):
  ```bash
  PAPER_DESK_DB=/tmp/paper.db uvicorn app.server:app --host 127.0.0.1 --port 8000
  ```

## Kiểm thử

```bash
python3 -m pytest -q tests     # 25 test
node --check web/app.js        # nếu máy có Node
```

Bộ test bao phủ: tick/biên độ/slippage, T+2 cho cổ phiếu và tiền bán, phí/thuế, từ chối lô lẻ, trần/sàn, reset, bot SMA, token, API route, định dạng số Việt Nam trong nhật ký.

## Tính năng giao diện

- **Tổng tài sản**: NAV, P&L ròng, % thay đổi, đường vốn chủ sở hữu, điểm kỷ luật.
- **Token sinh tồn**: thưởng theo lợi nhuận, trừ theo drawdown và phí/thuế; trạng thái `SỐNG` / `BỊ THƯƠNG` / `CHẾT TOKEN`.
- **Sức mua**: tiền mặt khả dụng, tiền bán chờ T+2, giá trị cổ phiếu; ghi rõ không đòn bẩy/bán khống.
- **Watchlist**: 8 mã, sparkline, giá/thay đổi màu xanh–đỏ.
- **Biểu đồ**: nến ngày + khối lượng + SMA 5/20, chọn 1M/3M/6M, tooltip OHLCV.
- **Phiếu lệnh**: mua/bán, bước giá 100, nút ±100 và "Tối đa", ước tính giá khớp (trượt 0,1%), phí 0,15%, thuế bán 0,1%, tổng thanh toán.
- **Vị thế**: giá vốn, giá hiện tại, P&L, trạng thái T+2.
- **Lệnh**: chờ khớp / đã khớp / từ chối kèm lý do.
- **Chỉ số**: lợi nhuận, drawdown tối đa, tỷ lệ thắng, profit factor, phí + thuế, vòng quay, xếp hạng.
- **Nhật ký**: đặt lệnh, khớp lệnh, tiền về, bot, reset.
- **Bot SMA 5/20**: tuỳ chọn, phân bổ 30% sức mua, chỉ vào lệnh khi có tín hiệu cắt.

Giao diện responsive: 3 cột trên desktop, xếp dọc trên mobile; bảng rộng cuộn ngang trong khung.

## Quy tắc mô phỏng (đang là giả định)

| Quy tắc | Giá trị đang dùng | Trạng thái |
|---|---|---|
| Vốn ban đầu | 10.000.000 ₫ | giả định thiết kế |
| Lô chẵn | 100 cổ phiếu | chờ xác minh QĐ22 Phụ lục III |
| Bước giá | 10 / 50 / 100 ₫ theo khoảng giá | chờ xác minh |
| Biên độ | ±7% | chờ xác minh |
| Khớp lệnh | giá mở cửa phiên kế tiếp, trượt bất lợi 0,1% | giả định mô hình |
| Phí môi giới | 0,15%/chiều | giả định |
| Thuế bán | 0,1% | chờ xác minh văn bản thuế hiện hành |
| Thanh toán | T+2 cho cổ phiếu và tiền bán | chờ xác minh QĐ54 |
| Bán khống / đòn bẩy | không | giả định thiết kế |

Các quy tắc trên **chưa phải kết luận pháp lý**. Nguồn chính thức và phần còn thiếu được ghi trong `tai-lieu-tai-chinh-va-nguon-du-lieu.md`, `nghien-cuu-bo-sung/01-qd22-appendix-iii.md`, `03-qd54-va-qd1541.md`.

## Cấu hình LLM API (bàn giao dùng độc lập, kiểu OpenAI-compatible)

Mục đích: cho phép bạn tự cắm API LLM của mình để dùng trợ lý/phân tích trong app mà **không cần chạy qua agent này**. Mặc định **chưa cấu hình**.

- Chỉ hỗ trợ endpoint kiểu **OpenAI-compatible**: `POST {BASE_URL}/chat/completions` (hoặc `{BASE_URL}/v1/chat/completions`).
- Không lưu key vào DB, không in key ra log/response. Key chỉ đọc từ biến môi trường.
- LLM **không** đặt lệnh, **không** kết nối broker, **không** tính PnL thay ledger. PnL/khớp lệnh vẫn do engine.

1) Tạo file env từ mẫu (không commit key thật):
```bash
cp config.example.env .env
# sửa .env: đặt PAPER_DESK_LLM_BASE_URL / PAPER_DESK_LLM_API_KEY / PAPER_DESK_LLM_MODEL
```

2) Chạy app với env (ví dụ):
```bash
set -a; source .env; set +a
python3 -m app.server
```

Biến môi trường:
- `PAPER_DESK_LLM_BASE_URL` (vd `https://api.openai.com/v1` hoặc endpoint tương thích)
- `PAPER_DESK_LLM_API_KEY`
- `PAPER_DESK_LLM_MODEL`
- `PAPER_DESK_LLM_TIMEOUT` (giây, mặc định 60)
- `PAPER_DESK_LLM_PROVIDER` (nhãn hiển thị, mặc định `openai-compatible`)

Kiểm tra trạng thái cấu hình (không lộ secret):
```bash
curl http://127.0.0.1:8000/api/config
```

## API

| Method | Đường dẫn | Mô tả |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"mode":"paper","data":"synthetic"}` |
| GET | `/api/config` | Trạng thái cấu hình (LLM đã cấu hình chưa, không có secret) |
| GET | `/api/state?symbol=HPG` | Toàn bộ state cho UI |
| POST | `/api/order` | `{symbol, side, qty}`; trả `ok`, `reason`, `state` |
| POST | `/api/advance` | Sang phiên kế tiếp; trả `fills`, `bot_orders`, `state` |
| POST | `/api/bot` | `{enabled, symbol}` |
| POST | `/api/reset` | Reset tài khoản mô phỏng |
| POST | `/api/llm/chat` | `{message, system?}`; gọi LLM OpenAI-compatible (cần cấu hình env) |

Lệnh mua/bán được xếp hàng `PENDING` và chỉ khớp khi gọi `/api/advance`, đúng mô hình "đặt trước, khớp phiên sau".

## Dữ liệu

- `SyntheticMarket` sinh giá theo random walk có seed, làm tròn tick, giữ trong biên ±7%, có khối lượng.
- Không dùng Yahoo Finance, SSI, hay dataset tải về. Không có quyền dữ liệu thị trường thật.
- Adapter dữ liệu có license sẽ được thêm sau khi có quyền sử dụng bằng văn bản.

## Giới hạn đã biết

- Chỉ nến ngày; không order book, không khớp một phần, không ATO/ATC, không phiên liên tục.
- Khớp toàn bộ tại giá mở cửa + trượt; không mô phỏng thanh khoản/ADV, không trượt theo khối lượng.
- T+2 đơn giản hoá: không lịch nghỉ lễ, không phân bổ tiền/chứng khoán theo giờ.
- Chưa mô hình phí sàn, phí VSDC, VAT; chưa có corporate actions/điều chỉnh giá.
- Chưa có đăng nhập, phân quyền, mã hoá; chỉ dùng local một người.
- Không có cơ chế chống sửa DB; người dùng kiểm soát toàn bộ file.

## Cấu trúc

```
app/
  market.py    # bar, tick, biên độ, slippage, dữ liệu tổng hợp
  db.py        # schema SQLite
  ledger.py    # tài khoản, lệnh, T+2, phí/thuế, metrics
  engine.py    # Simulation, bot SMA, token, state cho UI
  server.py    # FastAPI + static + entrypoint local
web/
  index.html, styles.css, app.js
tests/
  test_market.py, test_ledger.py, test_engine.py, test_server.py
docs/superpowers/specs/2026-12-24-paper-desk-design.md
docs/superpowers/plans/2026-12-24-paper-desk.md
```

## Kiểm chứng đã chạy (24/12/2026)

- `python3 -m pytest -q tests` → **25 passed**.
- `node --check web/app.js` → pass.
- Playwright/Chromium headless: mở dashboard, đặt mua 300 HPG, sang phiên, khớp lệnh, thấy vị thế + P&L xanh, token 105, tooltip nến hoạt động; chuyển sang BÁN thấy thuế và nhãn "Thực nhận"; mobile 390×844 không tràn ngang; không có lỗi console.
- Các lỗi tìm thấy và đã sửa: thiếu `id="sideToggle"` khiến nút MUA/BÁN không bấm được; tooltip dùng thuộc tính `hidden` trong khi CSS dùng class `.hidden`; biểu đồ dùng viewBox cố định gây méo chữ; token meter sai thang; nhật ký hiển thị `10,000,000 VND` thay vì `10.000.000 ₫`.

## Bước tiếp theo

1. Xác minh điều khoản chính thức (QĐ22 Phụ lục III, QĐ23, QĐ54, thuế) trước khi đổi nhãn "giả định".
2. Bổ sung adapter dữ liệu có license và quyền sử dụng bằng văn bản.
3. Chạy paper trading dài hơn, đo hiệu suất sau chi phí; chỉ khi đó mới xét go-live gate riêng.
4. Không kết nối broker/live cho đến khi có phê duyệt rõ ràng của người dùng.
