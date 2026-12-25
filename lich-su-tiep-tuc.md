# Lịch sử và hướng dẫn tiếp tục — VN Quant Research

**Cập nhật gần nhất:** 24/12/2026 (phiên xây Paper Desk MVP + nhận kết quả các nhánh nghiên cứu)  
**Đồng bộ thư mục:** 25/12/2026 — dự án chuyển từ `opencode_workspace/vn-quant-research/` sang thư mục chat `chats/2026-12-25_1037_san-giao-dich/`; đã sửa đường dẫn `../research/` → `../../research/`; kiểm tra sha256 51/51 file khớp trước khi xoá thư mục cũ. 25 test vẫn pass sau khi chuyển.
**Trạng thái phiên hiện tại:** Paper Desk MVP đã dựng xong, 25 test pass, QA trình duyệt desktop/mobile không lỗi; đã promote mục mô phỏng sang `chuc-nang-hoan-thien.md` với giới hạn rõ (dữ liệu tổng hợp, quy tắc còn là giả định). Các nhánh nghiên cứu: QĐ22 Appendix III bị **BLOCKED** vì PDF scan không có text layer; QĐ54/QĐ1541 có thêm kết quả nhưng vẫn partial; QĐ23 và thuế chưa xác minh xong. Chưa có dữ liệu thị trường thật, chưa go-live.

## Phiên 24/12/2026 — Paper Desk MVP

**Đã làm:**
- Dựng app FastAPI + SQLite + giao diện thuần HTML/CSS/JS: watchlist 8 mã tổng hợp, nến ngày + KL + SMA 5/20, phiếu lệnh mua/bán, vị thế T+2, lệnh chờ khớp phiên sau, chỉ số hiệu suất, nhật ký, bot SMA, token sinh tồn.
- Quy tắc mô phỏng: vốn 10.000.000 ₫, lô 100, tick 10/50/100 ₫, biên ±7%, khớp giá mở cửa phiên sau + trượt 0,1%, phí 0,15%, thuế bán 0,1%, không đòn bẩy/bán khống. Tất cả ghi rõ là giả định chờ xác minh.
- Kiểm thử: 25 pytest pass; `node --check` pass; smoke HTTP; QA bằng Playwright (desktop 1440, mobile 390×844): đặt mua → sang phiên → khớp, P&L xanh, token 105, tooltip nến, chế độ bán, không lỗi console, không tràn ngang.
- Sửa lỗi UI: thiếu `id="sideToggle"` (nút MUA/BÁN không hoạt động), tooltip dùng `hidden` attribute trong khi CSS dùng class, viewBox cố định gây méo chữ, thang token meter sai, định dạng số kiểu Mỹ trong nhật ký, nút sang phiên vẫn bấm được khi token chết.
- Viết `README-paper-desk.md` (chạy, test, API, giới hạn); cập nhật `chuc-nang-hoan-thien.md`.

**Kết quả nhánh nghiên cứu trong phiên:**
- QĐ22 Appendix III: tải được PDF chính thức đầy đủ 48 trang nhưng là scan/ảnh, không có text layer; môi trường chỉ có OCR `eng`, không đọc được bảng số tiếng Việt → **BLOCKED**, 0 giá trị mới. File: `nghien-cuu-bo-sung/01-qd22-appendix-iii.md`.
- QĐ54/QĐ1541: thêm chu kỳ T+2/T+1 (Điều 2), mốc phân bổ 13:00/16:30, bảng phí QĐ1541 qua OCR + đối chiếu nguồn phụ; vẫn partial do PDF scan. File: `nghien-cuu-bo-sung/03-qd54-va-qd1541.md`.
- QĐ23/HNX: có file từ trước, chưa review sâu trong phiên này. File: `nghien-cuu-bo-sung/02-qd23-upcom-va-hnx-notice.md`.

**Blocker kỹ thuật đã xử lý:** Browse extension không truy cập được localhost trong container; đã dùng Playwright/Chromium headless cài trong container để QA giao diện thật và chụp ảnh.

