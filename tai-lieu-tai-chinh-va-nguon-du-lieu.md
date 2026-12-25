# Tài liệu tài chính, thị trường Việt Nam và dữ liệu — nghiên cứu ban đầu

**Trạng thái:** ĐỢI KIỂM TRA. Tổng hợp tĩnh nguồn chính thức/primary ngày 23/12/2026; chưa kiểm thử API, chưa lấy dữ liệu, chưa chạy backtest. Không phải khuyến nghị đầu tư.

## 1. Nguyên tắc: dự đoán không đồng nghĩa chiến lược có ích

Một model dự báo giá/return chỉ là một bước trong pipeline. Cần chứng minh tín hiệu có giá trị sau khi chuyển thành vị thế/lệnh, sau phí, trượt giá, độ trễ, giới hạn thanh khoản và ràng buộc thị trường; so với baseline đơn giản; giữ test set cuối chưa dùng trong lựa chọn. Không chọn model chỉ vì accuracy/R² hoặc lợi nhuận backtest đẹp.

### Tài liệu nền tảng nên đọc

- Bailey, Borwein, López de Prado & Zhu, **The Probability of Backtest Overfitting** — dùng CSCV để lượng hóa xác suất chọn nhầm chiến lược do thử nhiều cấu hình: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253
- Bailey & López de Prado, **The Deflated Sharpe Ratio** — điều chỉnh selection bias, multiple trials và phân phối không chuẩn: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551 ; bản tác giả: https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
- Lo & MacKinlay, **Data-Snooping Biases in Tests of Financial Asset Pricing Models** — bản MIT author-hosted: https://dspace.mit.edu/bitstream/handle/1721.1/2249/SWP-3020-20741465.pdf?sequence=1
- Sullivan, Timmermann & White, **Data-Snooping, Technical Trading Rule Performance, and the Bootstrap**: DOI https://doi.org/10.1111/0022-1082.00163 ; SSRN record https://papers.ssrn.com/sol3/papers.cfm?abstract_id=160330
- Marcos López de Prado, *Advances in Financial Machine Learning* (Wiley). Đây là sách có bản quyền; dùng thư viện/mua bản hợp pháp. Nội dung purging/embargo nên được trích từ bản sách hoặc nguồn tác giả, không lấy bản upload không rõ quyền.

### Chuyển tài liệu thành checklist kỹ thuật

1. Ghi lại mọi lần thử (feature, tham số, universe, period, metric); không chỉ lưu best run.
2. Tách train/validation/test theo thời gian; khóa holdout trước khi nghiên cứu.
3. Signal cuối ngày chỉ được khớp ở thời điểm khả thi tiếp theo, không mặc định biết close rồi vẫn khớp đúng close.
4. Fit scaler/feature transform chỉ trên dữ liệu huấn luyện tại thời điểm tương ứng.
5. Tính phí, thuế, spread, slippage, delay, no/partial-fill và liquidity; chạy sensitivity khi chi phí cao hơn.
6. Xử lý survivorship/corporate actions/delistings và point-in-time universe; nếu nguồn không hỗ trợ thì ghi rõ giới hạn, không lấp bằng giả định im lặng.
7. Báo benchmark, drawdown, turnover, tail risk, số giao dịch, hiệu quả theo giai đoạn và uncertainty; không chỉ Sharpe/total return.
8. Kiểm tra bằng test: xáo trộn dữ liệu tương lai không đổi output quá khứ; dịch feature để bắt same-bar/look-ahead; chạy lại cùng snapshot/seed cho kết quả tái lập.

## 2. SSI FastConnect — nguồn chính thức nhưng docs có điểm cần xác nhận

Nguồn chính thức đã đọc:

- Terms & environments: https://developers.ssi.com.vn/en/docs/getting-started/terms-and-environments
  - Trang nói cần tài khoản SSI đang hoạt động, đăng ký FastConnect và đồng ý Terms; có production; UAT dùng dữ liệu mô phỏng và chi tiết sẽ công bố khi sẵn sàng cho customer trials.
  - Cũng ghi OHLCV ngày từ ngày giao dịch đầu tiên; intraday tối đa 1 năm; link CSV tải xuống hết hạn sau 30 phút.
