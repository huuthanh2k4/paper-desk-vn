# Thiết kế: VND Paper Desk — app mô phỏng tài khoản 10 triệu VND

**Ngày:** 24/12/2026  
**Chủ dự án:** AI engineer  
**Trạng thái:** đã chốt hướng B, triển khai MVP  
**Liên quan:** `nghien-cuu-bo-sung/08-vibe-trading-assessment.md`

---

## 1. Mục tiêu

Xây một web app chạy local để mô phỏng giao dịch chứng khoán Việt Nam bằng tiền ảo:

- Tài khoản ban đầu **10.000.000 VND**.
- Mua/bán theo phiên, có phí, thuế, lot, tick, biên giá, T+2.
- Theo dõi NAV, lãi/lỗ, drawdown, vị thế, lịch sử lệnh.
- Có chế độ bot đơn giản để “làm theo” một chiến lược, có nhật ký và bài học.
- Giao diện trực quan như app giao dịch: xanh/đỏ, watchlist, chart, order ticket.
- Không có tiền thật, không kết nối broker, không gửi lệnh ra ngoài.

**Không phải mục tiêu:** cam kết lợi nhuận, tối ưu hóa tham số, dự báo giá, hay tuyên bố chiến lược “đã thắng”.

---

## 2. Quyết định kiến trúc

### Đã chọn: hướng B — tự viết simulator nhẹ, Vibe-Trading chỉ làm reference/oracle

Lý do:

- Kiểm soát được dữ liệu, ledger, cash settlement, phí và guardrail.
- Không kéo theo data rights/security/beta của Vibe-Trading.
- Vẫn dùng được phần tốt của Vibe-Trading: mô hình tick/lot/band/T+2 và ý tưởng test.

### Không chọn

- **A. Fork/embed Vibe-Trading:** quá nhiều surface, dữ liệu không có quyền, agent/live connector không cần thiết.
- **C. Sidecar Vibe-Trading:** chỉ cân nhắc sau nếu cần đối chiếu rule; không đưa vào MVP.

---

## 3. Stack

- **Backend:** Python 3.13, FastAPI, Uvicorn, SQLite.
- **Frontend:** HTML/CSS/JavaScript thuần, SVG chart tự vẽ; không CDN, không Node.
- **Tests:** `unittest`/`pytest`.
- **Chạy local:** `python3 -m app.server`, bind `127.0.0.1`.
- **Không dependency mới ngoài FastAPI/Uvicorn đã có trong môi trường.**

---

## 4. Dữ liệu

### MVP: dữ liệu tổng hợp (synthetic)

- 8 mã HOSE-like, giá và volatility hợp lý, sinh deterministically bằng seed.
- 300 phiên, đủ warmup cho SMA.
- Ghi rõ trong UI: **“DỮ LIỆU MÔ PHỎNG — KHÔNG PHẢI GIÁ THẬT”**.
- Không dùng dữ liệu này để kết luận về cổ phiếu thật.

### Sau MVP: adapter dữ liệu có quyền

- Interface `DataSource` để cắm CSV/Parquet/DuckDB hoặc API có quyền.
- Không mặc định gọi Yahoo.
- Kiểm tra schema, ngày, giá raw/adjusted, volume, corporate actions.

---

## 5. Luật mô phỏng

- **Lot:** 100 cp; lệnh lẻ bị từ chối.
- **Tick:** 10 VND (<10k), 50 VND (10k–49.95k), 100 VND (>=50k).
- **Biên:** ±7% so với close phiên trước; chặn mua ở trần, bán ở sàn.
- **Khớp lệnh:** queued order khớp ở **open phiên kế tiếp**, có slippage 0,1% bất lợi, làm tròn tick.
- **T+2 chứng khoán:** lot mua ở phiên t có `available_index = t + 2`; chỉ bán được lot đã available.
- **T+2 tiền bán:** tiền bán vào `cash_pending`, chỉ chuyển thành `cash_available` ở phiên t+2. Không dùng tiền chưa về để mua.
- **Phí:** môi giới 0,15%/chiều; thuế bán 0,1%. Các phí sở/VSDC/clearing chưa đưa vào default; ghi rõ là giả định và có thể cấu hình sau.
- **Không bán khống.**
- **Không same-day round trip.**
- **Không dùng đòn bẩy.**

---

## 6. Kế toán