**Chưa làm:** xác minh số liệu QĐ22/QĐ23/QĐ54/thuế; adapter dữ liệu có license; backtest trên dữ liệu thật; bất kỳ go-live gate nào.

**Kết phiên:** người dùng tắt máy; không có tiến trình nào cần chạy tiếp, toàn bộ mã và tài liệu đã lưu trong thư mục dự án.


## Mục tiêu

Tự nghiên cứu project **VN Quant Research + Paper Trading** cho cổ phiếu Việt Nam. Người dùng đã biết Computer Vision, LLM và từng làm model dự đoán giá cổ phiếu nhưng thấy dự đoán đơn thuần ít ứng dụng. Pipeline mong muốn:

```text
Dữ liệu được phép dùng → baseline/giả thuyết → backtest có chi phí và kiểm soát bias
→ paper portfolio → cảnh báo Telegram (chưa đặt lệnh thật)
```

Không cam kết lợi nhuận; ưu tiên tái lập, dữ liệu/giấy phép rõ và đánh giá sau chi phí/rủi ro.

## Yêu cầu và guardrails

- Tìm repo GitHub/Hugging Face/cộng đồng; forum/social chỉ dùng phát hiện ứng viên, kết luận kiểm bằng repo/docs chính thức.
- Chỉ shortlist repo có code license rõ; kiểm tra riêng license dữ liệu/model/API. Không có quyền dùng dữ liệu thì không dùng.
- License không chứng minh mã an toàn. Static review trước; không cài/chạy repo chưa qua gate; không gửi credentials hoặc dữ liệu riêng tư.
- Model free trước; khi cạn quota/lượt chuyển sang free model khác còn khả dụng; chỉ khi toàn bộ lựa chọn free cạn mới dùng API model trả phí. Không hiển thị/gửi keys. Không dùng model local cho web research.
- Web: webfetch/search thông thường trước để nhanh; chuyển sang OpenCode Browse nếu trang/PDF không đọc được hoặc cần tương tác/login. Nếu Browse offline, ghi rõ và giữ claim pending.
- LLM không tính PnL chuẩn, không tạo quyết định mua/bán hoặc kết nối broker.

## Quy tắc quản lý trạng thái

Trong `ke-hoach.md`: đang làm → đợi kiểm tra → chỉ khi pass mới xóa khỏi kế hoạch và ghi vào `chuc-nang-hoan-thien.md` kèm ngày/cách kiểm tra/bằng chứng. Nếu fail ghi lỗi, giữ lại ở kế hoạch. Hiện chưa có mục nào ở file hoàn thiện.

## File trong project folder

- `ke-hoach.md` — kế hoạch và trạng thái.
- `chuc-nang-hoan-thien.md` — chưa có phần nào được xác minh sử dụng xong.
- `repo-shortlist-static.md` — repo candidates và license tĩnh; chưa audit supply chain/run.
- `tai-lieu-tai-chinh-va-nguon-du-lieu.md` — finance/backtest, SSI, market/data notes; section 3 market rules còn pending.
- `nguon-hoc-thuat-backtest-methodology.md` — papers/methodology; pending verification.
- `review-checklist-vn-data-backtest.md` — risk checklist; pending.
- `market-rules-agent-unverified.md` — claim market rules + audit corrections/uncertainty; không phải implementation spec.
- `lich-su-tiep-tuc.md` — file này.

Ngoài project folder:
- `../../research/vn-market-data-research.md` — phần A SSI API/data rights, B market rules agent fill, C data gaps; cần đối chiếu và giữ provenance.
- `../../research/vn-market-data-research-progress.md` — progress file agent tạo.
- `../../research/ai-agent-quant-trading-vietnam.md` — nghiên cứu quant/SSI cũ, cần kiểm tra hiệu lực hiện hành.

## Repo research đã có (chưa chốt)

Candidates chính: `backtesting.py` (AGPL-3.0), `bt` (MIT), `vectorbt` (Apache-2.0 + Commons Clause), Qlib (MIT), Lean (Apache-2.0), cùng Zipline Reloaded, NautilusTrader, pysystemtrade, Backtrader, Jesse. Agents phụ nêu qf-lib, qstrader, quantjourney-bt, quool nhưng chưa audit sâu.