- Quick Start: https://developers.ssi.com.vn/en/docs/getting-started/first-api-call
  - Có endpoint token, API `securitiesSummary`, `ohlc`; ví dụ OHLC timeframe ngày và intraday.
  - Nêu token không có OTP chỉ có quyền Market Data; muốn trade phải truyền OTP.
- FAQ: https://developers.ssi.com.vn/en/docs/faq/service-overview
  - Nói service FastConnect không thu phí hiện tại; UAT và Production key tách nhau; UAT cần đăng ký/kích hoạt riêng.
- Registration: https://developers.ssi.com.vn/en/docs/getting-started/registration
  - Lại hướng người dùng đến chi nhánh/hotline để đăng ký và nói email kích hoạt 2–4 giờ làm việc.

**Mâu thuẫn/điểm chưa rõ:** FAQ mô tả luồng đăng ký online, trong khi trang Registration nói liên hệ chi nhánh/hotline; Terms nói UAT chưa sẵn sàng cho customer trials, FAQ nói đăng ký UAT nhưng SSI sẽ thông báo khi sẵn sàng. Vì thế không khẳng định một cá nhân hiện có thể dùng UAT hoặc được cấp Trading access. Trước khi thiết kế dựa vào SSI, hỏi SSI bằng văn bản về tài khoản cá nhân, quyền UAT, quota, market-data historical/redistribution, phí/điều khoản, security scope và chức năng trading.

**Bổ sung 24/12/2026:** đọc đối chiếu Terms EN/VI thấy §3 bản EN cấm cung cấp “API information to anyone” (rộng), còn bản VI ở bullet tương ứng chỉ cấm cung cấp “thông tin xác thực (khóa bí mật) API” (hẹp hơn). Cần SSI xác nhận bản nào chi phối và phạm vi “API information”. Draft thư xin xác nhận VN+EN nằm trong `nghien-cuu-bo-sung/05-ssi-data-rights.md`; chưa gửi. Kết luận chặn cứng vẫn giữ: §3 giới hạn mục đích giao dịch của Client và cấm cung cấp bên thứ ba dữ liệu gốc/đã xử lý → research/backtest/cache/derived/share chưa được phép cho tới khi có written confirmation.

**An toàn:** không đưa key/secret/OTP vào repo, LLM, Telegram hay notebook; không gọi endpoint order; prototype trước dùng CSV local và adapter paper giả lập. SSI ghi lệnh qua API production là lệnh thật tác động trực tiếp tài khoản.

## 3. Thị trường Việt Nam — quy tắc cần version hóa theo ngày hiệu lực

> Các con số bên dưới là claims sơ bộ/agent-reported; không dùng làm implementation spec cho tới khi signed primary document, clause và effective date được agent chính đối chiếu. Ngoại lệ đã verified riêng: tên hai holiday labels HOSE 2027 trong notice 2356/TB-SGDHCM.

> **Trạng thái: ĐỢI KIỂM TRA.** Agent market-rules từng đưa sai một số thông tin (weekday, bands, reference-price/corporate actions, HNX sessions, settlement example và nguồn secondary như primary). Agent chính đã trực tiếp kiểm tra một số trang của QĐ22 và QĐ54; các phần chưa đọc hết hoặc chỉ search-indexed vẫn được đánh dấu pending. Các thông tin này không phải implementation spec.

### 3.1 Nguồn quy chế và effective dates

