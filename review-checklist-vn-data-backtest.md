# Independent Reviewer Checklist — VN Equity Data Integrity & Backtest Methodology

**Ngày:** 23/12/2026 · **Trạng thái:** ĐỢI KIỂM TRA · **Phạm vi:** review tài liệu/nguồn; không chạy code/API, không khuyến nghị giao dịch. Các điều kiện chưa xác minh phải chặn sử dụng production/paper conclusions.

## A. Cổng pass/fail

| # | Cổng | Tiêu chí pass | Bằng chứng / nguồn |
|---|---|---|---|
| 1 | License và redistrib | Có quyền bằng văn bản cho lưu trữ, research, dẫn xuất, chia sẻ, attribution và retention; phân biệt API free với data rights | SSI Terms: https://developers.ssi.com.vn/en/term-condition §3 cấm dùng API info ngoài mục đích trading của Client và cấm cung cấp cho bên thứ ba, kể cả dữ liệu xử lý. FAQ miễn phí API không cấp quyền dữ liệu: https://developers.ssi.com.vn/en/docs/faq/service-overview |
| 2 | Raw/adjusted & corporate actions | Xác định semantics giá; dựng ledger sự kiện, PIT, đối chiếu giá tham chiếu và ngoại lệ quy chế | OHLC: https://developers.ssi.com.vn/en/docs/api-reference/data-ohlc ; corporateActions https://developers.ssi.com.vn/en/docs/api-reference/data-corporateActions ; masterData https://developers.ssi.com.vn/en/docs/api-reference/data-masterData. Docs OHLC không có adjusted flag; action range tối đa 5 ngày, fields ratio/date có thể rỗng. Cần xác nhận SSI, không tự giả định adjusted. |
| 3 | PIT universe / delisted | Universe as-of từng ngày; gồm mã delist/suspend/chuyển sàn; board/symbol history | `securitiesByBoard` không có as-of: https://developers.ssi.com.vn/en/docs/api-reference/data-securitiesByBoard. HOSE thông báo chuyển toàn bộ cổ phiếu niêm yết HNX sang HOSE 28/12/2026: https://www.hsx.vn/vi/tin-tuc/hose-cac-quy-dinh-giao-dich-doi-voi-cac-co-phieu-chuyen-san-tu-hnx-sang-hose/2520516 |
| 4 | Calendar/time | Lịch sở theo từng năm, timezone Asia/Ho_Chi_Minh, không lấy weekday calendar mặc định | HOSE lịch 2026: https://www.hsx.vn/vi/tin-tuc/hose-thong-bao-lich-nghi-giao-dich-nam-2026/2422804 ; SSI session docs https://developers.ssi.com.vn/en/docs/getting-started/terms-and-environments. Ngoài 2 holiday label HOSE 2027 đã Browse-verify trong notice 2356, các lịch còn lại cần verify từ PDF/Browse khi có thể. |
| 5 | Market mechanics | Phiên, ATO/ATC, tick, lot, price band, no/partial fill, price limits và lịch sử rules được version hóa | SSI docs và HOSE rules; không hard-code một rule xuyên mọi năm. HOSE official materials: https://www.hsx.vn/ ; VNX legal docs https://www.vnx.vn/vi/van-ban-phap-ly/ |
| 6 | Costs/settlement | Có phí sàn, broker, VAT, thuế, spread, slippage, impact, T+2 và hiệu lực từng kỳ | HOSE legal docs: https://www.hsx.vn/vi/van-ban-phap-quy/ ; SSC: https://ssc.gov.vn/ ; VSDC: https://vsdc.vn/ . Từng mức phí/settlement phải đối chiếu văn bản gốc hiện hành trước khi encode. |
| 7 | Daily bar execution | Tín hiệu sau close t khớp ở mốc khả thi kế tiếp; không giả định stop/close fill chính xác | SSI OHLC chỉ là bars; không order book lịch sử. backtesting.py: https://kernc.github.io/backtesting.py/doc/backtesting/backtesting.html ; vectorbt: https://vectorbt.dev/api/portfolio/base/ |
| 8 | ML leakage & multiple trials | Walk-forward/holdout, fit transforms chỉ trên train, log mọi trial, PIT features, PBO/DSR khi phù hợp | PBO https://doi.org/10.21314/jcf.2016.322 ; DSR https://doi.org/10.3905/jpm.2014.40.5.094 ; Lo–MacKinlay https://doi.org/10.1093/rfs/3.3.431 ; scikit-learn leakage https://scikit-learn.org/stable/common_pitfalls.html |
| 9 | Provenance/reproducibility | Raw snapshots + checksum, nguồn/observed_at, calendar/rule versions, adjusted flag, missing/revisions | Lưu manifest, config, code/dependency versions và data hash để chạy lại đúng cùng snapshot. |

## B. Project-killer risks