Shortlist suy nghĩ ban đầu: `backtesting.py` cho daily OHLCV nhưng AGPL; `bt` cho portfolio/rebalance; vectorbt cho sweep nhưng Commons Clause; Qlib chỉ khi quyết định làm ML. Sample data license riêng đa phần chưa xác minh. Chưa repo nào cài/chạy, chưa security/dependency audit sâu.

**HKUDS/Vibe-Trading:** static review commit `47e1b89` (24/12/2026). MIT, engine HOSE daily có test tick/lot/band/T+2, nhưng chỉ HOSE qua Yahoo, thiếu liquidity/ADV, cash settlement của tiền bán, full fee stack và quyền dữ liệu; generated code vẫn chạy trong môi trường network-capable. Kết luận: **reference-only**, không dùng làm engine chính, không live. Chi tiết: `nghien-cuu-bo-sung/08-vibe-trading-assessment.md`.

## SSI / market / data findings

- SSI official docs đã đọc: Terms, FAQ, Registration, Quick Start; Fast Connect terms §3/§4.1/§4.3 đã được reviewer trực tiếp đọc. API existence/docs không chứng minh license cho research/backtest; data-retention, internal research/contractor/aggregate boundaries chưa rõ. Chưa API-call, không có credentials.
- SSI Fast Connect Terms §3 được agent mở trực tiếp: API info chỉ dùng cho securities trading purposes của Client; cấm cung cấp cho bất kỳ bên thứ ba thông tin gốc/processed. §4.1 service term mặc định 1 năm không phải retention period; §4.3 SSI có thể discontinue. Retention và internal research/contractor/aggregate boundaries không rõ, nên xin SSI written clarification trước khi dùng data cho backtest.
- Data gaps: OHLC schema không có adjusted flag; corporateActions query hẹp/range ≤5 ngày và field ratio/date có thể rỗng; universe API không as-of; thiếu delisted/PIT list; intraday history giới hạn theo docs; revisions/timezone/SLA chưa rõ. Kết quả detailed ở `../../research/vn-market-data-research.md` và project files.
- Hai audit market-rules tìm thấy nhiều lỗi ở bản đầu: calendar Mon–Thu sai; HOSE special band được báo ±20% chứ không ±40%; HNX special ±30% chứ không ±40%; UPCoM ±40% trong trường hợp quy định; HNX có ATC/after-hours; settlement example phải tính thứ Sáu. Final agent summary dựa published legal-text HTML views/secondary copies, chưa mở tất cả signed PDFs gốc.
- **Đã resolve conflict HOSE holiday labels:** PDF chính thức notice 2356/TB-SGDHCM ngày 11/12/2026, bảng trang 2 xem bằng Browse: 27/07/2027 “Ngày Tổ quốc tri ân và Ngày Thương binh, liệt sĩ”; 24/11/2027 “Ngày Văn hóa Việt Nam”.
- Historical note: a prior agent had not yet read full original PDFs. Later direct partial checks are logged below: QĐ22 Arts.15/31/33; QĐ23 Arts.12/17/22; QĐ1541 selected rows; QĐ54 Art.7. QĐ39 is a historical predecessor, not current settlement rule. Numerical/remaining clauses listed below stay pending; HNX notice dates are official search-indexed, not Browse visually reopened in this pass.

## Tài chính / phương pháp

Có synthesis sơ bộ nguồn PBO/CSCV, Deflated Sharpe, data snooping, leakage, walk-forward/purging, costs/slippage, risk metrics trong `nguon-hoc-thuat-backtest-methodology.md`. Chưa agent chính review mọi con số/bản journal. Không dùng model accuracy/R² đơn thuần; đánh giá utility/net returns vs baseline, holdout, costs, drawdown, turnover, uncertainty.

## Trạng thái cuối chính xác