- VNX QĐ 22/QĐ-HĐTV (16/03/2026): official signed PDF https://stream.vnx.vn/VNX//Legal/2026031816145088VNX.Quy-che-niem-yet_QD22.pdf . Direct Browse visual checks: printed p.15, Art.15(1) states listed-securities trading Monday–Friday except Labour Code holidays; printed p.24, Art.31(3)(a)–(đ) lists first trading day, resumption after ≥25 sessions, treasury-share dividend/reward, cash-dividend value ≥ previous close, and demerger-return cases, while sending actual bands to Appendix III; printed p.26, Art.33(2) reference price is prior trading-day close, and Art.33(4) describes ex-right reference adjustment/cases. These visible pages do not establish numerical bands/session timetable/tick-lot table/effective clause; keep those pending until Appendix III and relevant articles are read.
- VNX QĐ23/QĐ-HĐTV dated 18/03/2026 is the UPCoM registration/management regulation; details directly checked in the official PDF are listed below. The price-band percentage and remaining Appendix details are pending.
- VSDC QĐ39/QĐ-HĐTV 2025 là predecessor lịch sử; VSDC index lists QĐ54/QĐ-HĐTV (16/11/2026) as current effective clearing/settlement regulation. Do not use QĐ39 for current rules without a transitional clause.
- VNX QĐ23/QĐ-HĐTV dated 18/03/2026: official HNX/VNX indexes list the decision and signing-date effectiveness (Decision Art.2). A direct Browse review of the official 35-page PDF reported printed p.8, Art.12: Monday–Friday except statutory holidays, continuous matching and negotiated trading 09:00–11:30 and 13:00–15:00; printed p.9, Art.17: continuous board unit 100 shares, negotiated unit 1 share; printed p.12, Art.22: odd-lot unit 1 share. The numeric price-band percentage was not visible/verified in the inspected pages and remains pending. Official indexes: https://hnx.vn/van-ban-phap-ly.html and https://www.vnx.vn/vi/van-ban-phap-ly/4 .
- Market mechanics, fees, tax, calendars thay đổi theo mốc hiệu lực. Không dùng thông số 2026 ngược cho toàn lịch sử.

### 3.2 Ngày giao dịch và giờ phiên

- Ngày giao dịch thông thường là **Thứ Hai–Thứ Sáu**, trừ ngày nghỉ theo lịch chính thức; không phải Thứ Hai–Thứ Năm. HOSE PDF thời gian giao dịch: https://staticfile.hsx.vn/Uploads/UploadDocuments/2372196/2.Thoi%20gian%20giao%20dich.pdf .
- HOSE: ATO 09:00–09:15; liên tục I 09:15–11:30; nghỉ 11:30–13:00; liên tục II 13:00–14:30; ATC 14:30–14:45; thỏa thuận theo phiên 09:00–11:30 và 13:00–15:00. Các times này đến từ source summary/PDF session info and require agent-principal clause-level verification before encoding; QĐ22 Appendix III remains unread.
- HNX: specific session segmentation including ATC/after-hours remains pending direct QĐ22 Appendix III verification. Do not use unverified session claims.
- UPCoM: QĐ23 Art.12 (printed p.8) visually reported by free agent as continuous matching + negotiated 09:00–11:30 and 13:00–15:00, Monday–Friday except statutory holidays; reported QĐ23 Art.17 p.9 unit 100 shares continuous / 1 share negotiated and Art.22 p.12 odd lot unit 1 share. Exact numeric band and full order restrictions remain pending.
- Lịch nghỉ 2027 official HOSE PDF: https://staticfile.hsx.vn/Uploads/UploadDocuments/2520608/20261211%20-%20HOSE%20-%20Thong%20bao%20thi%20truong%20ve%20lich%20nghi%20giao%20dich%20nam%202027.pdf ; thông báo ID 2520608, ký 14/12/2026 (trang đăng 11/12). Tết Âm lịch nghỉ 5 ngày giao dịch 04–10/02; Quốc khánh nghỉ 2 ngày 02–03/09. Không nhầm link lịch 2027 với ID 2422804 (lịch 2026).
- Chuyển cổ phiếu **niêm yết HNX** sang HOSE: ngày cuối HNX 23/12/2026, tạm ngừng 24–25/12, ngày đầu HOSE 28/12/2026; ngày đầu chỉ lô chẵn theo thông báo HOSE: https://www.hsx.vn/vi/tin-tuc/hose-cac-quy-dinh-giao-dich-doi-voi-cac-co-phieu-chuyen-san-tu-hnx-sang-hose/2520516 . Không áp sang UPCoM.

### 3.3 Lô, bước giá và biên độ — chỉ là tóm tắt chờ đọc PDF gốc

| Venue theo QĐ 2026 | Tóm tắt audit | Điểm phải giữ trong code/spec |
|---|---|---|
| HOSE | Claims audit về lô/tick/bands chưa đối chiếu Phụ lục III QĐ22 trực tiếp; numerical values pending. Trực tiếp xác nhận QĐ22 Art.31(3) liệt kê special-case categories ở trên, nhưng mức biên độ dẫn sang Appendix III. | Không hard-code tick/lot/bands or rounding until Appendix III and effective scope are visually/source verified. |
| HNX niêm yết | Bands, ticks, lots và session details chưa xác minh trực tiếp từ QĐ22 Appendix III; các giá trị từ audit cũ không dùng làm spec. | Chỉ dùng sau khi Appendix III và effective scope được đọc trực tiếp. |
| UPCoM | QĐ23 Art.12/17/22 direct Browse agent report xác nhận weekdays, trading sessions và unit sizes như mục 3.2; price-band percentage, ticks and reference-price edge cases remain unverified. | Không encode numeric bands or tick until corresponding clauses/appendix are directly checked. |

