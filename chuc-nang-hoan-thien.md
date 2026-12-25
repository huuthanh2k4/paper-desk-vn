# Phần đã hoàn thiện và kiểm chứng

> Chỉ ghi nội dung đã qua kiểm tra sử dụng được. Phần đang làm hoặc mới nghiên cứu nằm trong `ke-hoach.md`, mục “Đợi kiểm tra”.

## 2026-12-24 — Paper Desk MVP (mô phỏng, dữ liệu tổng hợp)

**Đã hoàn thiện:** ứng dụng web local mô phỏng tài khoản cổ phiếu Việt Nam 10.000.000 ₫, có ledger SQLite, T+2, phí/thuế, lệnh chờ khớp phiên sau, bot SMA 5/20, token sinh tồn và dashboard tiếng Việt.

**Cách kiểm tra đã chạy:**
- `python3 -m pytest -q tests` → **25 passed** (market, ledger, engine, server).
- `node --check web/app.js` → pass.
- HTTP smoke: `/`, `/static/app.js`, `/static/styles.css`, `/api/health`, `/api/state`, `/api/order`, `/api/advance`, `/api/bot`, `/api/reset`.
- Playwright/Chromium headless (desktop 1440px, mobile 390×844): đặt mua 300 HPG → sang phiên → khớp lệnh; NAV/P&L đổi màu xanh; token 105 `SỐNG`; vị thế hiện `Chờ T+2`; tooltip nến hiển thị OHLCV; chế độ BÁN hiện thuế và nhãn "Thực nhận"; không lỗi console; không tràn ngang trên mobile.

**Lỗi đã phát hiện và sửa trong quá trình kiểm tra:**
- Thiếu `id="sideToggle"` nên nút MUA/BÁN không có sự kiện.
- Tooltip dùng thuộc tính `hidden` trong khi CSS dùng class `.hidden` → tooltip không bao giờ hiện.
- Biểu đồ dùng viewBox cố định 920×380 gây méo chữ khi co giãn; nay đo kích thước thật của khung.
- Token meter chia sai thang (đầy ở 300 token thay vì 1.000).
- Nhật ký hiển thị `10,000,000 VND` / `1,000` kiểu Mỹ; nay là `10.000.000 ₫` / `1.000`.
- Nút "Phiên tiếp theo" vẫn bấm được khi token đã chết; nay bị khoá.

**Bằng chứng file:** `app/`, `web/`, `tests/`, `README-paper-desk.md`.

**Giới hạn (quan trọng):**
- Đây là **mô phỏng**, không gửi lệnh thật, không kết nối broker, không dùng tiền thật.
- Dữ liệu giá là tổng hợp, tất định từ seed 42; không phải giá thị trường.
- Quy tắc tick 10/50/100 ₫, biên ±7%, lô 100, T+2, phí 0,15%, thuế bán 0,1% vẫn là **giả định chờ xác minh** QĐ22 Phụ lục III, QĐ23, QĐ54 và văn bản thuế hiện hành.
- Chưa có dữ liệu có license, chưa backtest trên dữ liệu thật, chưa đủ điều kiện cho bất kỳ go-live gate nào.