- HOSE notice 2356/TB-SGDHCM ngày 11/12/2026 đã được mở và đọc bằng Browse: trang 2 xác nhận holiday labels 27/07/2027 (“Ngày Tổ quốc tri ân và Ngày Thương binh, liệt sĩ”) và 24/11/2027 (“Ngày Văn hóa Việt Nam”).
- QĐ22 partial: Art.15(1) printed p.15 weekday; Art.31(3) p.24 special-case categories; Art.33(2)/(4) p.26 reference/ex-right text. Appendix III numeric bands/tick/lot/session values remain unverified; a new parallel agent also could not reach it.
- QĐ23 partial: Art.2 p.3 effective on signing (18/03/2026); Art.12 p.8 session weekdays/hours; Art.17 p.9 units and Art.22 p.12 odd-lot unit. Numeric percentage band and remaining clauses unverified; a new parallel agent could not locate them.
- QĐ54 partial: Art.2(2) tr.3 đọc qua OCR: giao dịch cổ phiếu/chứng chỉ quỹ/chứng quyền có bảo đảm thanh toán T+2, trái phiếu doanh nghiệp niêm yết T+1; phân bổ tiền + chứng khoán cho khách hàng chậm nhất 13:00 ngày thanh toán, báo VSDC chậm nhất 16:30 (Điều 12.2; Phụ lục 03 bước 7–8). Art.7 cash blocking cutoffs đã xem trước đó. Vẫn partial vì PDF scan/OCR, chưa đối chiếu bản gốc có text.
- QĐ1541 partial: Art.1/2 and selected exchange rows viewed; separate agent reports some VSDC service rows printed pp.4–6, but p.6 schedule incomplete. Not a complete custody fee schedule.
- Current tax clauses remain unverified directly from PDF pages; portal metadata/search-index is not clause verification.
- HNX transfer dates are in official notice 60023655 search-indexed; visual page confirmation/post-event migration verification not done.
- Repo audit sâu đã đọc LICENSE/package/workflows cho `bt` và `backtesting.py`; runtime dependency ranges chưa pin, advisory lookups 404/401/405/inconclusive, `bt` build Cython/native. Sandbox chỉ có thể xem xét sau khi chọn/kiểm tra versions và có môi trường disposable/network-restricted; hiện chưa xác nhận môi trường, chưa cài/chạy. Data rights vẫn pending.
- Methodology edits đã chỉnh PBO cutoff, t-stat scope, interval purging, settlement/cost separation, daily OHLC limits, study-specific claims, QĐ22 band pending labels, current QĐ54 cycle/availability caveat and removed hard-coded unverified lot assumptions. CPCV exact interpretation/certain citations still need source review.
- Đã tạo `huong-dan-thuc-hanh-paper-only.md`, nhưng đây là quy trình/guardrails, không phải verified implementation.
- Dependency/security static reviews: `bt` MIT, package uses unpinned `ffn>=1.1.2`, `pyprind>=2.11`, `tqdm>=4`, Cython/native wheel build; GH advisory 404/Dependabot 401/OSV query chưa xong. `backtesting.py` AGPL-3.0 §13, unpinned NumPy/Pandas/Bokeh; docs build chạy notebooks/network, tránh workflow đó. Cả hai chưa pass exact-version advisory + sandbox gate.
- Chưa API-call, chưa có licensed market data, chưa backtest trên dữ liệu thật. Paper portfolio hiện chỉ chạy trên dữ liệu tổng hợp trong Paper Desk MVP.
- Một tiến trình grep rộng toàn filesystem từng bị background báo cáo; `pgrep -af 'grep -rl ses_d5d048'` sau đó không trả tiến trình, exit 1 (không tìm thấy process). Không chạy lại grep toàn filesystem.
- Trong phiên này đã sửa PBO universal threshold trong methodology và sửa sai giả định ngày làm việc + thu hẹp kết luận UAT/sandbox tại `../../research/vn-market-data-research.md`. Chưa chỉnh hết các issue được review nêu.

## Để mai chạy tiếp (resume tomorrow)