**Nguồn tạm:** QĐ 22 primary index https://www.hsx.vn/vi/van-ban-phap-quy/quy-che ; HOSE trading-time PDF ở trên. QĐ 23 gốc và quy tắc làm tròn/ngoại lệ chi tiết cần tải trực tiếp từ VNX/HNX. Audit agents nêu QĐ 22 Điều 15/31–33, Phụ lục III.1–2; QĐ 23 Điều 12/15/17–22/28, nhưng tôi chưa mở full text để xác minh từng câu.

### 3.4 Phí, thuế, settlement — không hard-code trước khi xác minh bản gốc

- QĐ1541/QĐ-BTC official PDF: https://stream.vnx.vn/VNX//Legal/20250913170108484QD1541.QD.BTC.29042025.full.pdf . Direct Browse visual check: cover p.1 confirms 1541/QĐ-BTC dated 29/04/2025; printed p.2 Article 1 says annex prices apply to VNX, subsidiaries and VSDC and include VAT if any; Article 2 effective from signing. Exchange-price rows directly seen: HNX ordinary shares 0.027%, UPCoM shares 0.018%, selected HOSE covered warrants 0.018% of transaction value. A separate Browse review of the official VSDC PDF reports printed pp.4–6 custody-related rows: custody-member management 20m VND/member/year; inter-member investor-account transfer and transfer for settlement 0.3 VND/security/transfer/security code capped 300,000 VND per transfer/code; other corporate-action/collateral transfer fees include 0.005% and 0.02% rows. The VSDC p.6 schedule was only partially visible; these are partial rows, not a full schedule transcription. They are service charges, not retail brokerage/PIT.
- Phí môi giới: theo biểu phí CTCK thực tế; TT 128/2018/TT-BTC đặt trần 0,5% theo bản SSC https://www.ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&RevisionSelectionMethod=LatestReleased&dDocName=APPSSCGOVVN1620154019 . Không dùng “0,15% thường” làm hằng số nếu không có biểu phí cụ thể.
- Cổng Chính phủ xác nhận Luật 109/2025/QH15 có hiệu lực 01/07/2026, PDF chính thức: https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/01/luat109-2025.pdf . Agent tax review tìm được **search-indexed** consolidated text: Luật Điều 13(2), printed p.11, 0,1% × transfer price per securities transfer; portal listing Decree 253/2026/NĐ-CP and Circular 87/2026/TT-BTC confirms both effective 01/07/2026. Decree 253 indexed text points to Điều 9(2)–(3), 52(4), 55(1)–(2) on stock dividends/withholding, but attached original PDFs were not directly read and page/exact wording remains pending. Do not mark these tax mechanics as fully clause-verified yet.
- Không giả định mệnh giá 10.000đ cho mọi mã; treatment cổ phiếu cổ tức/cash dividends cần đọc trực tiếp Luật 109/NĐ253/TT87 PDF clauses trước khi dùng.
- Settlement: QĐ 39 là văn bản cũ; VSDC hiện liệt kê QĐ 54/QĐ-HĐTV ngày 16/11/2026 là quy chế bù trừ/thanh toán có hiệu lực dưới TT145/2026: PDF https://vsdc.vn/vi/lef/3253/5967/54QD-HDTV.pdf . Direct Browse visual check: PDF p.3 cover says issued with QĐ54 dated 16/11/2026; p.3 Article 1 scope includes listed shares, fund certificates, covered warrants and listed corporate bonds; p.4 begins Chapter II. PDF p.8 Article 7(1) says for equities/fund certificates/covered warrants VSDC sends provisional payment obligations by 15:00 T+1; p.8 Article 7(2.1)(a) says custody bank / broker confirms cash by 15:00 T+1; p.9 Article 7(2.1)(b)-(d) shows 15:15 and 15:30 T+1 follow-up/blocking steps, VSDC 16:00 action for cash deficiency under TT145 Art.24. These are **cash obligation/blocking cutoffs, not customer security-allocation time**. Search-indexed QĐ54 Article 2(2) reports T+2 shares/fund certificates/warrants, T+1 listed corporate bonds, but exact Article 2 page was not visually checked; settlement cycle/availability remain pending for implementation. Do not reuse old QĐ39 13:00 allocation claim.