1. **SSI data-rights hard stop:** Terms §3 cấm dùng ngoài trading purpose của Client và chia sẻ với bên thứ ba cả dữ liệu processed; cần giấy phép sửa đổi trước khi làm dataset dùng chung/tín hiệu phân phối.
2. **Adjusted/PIT data không đủ:** OHLC docs không cho thấy adjusted flag; corporate actions có giới hạn/rỗng; securities board API không as-of. Chưa có universe survivorship-free thì không kết luận backtest.
3. **Market regime/calendar thay đổi:** lịch nghỉ, chuyển sàn và rule khác theo ngày; board tag tĩnh làm sai lịch sử.
4. **Daily-bar fill ảo:** OHLC không cho biết thứ tự high/low, order queue, partial fill, spread/impact; trần/sàn và ATO/ATC làm giả định close-fill không thực tế.
5. **Leakage/multiple testing:** same-bar, future adjusted data, selection trên nhiều thử nghiệm có thể tạo alpha/Sharpe giả. Dùng PBO/DSR như diagnostic theo thiết kế và policy định trước (không coi PBO >0.05 là ngưỡng loại phổ quát); `t > 3` của Harvey–Liu–Zhu chỉ tham khảo trong bối cảnh factor discovery và giả định bài, không phải ngưỡng chung.
6. **SSI access/UAT không rõ:** các trang registration/FAQ có điểm khác nhau; UAT availability, quota, data rights và entitlement phải xác nhận với SSI.
7. **Market-rule misimplementation risk:** hai lượt agent audit phát hiện bản tóm tắt ban đầu sai lịch weekday, bands HOSE/HNX, ex-right threshold, HNX session, settlement example và dùng secondary URLs như primary. Giữ toàn bộ rule specs ở trạng thái pending cho tới khi agent chính đối chiếu PDF gốc và effective-date.

## C. Còn thiếu — chưa xác minh

- SSI xác nhận bằng văn bản OHLC adjusted/raw semantics; quyền cache/lưu/research/redistribute; lịch sử delisted; quota; UAT; SLA/revisions.
- **Quy tắc sàn thị trường Việt Nam (hiệu lực từ 2026-2027):**
  - **HOSE:** Numerical bands, ticks, lots and detailed sessions are candidate values from earlier summaries, not verified from QĐ22 Appendix III; do not treat them as current rules or encode. Direct QĐ22 checks establish only Art.15(1) weekdays, Art.31(3) special-case categories, and Art.33 reference-price text; Appendix III remains pending. HOSE 2027 holiday labels were verified in notice 2356. HNX migration dates appear in official notice 60023655 search-indexed, not post-event verified.
  - **HNX:** Bands, ticks, lots and detailed sessions remain pending direct QĐ22 Appendix III verification; do not use candidate summary values.
  - **UPCOM:** QĐ23 partial review reports Art.12 printed p.8 weekday/session hours; Art.17 p.9 units and Art.22 p.12 odd-lot unit (see finance source note). Percentage bands, tick/reference rules, detailed restrictions and effective-date scope remain pending.
- **Phí, thuế, settlement (không encode trước khi effective scope is checked):**
  - QĐ1541 direct partial rows verified: HNX share service 0.027%, UPCoM 0.018%, selected HOSE covered warrants 0.018%; VSDC partial custody-related rows printed pp.4–6 include management 20m/member/year and inter-member/settlement transfer 0.3 VND/security/transfer/code capped 300,000 VND per transfer/code. Not a complete schedule; see `tai-lieu-tai-chinh-va-nguon-du-lieu.md`.
  - Current tax clauses remain pending direct verification. Broker commission depends on broker tariff; no universal “~0.15%” assumption.
  - Settlement: QĐ39 is a predecessor; current VSDC index lists QĐ54/QĐ-HĐTV (16/11/2026) under TT145. QĐ54 Art.7 cash-blocking cutoffs were visually checked, but cycle (Art.2(2)), netting/calendar details and ordinary customer stock-allocation availability remain pending direct clause verification. Cash cutoffs do not establish stock availability.
- Đọc trực tiếp phần còn thiếu của PDF VNX/VSDC theo clause/effective-date: QĐ22 Appendix III; QĐ23 band/tick/reference details; QĐ54 Article 2 cycle/stock allocation; QĐ1541 remaining service rows. Selected pages/articles of QĐ22/QĐ23/QĐ54/QĐ1541 and HOSE holiday notice have been viewed directly; see `tai-lieu-tai-chinh-va-nguon-du-lieu.md`. Tax-law PDFs still need direct clause/page verification.
- Kiểm nghiệm dữ liệu được cấp phép: duplicates, missing sessions, OHLC invariants, actions/refPrice reconciliation, timezone/revisions.
- Chưa audit dependency/SBOM/CI/install hooks của từng repo; chưa cài/chạy repo.

## D. Nguyên tắc hiệu chỉnh

- Không dùng “SSI API miễn phí” làm bằng chứng được dùng lại dữ liệu.
- Không suy rằng giá đã điều chỉnh chỉ vì historical endpoint tồn tại.
- Không lấy snapshot constituent hiện nay làm universe lịch sử.
- **Không tuyên bố mức phí/market rule còn hiện hành nếu chưa đọc văn bản gốc có hiệu lực:** QĐ1541/QĐ-BTC (29/04/2025) đã đọc trực tiếp một phần: HNX ordinary shares 0,027%, UPCoM shares 0,018%, một số HOSE covered warrants 0,018%; đây là exchange service prices, VAT included if any per Article 1, không phải retail broker commission. Tax rates/current-law clauses, toàn bộ biểu phí lưu ký VSDC (p.6+), exact HOSE equity row and effective regime transitions still need direct verification before encoding. Các partial row QĐ1541 đã đọc trực tiếp vẫn chỉ là partial, không phải full schedule.
- Không coi repo có license rõ là an toàn khỏi malware.

*Bản review trước ghi chi tiết hơn một số con số, nhưng đã rút lại các số luật/thị trường chưa đối chiếu trực tiếp nguồn gốc trong phiên này để tránh khẳng định quá mức.*
