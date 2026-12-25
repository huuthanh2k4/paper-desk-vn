# Kế hoạch dự án VN Quant Research + Paper Trading

**Mục tiêu:** nghiên cứu repo, dữ liệu và kiến thức tài chính để xây quy trình research/backtest/paper-trading tái lập, phù hợp dần với thị trường Việt Nam. Không đặt mục tiêu lợi nhuận; không giao dịch thật.

**Nguyên tắc an toàn:** vòng đầu chỉ khảo sát tĩnh; không cài/chạy mã chưa kiểm tra, không gửi credentials hoặc dữ liệu cá nhân. Model free được ưu tiên; cạn quota thì chuyển sang free model khác, chỉ dùng API trả phí khi mọi lựa chọn free đã cạn. Webfetch/search thông thường trước, OpenCode Browse khi trang/PDF không đọc được hoặc cần tương tác. Repo không có license mã rõ hoặc dữ liệu không có quyền sử dụng sẽ bị loại khỏi shortlist dùng được. License không chứng minh mã an toàn.

## Đang làm
- [ ] (24/12/2026) Paper Desk MVP đã dựng xong và kiểm thử (25 test + QA trình duyệt; xem `chuc-nang-hoan-thien.md`). Còn lại: xác minh điều khoản chính thức để bỏ nhãn "giả định", thêm adapter dữ liệu có license, chạy paper dài hơn trước khi bàn go-live gate.
- [ ] (Đang chạy 24/12/2026) Chia các phần còn thiếu cho model free theo `phan-cong-free-models.md`; kết quả từng nhánh ghi vào `nghien-cuu-bo-sung/`, agent chính review rồi mới cập nhật tài liệu chính.
- [ ] (Tạm dừng đến phiên sau) Hoàn tất các phần chưa xác minh: QĐ22 Appendix III bands/ticks/lots/sessions; QĐ23 band/tick/reference; QĐ1541 remaining VSDC rows; QĐ54 Art.2 cycle and stock allocation; direct tax clauses. Selected articles/rows already viewed are recorded in source notes.
- [ ] (Tạm dừng đến phiên sau) Hoàn tất audit supply-chain trước sandbox: `bt`/`backtesting.py` static-review xong; deps unpinned và advisory inconclusive; chọn locked versions/SBOM và xác nhận disposable network-restricted sandbox trước khi chạy
- [ ] (Tạm dừng đến phiên sau) Agent chính rà consistency/citations; cần kiểm tra CPCV/full-text claims và thống nhất mọi label `verified/pending/partial`

## Chưa bắt đầu
- [ ] (Ghi nhận 25/12/2026 — **chỉ làm sau khi test 1 giờ tổng hợp xong và user đồng ý**) Giai đoạn dữ liệu thực tế: hiển thị biểu đồ/bảng giá **thị trường thật** (từ trang sàn chính thức hoặc API có quyền sử dụng), nhưng **mua/bán vẫn chỉ ghi vào sổ mô phỏng** (không broker, không tiền thật, không gửi lệnh thật). Cần: xác minh quyền dữ liệu/license + điều khoản sử dụng (SSI/nguồn khác còn pending), chọn nguồn (API/feed hay đọc trang), xử lý realtime/delayed, lịch nghỉ, giữ nhãn giả định cho quy tắc chưa xác minh; không tự đổi khi chưa có đồng ý của user.
- [ ] (Ghi nhận 25/12/2026, sau khi bàn giao) Huấn luyện model dự đoán giá/biến động từ lịch sử thị trường + thông tin thị trường + yếu tố ảnh hưởng (tin tức, vĩ mô, sự kiện); liên kết API cung cấp thông tin mới nhất để tránh quyết định trễ; chỉ dùng cho research/cảnh báo paper, không tự đặt lệnh thật. Cần: dữ liệu có license, pipeline đánh giá out-of-sample/walk-forward, kiểm soát leakage/lookahead, benchmark rõ.
- [ ] Chốt shortlist 2–3 repo với code/data license và cách dùng rõ; `bt`/`backtesting.py` conditional candidates, chưa phê duyệt, data rights và security checks còn pending
- [ ] Kiểm tra smoke test trong sandbox sau khi advisory/dependency gate đạt và sandbox boundary được xác nhận; không broker/live