### 3.5 Kết quả audit bổ sung và các điều kiện còn mở

Một lượt audit độc lập khác báo đã đối chiếu nội dung quy chế 2026 và phát hiện/sửa một số lỗi sau. **Phần này vẫn chờ agent chính xác minh PDF gốc**: kết quả audit tự ghi rằng PDF ký số của QĐ 22/QĐ 23/QĐ 1541 và QĐ 39 chưa mở được toàn văn trong lượt đó; một số chi tiết dựa bản sao lưu pháp lý hoặc trang tóm tắt.

- HOSE holiday labels 2027 đã xác nhận từ official notice 2356/TB-SGDHCM (xem `market-rules-agent-unverified.md`). HNX QĐ22 PDF đã mở bằng Browse nhưng chưa đọc được đúng clauses về sessions; HNX ATC/after-hours từ audit vẫn pending và không dùng làm engine rule.
- Theo audit, QĐ 22/QĐ-HĐTV 2026: HOSE thường ±7%, trường hợp đặc biệt ±20%; HNX thường ±10%, trường hợp đặc biệt ±30%. UPCoM theo QĐ 23 thường ±15%, các trường hợp được liệt kê ±40%. Đây là **giá trị ứng viên**, chưa đưa vào engine.
- Ex-rights criterion: audit nói HOSE/HNX dùng ngưỡng cổ tức tiền theo giá đóng cửa liền trước; UPCoM dùng VWAP theo điều khoản riêng. Không suy rộng giữa các sàn.
- HOSE lịch nghỉ 2027 PDF chính thức (TB 2356/TB-SGDHCM): https://staticfile.hsx.vn/Uploads/UploadDocuments/2520608/20261211%20-%20HOSE%20-%20Thong%20bao%20thi%20truong%20ve%20lich%20nghi%20giao%20dich%20nam%202027.pdf ; ngày ký ghi 14/12/2026, trang được đăng 11/12/2026 nên cần giữ đúng ngày tài liệu/đăng riêng. PDF ghi lịch nghỉ, không phải lịch mọi ngày giao dịch.
- Phí sàn QĐ 1541 và thuế Luật 109/NĐ 253 phải version theo ngày hiệu lực. Mức brokerage 0.15% không được coi là “thường” nếu không có biểu phí CTCK cụ thể. Fee sàn/CTCK/VAT không được cộng trùng.
- Các ví dụ settlement/cutoffs dựa QĐ39 cũ không dùng cho current regime. QĐ54 Art.7 cutoffs xác nhận cash obligation/blocking; ordinary customer stock-allocation availability vẫn chưa được đọc/xác minh.
- HNX/VNX official notice “Sắp xếp lại thị trường...” (notice 60023655) gives last session for all HNX-listed shares 23/12/2026, pause 24–25/12, and first HOSE session 28/12/2026: https://hnx.vn/chi-tiet-tin-60023655-0.html . Search-indexed notice wording states the 28/12 date; use as published official notice evidence, but this is still not after-the-fact proof that migration completed as scheduled.

### 3.6 Quy tắc chặn

1. Không dùng `±40%` cho HOSE/HNX theo audit QĐ 22/2026; chỉ xem là ứng viên UPCoM theo QĐ 23, vẫn cần mở PDF gốc.
2. Không áp VWAP ex-rights HOSE/HNX; xác minh chính xác theo quy chế từng venue.
3. Calendar Mon–Fri trừ holiday, dùng lịch official theo năm; xử lý ngày làm bù theo thông báo sàn/VSDC.
4. Không dùng fee brokerage `0.15%` như hằng số phổ biến; dùng schedule CTCK cụ thể, version theo ngày.
5. Không đưa số vào engine trước khi mở văn bản primary, trích đúng điều/Phụ lục và tạo test case.
6. Các bản sao pháp lý/website CTCK chỉ là fallback secondary, phải gắn nhãn rõ và không gọi là primary.

