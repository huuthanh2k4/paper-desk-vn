# Phân công model free — 24/12/2026

**Mục đích:** chia các phần còn thiếu thành nhánh độc lập, chạy bằng model free trước. Khi một model hết quota/lỗi, chuyển task sang model free kế tiếp; chỉ khi toàn bộ model free đã cạn mới dùng API trả phí.

**Nguyên tắc chung cho mọi nhánh:**
- Chỉ dùng nguồn chính thức/primary; không suy đoán số liệu.
- Không gọi API dữ liệu, không tải dataset, không cài/chạy repo, không gửi credentials.
- Mỗi kết luận phải ghi: URL, điều/khoản/trang in, ngày hiệu lực, trạng thái `verified` / `partial` / `blocked`.
- Không sửa tài liệu chính; chỉ ghi file riêng trong `nghien-cuu-bo-sung/`.
- Nếu không mở được PDF/trang, ghi `BLOCKED` kèm lỗi cụ thể; không điền giá trị từ trí nhớ.

## Bảng phân công

| Nhánh | Nội dung | Model free | File kết quả | Trạng thái |
|---|---|---|---|---|
| 1 | QĐ22 Appendix III: bands/ticks/lots/sessions HOSE/HNX | deepseek-free (fail) → nemotron-super-vl (fail) → iceman-free (retry) | `nghien-cuu-bo-sung/01-qd22-appendix-iii.md` | retry xong 24/12 18:38: **BLOCKED** — PDF scan 48 trang không text layer, thiếu OCR tiếng Việt; 0 số liệu mới |
| 2 | QĐ23 UPCoM band/tick/reference + HNX notice 60023655 | muse (fail) → nemotron-lightning (retry) | `nghien-cuu-bo-sung/02-qd23-upcom-va-hnx-notice.md` | có file 24/12 17:02, chờ review |
| 3 | QĐ54 Art.2(2)/stock allocation + full QĐ1541 VSDC schedule | opencode/flint-v1.1-free | `nghien-cuu-bo-sung/03-qd54-va-qd1541.md` | xong 24/12 18:43, chờ review; kết quả **partial** (PDF scan/OCR) |
| 4 | Tax clauses: Luật 109/2025/QH15, NĐ 253/2026, TT87/2026 | hy4 (fail) → nemotron-lightning | `nghien-cuu-bo-sung/04-thue-2026.md` | xong, chờ review (có banner cảnh báo citation) |
| 5 | SSI data rights + thư xin xác nhận + nguồn dữ liệu thay thế | opencode/iceman-free | `nghien-cuu-bo-sung/05-ssi-data-rights.md` | xong, chờ review |
| 6 | Supply-chain gate `bt` và `backtesting.py` | mimo (fail) → big-pickle (fail) → chờ model free kế tiếp | `nghien-cuu-bo-sung/06-repo-supply-chain.md` | có file 24/12 17:04, chờ review |
| 7 | Rà consistency toàn bộ tài liệu, bảng mâu thuẫn + đề xuất sửa | opencode/big-pickle | `nghien-cuu-bo-sung/07-consistency-audit.md` | xong, chờ review |

## Session ID các nhánh

- Nhánh 1 (QĐ22): `ses_d5713121dffeEtkIbVYhbO4O8c`
- Nhánh 2 (QĐ23/HNX): `ses_d5713121bffeWypDFZL3rw2N4s`
- Nhánh 3 (QĐ54/QĐ1541): `ses_d57131215ffepGIFmke0kPLMKV`
- Nhánh 4 (Thuế): `ses_d571311ffffeIRDHz2ldOGPlEO`
- Nhánh 5 (SSI rights): `ses_d571311fcffePeaRYu4cvRhTgp`
- Nhánh 6 (Repo): `ses_d571311f7ffetSw8OHZuFskkDr`
- Nhánh 7 (Consistency): `ses_d571311f4ffeRXkJQX4lYHSmnn`

## Nhật ký quota free (24/12/2026)

- `deepseek-v4.1-flash-free` — fail QĐ22: “Free usage limit reached”.
- `muse-ember-1.1-free` — fail QĐ23: “Free usage limit reached”.
- `hy4-flash-free` — fail Thuế: “Free usage limit reached”.
- `nemotron-3.5-super-vl-free` — fail QĐ22 (retry): “Free usage limit reached”.
- `mimo-v2.6-flash-free` — fail Repo: “Free usage limit reached”.
- `big-pickle` — hoàn thành Consistency; fail Repo (retry): “Free usage limit reached”.
- `nemotron-3.5-lightning-free` — fail Thuế (retry): “Free usage limit reached”.
- Trạng thái sau Colab/server restart 18:10:56: QĐ22 đã fail free-limit 429; QĐ54 bị `Step interrupted`, chưa có output hoàn chỉnh.
- 24/12 18:38 — QĐ22 retry xong: tải được PDF 13MB/48 trang nhưng là scan không text layer; chỉ có OCR `eng` → BLOCKED.
- 24/12 18:43 — QĐ54/QĐ1541 xong: thêm Art.2(2) T+2/T+1, phân bổ 13:00/16:30, bảng phí QĐ1541 qua OCR; vẫn partial.

## Thứ tự fallback model free

1. `opencode/deepseek-v4.1-flash-free`
2. `opencode/muse-ember-1.1-free`
3. `opencode/flint-v1.1-free`
4. `opencode/hy4-flash-free`
5. `opencode/iceman-free`
6. `opencode/mimo-v2.6-flash-free`
7. `opencode/nemotron-3.5-lightning-free`
8. `opencode/nemotron-3.5-super-vl-free`
9. `opencode/big-pickle`

Nếu một nhánh fail vì quota/rate limit: chuyển nguyên prompt sang model kế tiếp chưa dùng cho nhánh đó. Chỉ dùng model API trả phí sau khi cả 9 model free đều fail hoặc user cho phép rõ ràng.

## Sau khi các nhánh trả về

1. Agent chính đọc từng file, kiểm tra URL/trang/điều khoản có thật và nhất quán.
2. Chỉ merge vào tài liệu chính khi bằng chứng đủ; nếu partial thì giữ nhãn partial.
3. Cập nhật `ke-hoach.md` và `lich-su-tiep-tuc.md`.
4. Không promote sang `chuc-nang-hoan-thien.md` nếu chưa có kiểm chứng sử dụng được.