## Đợi kiểm tra
- [ ] (25/12/2026) Mô phỏng 1 tuần (5 phiên) — 500 kịch bản synthetic (seed 1..500), bot SMA 5/20 HPG: tuần 5 phiên trung bình −0,01% (25,9% tuần lỗ / 22,1% tuần lãi / 52% không đổi), toàn kỳ 269 phiên trung bình −0,33% (54,0% lỗ) vs mua-nắm-giữ +4,66% (58,6% lãi); bot thắng mua-giữ 36,0% kịch bản. Kết quả: `ket-qua-test-1-tuan.md`, script `scripts/week_test.py`.
- [ ] (25/12/2026) Test web Paper Desk full 269 phiên (chạy tăng tốc, bot SMA 5/20 trên HPG, DB test riêng `data/paper_1h_test.db`) — **đợi kiểm tra**: 269/269 phiên trong 31,6 giây, 0 lỗi HTTP; NAV 9.796.878 ₫ (−2,03%), 7 lệnh khớp (3 bán: 2 lỗ 1 lãi), token 60, xếp hạng D; kết quả ở `ket-qua-test-1h.md` + `data/paper_1h_result.json`.
- [ ] (25/12/2026) Cấu hình LLM OpenAI-compatible cho Paper Desk (bàn giao) — **đợi kiểm tra** với key thật do user tự cấu hình. Đã thêm: `app/llm.py`, `GET /api/config` (không lộ secret), `POST /api/llm/chat` (OpenAI-compatible `/chat/completions`), `config.example.env`, README hướng dẫn. Test tự động: 28 passed (có test config/chat khi chưa cấu hình). Chưa test gọi API thật (cần key/base_url/model do user cung cấp).
- [ ] SSI data-rights clarification — đợi kiểm tra (`nghien-cuu-bo-sung/05-ssi-data-rights.md`); đã đọc Terms EN/VI, xác định §3 chặn research/backtest/derived/share; có draft thư xin xác nhận; chưa gửi, chưa có trả lời.
- [ ] Consistency audit — đợi kiểm tra (`nghien-cuu-bo-sung/07-consistency-audit.md`); đã tìm 7 lỗi P0, đã thêm banner cảnh báo và sửa một số QĐ39 → QĐ54; còn phải dọn số liệu gốc trong `../../research/vn-market-data-research.md`.
- [ ] Tạo thư mục dự án và hai file theo dõi — đợi kiểm tra (đã tồn tại; chưa verify quy trình promote bằng smoke test)
- [ ] Báo cáo static repo shortlist — đợi kiểm tra (`repo-shortlist-static.md`); `bt`/`backtesting.py` đã review LICENSE/package/workflows; deps unpinned, advisory lookup inconclusive, data rights chưa rõ, sandbox chưa xác nhận; chưa repo nào chạy
- [ ] Đánh giá HKUDS/Vibe-Trading — đợi kiểm tra (`nghien-cuu-bo-sung/08-vibe-trading-assessment.md`); static review commit `47e1b89`; MIT; chỉ HOSE daily qua Yahoo; data rights, liquidity, cash settlement, full fees và security còn chặn; kết luận reference-only, không live
- [ ] Chỉnh phương pháp theo review: đã sửa PBO cutoff, giới hạn t-stat, purging và settlement/cost; đã qualify claims HLZ/McLean-Pontiff/Sharpe-lookahead và market rules pending; cần soát toàn văn, citations và verify số liệu gốc trước khi coi xong
- [ ] Tổng hợp SSI/data/market rules — đợi kiểm tra (`tai-lieu-tai-chinh-va-nguon-du-lieu.md`, `../../research/vn-market-data-research.md`); SSI rights/research/derived use unresolved; HOSE holiday labels verified; QĐ22 Appendix III **BLOCKED** (PDF scan 48 trang không có text layer, thiếu OCR tiếng Việt — `nghien-cuu-bo-sung/01-qd22-appendix-iii.md`), QĐ23 band/tick/reference, QĐ1541 remaining VSDC fee rows, QĐ54 Art.2/stock allocation và direct tax clauses vẫn pending; selected articles/fees are partial-only as listed in source note. Do not call API/download or encode pending rules.
- [ ] Research học thuật backtest — đợi kiểm tra (`nguon-hoc-thuat-backtest-methodology.md`); reviewer đã yêu cầu bỏ/qualify study-specific thresholds và CPCV formula, chưa kiểm tra trực tiếp toàn văn mọi paper
- [ ] Checklist reviewer độc lập — đợi kiểm tra (`review-checklist-vn-data-backtest.md`); market rules, fees/tax và settlement vẫn pending, không phải spec thực thi
- [ ] Hướng dẫn paper-only — đợi kiểm tra (`huong-dan-thuc-hanh-paper-only.md`); đọc đối chiếu consistency, quyền dữ liệu và fail-closed gates, chưa thử workflow với dữ liệu/code
- [ ] Lịch sử tiếp tục — đợi kiểm tra (`lich-su-tiep-tuc.md`); cập nhật evidence mới nhất và ghi các gate còn chặn

## Trạng thái và chuyển mục
1. Khi bắt đầu: ghi trong **Đang làm**.
2. Xong nội dung nhưng chưa verify: ghi **Đợi kiểm tra**.
3. Nếu fail: giữ trong kế hoạch, ghi lý do và chuyển lại **Đang làm**.
4. Chỉ sau kiểm tra đạt, xóa khỏi kế hoạch và ghi vào `chuc-nang-hoan-thien.md` kèm ngày, cách kiểm tra, bằng chứng.

## Tiêu chí lọc
- Không license rõ: loại khỏi shortlist dùng.
- Data/API/model rights chưa rõ: không dùng; ghi rõ chưa xác minh.
- Kiểm tra tĩnh dependency, binary, install hooks, remote execution và secrets/network access trước mọi lần chạy.
- Nêu riêng AGPL/GPL/Commons Clause/custom terms.
- Model local không dùng cho web research theo yêu cầu người dùng; không dùng LLM để tính PnL hoặc quyết định giao dịch.
