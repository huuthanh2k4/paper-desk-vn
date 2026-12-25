# PROJECT — VN Quant Research + Paper Trading

> Bộ nhớ dự án của chat `2026-12-25_1037_san-giao-dich`. Ngày đồng bộ: 2026-12-25.
> Dự án trước đó nằm ở `opencode_workspace/vn-quant-research/` (không nằm trong lịch sử chat). Toàn bộ 51 file đã được chuyển vào thư mục chat này, kiểm tra sha256 khớp 51/51 rồi mới xoá thư mục cũ.

## 1. Mục tiêu
Nghiên cứu repo, dữ liệu và kiến thức tài chính để xây quy trình research/backtest/paper-trading tái lập, phù hợp dần thị trường Việt Nam. **Không cam kết lợi nhuận, không giao dịch thật, không kết nối broker.**

Pipeline mong muốn:
`Dữ liệu được phép dùng → baseline/giả thuyết → backtest có chi phí + kiểm soát bias → paper portfolio → cảnh báo Telegram (chưa đặt lệnh thật)`

## 2. Trạng thái hiện tại (từ `lich-su-tiep-tuc.md` + `ke-hoach.md`)
- **Paper Desk MVP đã xong và kiểm thử**: FastAPI + SQLite + HTML/CSS/JS thuần; watchlist 8 mã tổng hợp, nến ngày + KL + SMA 5/20, phiếu mua/bán, T+2, lệnh chờ khớp phiên sau, chỉ số hiệu suất, nhật ký, bot SMA, token sinh tồn.
- Kiểm thử đã chạy lại sau khi chuyển thư mục: `python3 -m pytest -q tests` → **25 passed**; `node --check web/app.js` → pass. (Playwright QA đã chạy trong phiên 24/12, xem `chuc-nang-hoan-thien.md`.)
- Dữ liệu giá hiện là **tổng hợp** (seed 42), không phải giá thật. Quy tắc tick 10/50/100 ₫, biên ±7%, lô 100, T+2, phí 0,15%, thuế bán 0,1% vẫn là **giả định chờ xác minh**.
- Các nhánh nghiên cứu bổ sung trong `nghien-cuu-bo-sung/` (01→08) đã có file, nhưng hầu hết còn **partial/blocked**, chưa promote mục nào khác sang `chuc-nang-hoan-thien.md`.
- **Kẹt chính**: QĐ22 Appendix III (PDF scan 48 trang không text layer), QĐ23 band/tick, QĐ1541 VSDC rows, QĐ54 Art.2 stock allocation, tax clauses hiện hành; SSI data rights chưa rõ; supply-chain gate `bt`/`backtesting.py` chưa đạt; chưa có dữ liệu thật có license.

## 3. File và vai trò
- `ke-hoach.md` — kế hoạch + trạng thái (đang làm / đợi kiểm tra / chưa bắt đầu).
- `lich-su-tiep-tuc.md` — lịch sử chi tiết + hướng dẫn resume.
- `chuc-nang-hoan-thien.md` — chỉ nội dung đã kiểm chứng (hiện có Paper Desk MVP).
- `phan-cong-free-models.md` — phân công model free, thứ tự fallback, quota log.
- `nghien-cuu-bo-sung/01..08` — kết quả từng nhánh nghiên cứu.
- `tai-lieu-tai-chinh-va-nguon-du-lieu.md`, `nguon-hoc-thuat-backtest-methodology.md`, `review-checklist-vn-data-backtest.md`, `market-rules-agent-unverified.md`, `repo-shortlist-static.md`, `huong-dan-thuc-hanh-paper-only.md`.
- `app/` (`market.py`, `ledger.py`, `engine.py`, `server.py`, `db.py`), `web/` (`index.html`, `app.js`, `styles.css`), `tests/` (25 test), `data/paper_desk.db`, `docs/superpowers/{specs,plans}`.
- Ngoài thư mục chat (workspace): `../../research/vn-market-data-research*.md`, `ai-agent-quant-trading-vietnam.md` — tài liệu cũ, **KHÔNG DÙNG ĐỂ ENCODE** (còn lỗi P0). Đã cập nhật đường dẫn trỏ sang thư mục chat mới.

## 4. Quy tắc bắt buộc
- Free-first: model free → free khác → local → API trả phí. Khi tất cả free cạn mới dùng API trả phí và **báo user nạp thêm token**.
- Không in/gửi API key. Không gọi API dữ liệu, không tải dataset, không cài/chạy repo chưa qua gate, không gửi credentials.
- Nguồn chính thức/primary trước; không suy đoán số liệu; mỗi claim ghi URL + điều/khoản/trang + trạng thái `verified / partial / pending / blocked`.
- Không dùng model local cho web research. LLM không tính PnL chuẩn, không quyết định mua/bán, không kết nối broker.
- Quản lý trạng thái: đang làm → đợi kiểm tra → chỉ khi pass mới xoá khỏi `ke-hoach.md` và ghi vào `chuc-nang-hoan-thien.md`.
- Không sửa `.chat-state/` bằng tay.

## 5. Lệnh quan trọng
- Chạy test: `cd /content/drive/MyDrive/opencode_workspace/chats/2026-12-25_1037_san-giao-dich && python3 -m pytest -q tests`
- Chạy app (theo `README-paper-desk.md`): xem file để biết lệnh uvicorn chính xác.
- Kiểm tra token API trả phí: `python3 /content/drive/MyDrive/opencode_workspace/deepseek-setup/refresh_usage.py`

## 6. Việc tiếp theo
1. Dọn 7 lỗi P0 trong `../../research/vn-market-data-research.md` (M01–M07/M17/M18 + L01–L04 trong `nghien-cuu-bo-sung/07-consistency-audit.md`).
2. Review các file `nghien-cuu-bo-sung/` còn "chờ review"; giữ nhãn partial/blocked nếu chưa đủ bằng chứng.
3. Khi Browse connected: thử lại PDF/trang chính thức còn thiếu; nếu vẫn không đọc được thì ghi blocker cụ thể, không suy đoán.
4. Chưa gọi API dữ liệu / chưa dùng dữ liệu thật đến khi SSI rights + license rõ và supply-chain + sandbox gate đạt.