### Pending verification (chưa đủ evidence trực tiếp)
- **QĐ22 Appendix III** (official `stream.vnx.vn` PDF): numeric bands/ticks/lots/sessions cho HOSE/HNX/UPCoM còn thiếu. Đã verify trực tiếp chỉ Art.15(1) p.15, Art.31(3) p.24, Art.33(2)/(4) p.26. Retry 24/12: tải đủ PDF 48 trang nhưng là scan không text layer; thiếu OCR tiếng Việt → **BLOCKED**, không suy đoán số.
- **QĐ23** (official `stream.vnx.vn` PDF): percentage price band và các điều khoản tick/reference còn thiếu. Đã verify trực tiếp Art.2 p.3, Art.12 p.8, Art.17 p.9, Art.22 p.12. Agent song song chưa lấy được numeric band.
- **QĐ1541** (official VNX/VSDC PDF): còn thiếu bảng/row VSDC custody/depository đầy đủ và các row chưa nhìn trực tiếp. Đã có Art.1/2 và một số row exchange; agent báo cáo partial VSDC rows printed pp.4-6 (management 20m/member/year; transfer 0.3 VND/security/transfer/code capped 300k/transfer/code; một số row 0.005%/0.02%) nhưng p.6 chưa đọc hết — giữ nhãn partial, chưa coi là full schedule.
- **QĐ54/TT145 settlement** (official `vsdc.vn` PDF): cần Art.2(2) cycle và clause về stock allocation/customer availability timing. Đã verify Art.7 cash blocking cutoffs (15:00/15:15/15:30/16:00 T+1 stages) — chỉ là cash cutoffs, không phải stock availability. QĐ39 chỉ là predecessor.
- **Tax clauses hiện hành**: cần đọc trực tiếp clause/page từ official PDFs (Law 109/2025/QH15, Decree 253/2026/NĐ-CP, Circular 87/2026/TT-BTC trên `vanban.chinhphu.vn`/`datafiles.chinhphu.vn`). Agent song song mở được PDF nhưng không trích được printed page/clause readable; vẫn pending.
- **HNX notice 60023655**: search-indexed official dates 23/12 last session, 24–25/12 pause, 28/12 planned first HOSE session; chưa mở visual/post-event confirmation.

### Pending non-verification work
- **Consistency/citations pass**: đã sửa một số stale labels; còn cần rà CPCV interpretation/formula claims, HLZ/McLean-Pontiff full-text/table claims, và mọi label `verified/pending/partial` cho nhất quán.
- **Supply-chain gate**: `bt`/`backtesting.py` vẫn conditional candidates only. Chưa có locked versions/SBOM/advisory pass, chưa xác nhận disposable network-restricted sandbox. Không cài/chạy.
- **Smoke test/backtest/paper run**: chưa làm. Cần licensed local dataset + rights rõ + sandbox gate pass.
- **SSI data rights**: unresolved; không gọi API/tải data.

### Cách chạy tiếp mai (gợi ý thứ tự)
1. Kiểm tra Browse status. Nếu connected, thử lại PDF checks song song trên official URLs allowed (`stream.vnx.vn`, `vsdc.vn`, `datafiles.chinhphu.vn`) và chỉ ghi giá trị nhìn thấy trực tiếp (printed page/article/table row).
2. Nếu PDF viewer vẫn không navigate/read được: ghi blocker cụ thể từng tài liệu; dùng fallback chỉ từ official HTML/text nguồn chính thức hoặc cần user hỗ trợ điều hướng trang; không suy đoán số liệu.
3. Rà consistency/citations cuối: thống nhất partial vs pending, bỏ/qualify claim chưa có primary evidence.
4. Cập nhật `ke-hoach.md`/docs với evidence/blocker; giữ unresolved items pending; không promote `chuc-nang-hoan-thien.md`.
5. Chỉ sau khi có rights + supply-chain gate + sandbox: mới cân nhắc smoke test với local licensed data.

**Các phần chưa làm xong:** mở PDF gốc và xác minh clause-level; final review dữ liệu/market rules; audit supply chain repo; chốt shortlist; hướng dẫn thực hành; mọi smoke test/backtest. Nêu rõ chưa xong khi dừng phiên.