## 4. Nguồn dữ liệu: quyền dùng dữ liệu tách biệt khỏi quyền dùng code

### SSI

Có docs API chính thức và tài liệu mô tả OHLCV/history. Tuy nhiên điều khoản market data có thể khác giữa hiển thị cá nhân, lưu trữ, tái phân phối, tạo tín hiệu và sử dụng thương mại. Không suy ra quyền sử dụng lại từ việc endpoint trả dữ liệu.

### Vnstock

- Repo: https://github.com/thinh-vu/vnstock
- License file: https://github.com/thinh-vu/vnstock/blob/main/LICENSE.md
- README: https://github.com/thinh-vu/vnstock/tree/main

Repo công bố license riêng/custom tập trung vào use cá nhân/phi thương mại; không phải OSI open-source theo mô tả hiện tại. README cũng nói code license không cấp quyền cho dữ liệu bên thứ ba và người dùng phải tuân điều khoản nguồn dữ liệu. Do yêu cầu an toàn/giấy phép rõ, **không đưa Vnstock vào shortlist dùng** trừ khi người dùng đọc/chấp nhận license cụ thể và xác minh quyền của từng provider. Wrapper không làm dữ liệu underlying thành open data.

### CSV/nguồn giá khác

Không chọn nguồn chỉ vì có thể tải dễ. Trước khi dùng cần lưu: URL/provider, timestamp tải, license/terms, quyền lưu lịch sử và tái phân phối, điều chỉnh cổ tức/chia tách, mã bị delist, lịch/timestamp, trường OHLCV, missing/duplicate, timezone, revision policy và checksum. Nếu không xác định được quyền thì loại.

## 5. Local model trong quy trình

Local LLM phù hợp để giải thích paper/docs, tóm tắt README, tạo checklist hoặc đề xuất test; không dùng cho số học PnL chuẩn, backtest quy mô lớn, luồng dữ liệu real-time hay quyết định mua/bán. Tính toán phải do Python/engine và test xác định thực hiện.

Subagent `local-coder` đã tham gia reviewer độc lập; kết luận của agent về Polars, Parquet và workflow được xem là gợi ý, không phải bằng chứng nguồn. Các nguồn local runtime cần audit riêng: Ollama https://github.com/ollama/ollama và llama.cpp https://github.com/ggml-org/llama.cpp. Lượt này chưa xác minh model/quantization cụ thể, RAM/VRAM hay môi trường Ollama Colab đang kết nối; không khẳng định subagent suy luận cục bộ nếu chưa kiểm tra đường chạy.

## 6. Trạng thái xác minh và việc còn thiếu

- Đã đọc trang SSI Terms, FAQ, Registration, Quick Start: xác minh nội dung trang, nhưng chưa entitlement/API call. Fast Connect Terms §3/§4.1/§4.3 được reviewer đọc trực tiếp; data retention và internal research/derived-use boundaries vẫn unclear, cần SSI written clarification.
- HOSE notice 2356/TB-SGDHCM lịch nghỉ 2027 đã được đọc trực tiếp qua OpenCode Browse; xác nhận tên ngày 27/07 và 24/11. Các rule PDFs khác chưa clause-verified.
- Chưa có dữ liệu OHLCV tải/được license và chưa test quality.
- Chưa audit sâu dependency tree, lockfiles, install hooks, releases/artifact signatures của từng repo.
- Chưa cài/chạy repo nào; mọi lệnh setup trong các báo cáo là lệnh docs, chưa thực thi.

## 7. Nguồn repo chính cần đối chiếu tiếp

- `backtesting.py` AGPL-3.0: https://github.com/kernc/backtesting.py/blob/master/LICENSE.md
- `bt` MIT: https://github.com/pmorissette/bt/blob/master/LICENSE
- `vectorbt` Apache-2.0 + Commons Clause: https://github.com/polakowo/vectorbt/blob/master/LICENSE.md
- `Qlib` MIT: https://github.com/microsoft/qlib/blob/main/LICENSE
- `Lean` Apache-2.0: https://github.com/QuantConnect/Lean/blob/master/LICENSE

Không tự nhận định repo an toàn chỉ dựa GitHub/Stars/LICENSE. Vòng sau phải audit static code/deps và chạy trong sandbox mới được gọi là smoke-tested.
