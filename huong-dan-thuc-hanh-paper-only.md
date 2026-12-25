# Hướng dẫn thực hành — local licensed data và paper-only backtest

**Trạng thái:** Bản hướng dẫn quy trình, chưa phải phê duyệt framework hoặc nguồn dữ liệu. Không phải tư vấn đầu tư. Không giao dịch thật.

## 0. Ranh giới an toàn

- Chỉ chạy nghiên cứu/backtest/paper portfolio local. Không broker, order routing, API trading hay live trading.
- Model có thể gợi ý giả thuyết để con người xem xét; không để LLM quyết định giao dịch hoặc làm nguồn tính PnL chuẩn. PnL phải do code deterministic, có test và dữ liệu/assumption được version hóa.
- Không dùng SSI data cho tới khi có quyền bằng văn bản bao phủ đúng hoạt động: truy cập, cache/lưu, research, derived data và chia sẻ (nếu có). Terms đã ghi nhận trong research có điều khoản hạn chế chia sẻ cả API information đã xử lý; API khả dụng không đồng nghĩa có quyền tái sử dụng.

## 1. Cổng quyền dữ liệu

Trước khi nhận hay xử lý dữ liệu, lập một manifest gồm:

| Trường | Nội dung cần ghi |
|---|---|
| Provider/source | Tên đơn vị, URL và dataset cụ thể |
| Rights evidence | License/terms/giấy phép bằng văn bản, ngày hiệu lực, phạm vi lưu trữ/research/derived/sharing |
| Retrieval | Ngày giờ UTC + timezone nguồn, phương thức nhận, người thực hiện |
| Schema | Symbol, timestamp, timezone, currency, OHLCV units, raw/adjusted semantics |
| History | Coverage, revisions, missing/delisted symbols, corporate-action coverage |
| Integrity | File list, SHA-256, immutable raw snapshot ID |

**Không rõ quyền hoặc phạm vi không bao gồm mục đích dự kiến → dừng.** Không gọi endpoint, tải, cache hoặc đưa data vào backtest. Dùng dữ liệu công khai chỉ khi license/terms cho phép hoạt động đó.

## 2. Đóng băng và kiểm tra dữ liệu local

1. Lưu raw input bất biến, checksum từng file; transformation tạo output mới và ghi recipe/version.
2. Kiểm tra schema, duplicate keys, timestamp order/timezone, missing sessions, OHLC invariants (`low ≤ open/close ≤ high`), volume âm/đơn vị.
3. Kiểm tra symbol changes, suspensions, delistings, corporate actions và điều chỉnh giá. Không tự suy ra adjusted prices từ tên field hoặc từ việc endpoint có lịch sử.
4. Ghi rõ universe có point-in-time hay chỉ là snapshot hiện tại. Snapshot hiện tại không thay thế được lịch sử mã đã delist.
5. Quarantine lỗi chưa giải thích; kết quả dùng dữ liệu đó phải bị gắn `non-conclusive`.

## 3. Cổng quy tắc thị trường

Mỗi rule phải có record `{venue, security_type, value, source_url, clause/page, effective_from, effective_to, verified_by, verified_at}`. Chỉ dùng record đã đối chiếu văn bản chính thức có hiệu lực.

Bao gồm ít nhất calendar, sessions, tick/lot, price bands, reference price/corporate actions, fees/taxes và settlement/cash availability. Nếu rule/calendar của giai đoạn nghiên cứu chưa xác minh, fail closed: loại giai đoạn đó hoặc đánh dấu kết quả không kết luận được. Không hard-code các claim sơ bộ trong tài liệu này thành engine config.

## 4. Baseline và thời điểm khớp

Trước khi xem holdout, ghi hypothesis, universe, signal timing, rebalance timing, baseline, metrics và trial log. Với daily bar, tín hiệu dùng close ngày `t` không được khớp ngược lại tại cùng close nếu thông tin đó chỉ biết sau khi đóng cửa. Next-bar/open chỉ là timing convention, không đảm bảo fill ở giá đó.

OHLC ngày không xác định queue position, intraday spread, partial fills, thứ tự high/low hoặc impact chính xác. Ghi cost model, nguồn hiệu chỉnh, giới hạn và sensitivity; không trình bày ước lượng như observed execution.

## 5. Kiểm soát leakage và multiple testing

- Chia chronological train/validation/locked holdout; fit mọi transform chỉ trên train của từng fold.
- Xây feature theo availability time. Kiểm tra label intervals; purge các mẫu train chồng test khi thiết kế split có overlap. Gap cố định chỉ hợp lý khi horizon cố định và được chứng minh phù hợp.
- Log mọi trial: config, feature, universe, dates, metric, seed, code/data hash; không chỉ lưu run tốt nhất.
- PBO/DSR/CPCV là diagnostic phụ thuộc thiết kế và giả định, không phải giấy chứng nhận hoặc cutoff phổ quát. Không con số nào sửa được data rights thiếu, leakage, cost sai hay universe bias.
- Báo cáo return gross/net, baseline, drawdown, turnover, exposure, uncertainty và failure cases; accuracy/R² đơn độc không chứng minh utility.

## 6. Settlement và paper ledger

Tính fee/tax chỉ từ nguồn đã xác minh theo effective date và biểu phí thực tế. Settlement T+2 (nếu được xác minh cho giai đoạn đó) là constraint cash/inventory trong ledger, không phải transaction-cost rate. Không giả định weekday hoặc cut-off; dùng lịch chính thức. Paper ledger chỉ ghi lệnh giả lập, cash, holdings và lý do reject/partial/no-fill; không gửi lệnh ra broker.

## 7. Báo cáo và điều kiện promote

Mỗi run phải lưu manifest, rule-version, config, code commit/hash, results, caveats và test output. Chỉ kết luận có ý nghĩa trong phạm vi dữ liệu/rules/rights đã xác minh. Không promote mục nào sang `chuc-nang-hoan-thien.md` nếu chưa có bằng chứng sử dụng được; framework chưa được static audit thì không cài/chạy.

## Các chặn hiện tại của dự án

- Quyền dùng SSI/API/derived data chưa có xác nhận bằng văn bản: không gọi API hoặc dùng data SSI.
- QĐ 22/23/54/1541 và một số tax clauses mới đọc trực tiếp một số điều/row (partial); phần còn lại chưa được đọc đầy đủ: không hard-code claims. QĐ39 là predecessor, không dùng cho settlement hiện hành.
- HOSE lịch nghỉ 2027 đã được xem trực tiếp trong PDF 2356/TB-SGDHCM; HNX schedule và các market rules khác còn pending.
- Repo candidates chưa hoàn tất license-text/dependency/advisory/hooks audit; không cài/chạy repo trong lúc này.