- `cash_available`: tiền có thể dùng để mua.
- `cash_pending`: tiền bán chờ về.
- `lots`: từng lot mua, qty, giá, buy_index, available_index.
- `trades`: fill đã khớp, phí, thuế, realized PnL.
- `orders`: pending/filled/rejected, lý do reject.
- `equity`: snapshot NAV cuối phiên.
- `journal`: sự kiện và bài học.

**NAV** = cash_available + cash_pending + market value vị thế.

**Realized PnL** theo FIFO lot, trừ phí/thuế bán.

---

## 7. Bot MVP

- Chiến lược: **SMA 5/20** trên một mã do người dùng chọn (mặc định HPG).
- Tín hiệu tại close phiên t:
  - fast > slow và chưa có vị thế → queue mua 30% NAV.
  - fast < slow và có vị thế → queue bán phần available.
- Lệnh được khớp ở open phiên t+1.
- Không tối ưu tham số trong MVP.
- Bot có thể tắt/bật; mọi quyết định ghi journal.

---

## 8. UI

### Header
- Tên app, badge **MÔ PHỎNG**.
- NAV, tiền mặt, lãi/lỗ ngày, lãi/lỗ tổng.
- Nút **Phiên tiếp**, **Đặt lại**.

### Cột trái: Watchlist
- Mã, giá, % thay đổi, sparkline.
- Xanh/đỏ theo chiều tăng/giảm.
- Click để chọn mã.

### Giữa: Chart + vị thế
- Chart nến/đường 60 phiên, trục giá, grid, gradient.
- Badge giá, thay đổi, khối lượng.
- Vị thế hiện tại: qty, avg cost, market value, PnL, available qty.
- Nút Mua/Bán mở order ticket.

### Cột phải: Order ticket + danh sách
- Nhập khối lượng (bội số 100), estimate chi phí.
- Hiển thị cash available, sức mua.
- Danh sách lệnh chờ/đã khớp/từ chối.
- Bot toggle + chọn mã.

### Dưới: Hiệu suất + nhật ký
- Equity curve.
- Return, max drawdown, win rate, profit factor, phí/thuế đã trả, turnover.
- “Điểm kỷ luật” tham khảo (không phải dự báo).
- Bài học tự động từ số liệu.

---

## 9. Điểm kỷ luật / token

App xuất một scorecard nội bộ:

- Return ròng.
- Max drawdown.
- Phí/thuế trên NAV.
- Số lệnh/turnover.
- Tỷ lệ lệnh bị từ chối do vi phạm rule.

**Không** dùng score để tuyên bố “giỏi”; đây là tín hiệu vận hành. Cơ chế thưởng token nằm ngoài app, dựa trên scorecard này và được đánh giá theo chu kỳ, không theo một lệnh may mắn.

---

## 10. Guardrail

- Chỉ bind `127.0.0.1`.
- Không gọi mạng ngoài.
- Không lưu API key/broker credential.
- Không có endpoint đặt lệnh thật.
- Không dùng LLM để tính PnL/quyết định lệnh.
- UI luôn hiển thị disclaimer.
- “Lãi” trong mô phỏng không đủ điều kiện live; cần go-live gate riêng.

---

## 11. Go-live gate (chưa triển khai)

Chỉ xem xét tiền thật khi:

1. Có dữ liệu có quyền, verified.
2. Có tối thiểu 6–12 tháng mô phỏng out-of-sample.
3. Lãi ròng sau phí/thuế, drawdown trong ngưỡng định trước.
4. Có reconciliation ledger và audit trail.
5. Có kill switch, limit order, risk limit.
6. Có review độc lập; không có lỗi dữ liệu/lookahead.
7. Người dùng chấp thuận rõ ràng.

MVP này **không** mở gate đó.

---

## 12. Tiêu chí hoàn thành MVP

- Chạy local, mở web, thấy dashboard.
- Reset về 10.000.000 VND.
- Mua/bán 100 cp, thấy lệnh chờ, khớp phiên sau.
- Bán trước T+2 bị chặn đúng.
- Tiền bán chưa về không dùng được.
- Phí/thuế trừ đúng.
- Bot SMA chạy được ít nhất một chu kỳ mua/bán.
- Có equity curve, metrics, journal.
- Test ledger pass.
- Không có dữ liệu/tiền thật.
