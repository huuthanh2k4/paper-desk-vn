# QĐ22/QĐ-HĐTV 16/03/2026 (VNX) — xác minh Appendix III (HOSE/HNX)

**Ngày kiểm tra:** 24/12/2026  
**Người thực hiện:** subagent (OpenCode)  
**Phạm vi yêu cầu:** Phụ lục III QĐ22 — biên độ thường/đặc biệt; bảng bước giá theo khoảng giá; lô chẵn/lẻ/thỏa thuận; phiên ATO/liên tục/ATC/thỏa thuận/nghỉ trưa; giá tham chiếu; quy tắc làm tròn khi trần/sàn bằng tham chiếu; ngày hiệu lực.  
**Nguồn primary (được chỉ định):** `https://stream.vnx.vn/VNX//Legal/2026031816145088VNX.Quy-che-niem-yet_QD22.pdf`  
**Không sửa:** `ke-hoach.md`, `lich-su-tiep-tuc.md`, `tai-lieu-tai-chinh-va-nguon-du-lieu.md`, `market-rules-agent-unverified.md`.

## 1) Kết quả truy cập nguồn primary

| Kiểm tra | Kết quả | Ghi chú |
|---|---|---|
| Tải PDF từ URL chính thức | **OK (sau khi retry nền)** | Lần đầu `curl` tạo `/tmp/qd22.pdf` 2.5MB nhưng bị truncated (không có `%%EOF`, `pdftotext/pdfinfo` lỗi xref). Lần tải lại chạy nền hoàn tất sau đó: file cuối `/tmp/qd22.pdf` = 13MB, `file` báo `PDF document, version 1.7`, `pdfinfo` đọc được: 48 pages, Producer Pdftools SDK, ModDate Wed Mar 18 06:45:11 2026 UTC. Đuôi file có `%%EOF`. |
| Parse text bằng `pdftotext -layout` | **FAIL (scanned/image PDF)** | `pdftotext -layout` chạy nhưng output chỉ có form-feed (0 dòng text). `pymupdf` mở được 48 trang nhưng `get_text()` không trả text có nghĩa. Quan sát object đầu của file ban đầu cho thấy XObject image (1074x1525) — phù hợp PDF scan/ảnh. |
| OCR để trích bảng số | **BLOCKED (không đủ tin cậy)** | `tesseract` có sẵn nhưng chỉ có ngôn ngữ `eng` + `osd` (không có `vie`). OCR eng trên tài liệu tiếng Việt scan cho text rất nhiễu/mất dấu; không thể đọc chắc chắn các bảng số (%, bước giá, giờ phiên, đơn vị lô) từ Appendix III. Không có công cụ OCR tiếng Việt trong môi trường. |
| Mở PDF trong browser (OpenCode Browse, Chrome extension) | **Mở được nhưng không trích được text** | `navigate` tới URL primary thành công (tab 304196355). `snapshot` trả: "browser's PDF viewer: the document's text is not in the page and can't be snapshotted". `eval` DOM trống. Model này cũng không hỗ trợ image input (`read` image trả "model does not support image input"), nên không thể đọc screenshot trang appendix. |
| Webfetch PDF URL | **FAIL** | `webfetch` trả `Unsupported fetched file content type: application/pdf`. |

**Kết luận truy cập:** đã tải được bản PDF primary hoàn chỉnh (48 trang). Nhưng PDF là dạng scan/ảnh, không có text layer; môi trường thiếu OCR tiếng Việt và model không đọc được ảnh → **không thể trích xuất đáng tin cậy các giá trị số trong Phụ lục III**.

## 2) Giá trị đã xác minh trực tiếp (đã xác minh trước — KHÔNG làm lại)

Theo chỉ thị nhiệm vụ (đã xác minh trước, không làm lại). Mình **không** tự tái xác minh lại bằng OCR nhiễu.

| Venue | Loại | Giá trị | Điều/Trang | URL | Trạng thái |
|---|---|---|---|---|---|
| HOSE/HNX/UPCoM (niêm yết) | Ngày giao dịch | Thứ Hai–Thứ Sáu, trừ ngày nghỉ theo Luật Lao động | QĐ22 Điều 15(1), printed p.15 | URL primary ở trên | Đã xác minh trước (ngoài scope số Appendix III) |
| HOSE/HNX/UPCoM | Trường hợp biên độ đặc biệt (danh mục) | Điều 31(3)(a)-(đ) liệt kê: ngày giao dịch đầu; tiếp tục giao dịch sau ≥25 phiên; cổ tức/thưởng bằng cổ phiếu quỹ; cổ tức tiền ≥ giá đóng cửa liền trước; trở lại giao dịch sau tách công ty. **Mức biên độ thực tế dẫn sang Phụ lục III**. | QĐ22 Điều 31(3), printed p.24 | URL primary ở trên | Đã xác minh danh mục; **mức % = PENDING (Appendix III)** |
| HOSE/HNX/UPCoM | Giá tham chiếu | Giá đóng cửa ngày giao dịch liền trước; Điều 33(4) mô tả điều chỉnh tham chiếu ex-right/các trường hợp | QĐ22 Điều 33(2),(4), printed p.26 | URL primary ở trên | Đã xác minh trước (rule text); chi tiết rounding/tick interaction = PENDING |

## 3) Dấu vết body text nhìn thấy qua OCR nhiễu (chỉ để định vị, KHÔNG dùng làm giá trị số)

OCR eng (không có `vie`) cho thấy một số mỏ neo body (bị mất dấu, chỉ dùng định vị): PDF p.27 (printed ~24) có Điều 31 "Biên độ dao động giá..." và dòng tham chiếu "theo quy định tại Phụ lục III Quy chế này" cho biên độ; PDF p.28-29 có Điều 32/33 (giá trần/sàn/tham chiếu); PDF p.30 có Điều 34 (giao dịch lô lẻ, đơn vị giao dịch lô lẻ) và nhắc "làm tròn theo đơn vị yết giá theo quy định tại khoản 1 Điều 30..."; PDF p.40 (printed ~37) nhắc "thời gian giao dịch... theo quy định tại Phụ lục III". Các mỏ neo này **không cung cấp giá trị số** và không được dùng để suy ra số liệu Appendix III.

## 4) Bảng giá trị verified (theo yêu cầu)

| Venue | Loại | Giá trị | Điều/Trang | URL |
|---|---|---|---|---|
| (không có) | — | — | — | — |

*Không có giá trị số Appendix III nào được xác minh trực tiếp trong lần này (PDF scan, không OCR tiếng Việt được tin cậy; model không đọc được ảnh).*

## 5) Bảng BLOCKED + lý do

| Hạng mục yêu cầu | Venue | Giá trị | Lý do BLOCKED | Điều/Phụ lục cần đọc |
|---|---|---|---|---|
| Biên độ giá thường | HOSE | Chưa có | PDF primary là scan/ảnh; không trích được bảng Appendix III bằng OCR eng (không có `vie`); model không đọc được ảnh | Phụ lục III QĐ22 (bảng biên độ HOSE) |
| Biên độ giá thường | HNX | Chưa có | Như trên | Phụ lục III QĐ22 (bảng biên độ HNX) |
| Biên độ giá đặc biệt (mức %) | HOSE | Chưa có (chỉ biết danh mục trường hợp ở Art.31(3)) | Art.31(3) dẫn sang Appendix III; bảng số không đọc được | Phụ lục III QĐ22 + Điều 31 |
| Biên độ giá đặc biệt (mức %) | HNX | Chưa có | Như trên | Phụ lục III QĐ22 + Điều 31 |
| Bảng bước giá theo khoảng giá | HOSE | Chưa có | Không đọc được bảng số Appendix III | Phụ lục III QĐ22 (bảng bước giá HOSE) |
| Bảng bước giá theo khoảng giá | HNX | Chưa có | Như trên | Phụ lục III QĐ22 (bảng bước giá HNX) |
| Lô chẵn (đơn vị giao dịch thông thường) | HOSE | Chưa có | Không đọc được | Phụ lục III / Điều về đơn vị giao dịch QĐ22 |
| Lô chẵn (đơn vị giao dịch thông thường) | HNX | Chưa có | Không đọc được | Phụ lục III / Điều về đơn vị giao dịch QĐ22 |
| Lô lẻ | HOSE | Chưa có | Không đọc được (body Art.34 có nhắc lô lẻ nhưng không cho đủ tham số số cho engine) | Phụ lục III / Điều 34 QĐ22 |
| Lô lẻ | HNX | Chưa có | Như trên | Phụ lục III / Điều 34 QĐ22 |
| Giao dịch thỏa thuận (đơn vị/lô tối thiểu) | HOSE | Chưa có | Không đọc được | Phụ lục III / điều khoản thỏa thuận QĐ22 |
| Giao dịch thỏa thuận (đơn vị/lô tối thiểu) | HNX | Chưa có | Không đọc được | Phụ lục III / điều khoản thỏa thuận QĐ22 |
| Phiên ATO (giờ) | HOSE | Chưa có | Không đọc được bảng lịch phiên Appendix III | Phụ lục III QĐ22 (lịch phiên HOSE) |
| Phiên liên tục (giờ) | HOSE | Chưa có | Như trên | Phụ lục III QĐ22 |
| Phiên ATC (giờ) | HOSE | Chưa có | Như trên | Phụ lục III QĐ22 |
| Phiên thỏa thuận (giờ) | HOSE | Chưa có | Như trên | Phụ lục III QĐ22 |
| Nghỉ trưa | HOSE | Chưa có | Như trên | Phụ lục III QĐ22 |
| Phiên ATO/ATC/liên tục/thỏa thuận/nghỉ trưa | HNX | Chưa có | Như trên | Phụ lục III QĐ22 (lịch phiên HNX) |
| Giá tham chiếu (chi tiết tính/edge cases cho HOSE/HNX) | HOSE/HNX | Chỉ rule chung đã verify trước (Art.33(2),(4)); chi tiết số/tick/rounding chưa | Cần đọc đầy đủ Điều 30/33 và Appendix III | Điều 30, 33 + Phụ lục III QĐ22 |
| Quy tắc làm tròn khi trần/sàn bằng tham chiếu | HOSE/HNX | Chưa có | Không đọc được điều khoản/appendix quy định rounding | Điều 30/33 + Phụ lục III QĐ22 |
| Ngày hiệu lực QĐ22 | Chung | Chưa xác minh trực tiếp từ điều hiệu lực | Không trích được điều khoản thi hành cuối văn bản bằng OCR tin cậy; ngày ký 16/03/2026 trên bìa không phải bằng chứng clause hiệu lực | Điều khoản thi hành/hiệu lực của QĐ22 |

## 6) Ghi chú HOSE/HNX

- **HOSE:** không lấy được bất kỳ giá trị số Appendix III nào (biên độ, bước giá, lô, phiên). Chỉ có context đã verify trước: ngày giao dịch Art.15(1), danh mục special-case Art.31(3), reference-price text Art.33(2)/(4).
- **HNX:** tương tự HOSE — không lấy được giá trị số Appendix III. Không xác nhận được có/không có ATC/after-hours bằng Appendix III trong lần này.
- **UPCoM:** ngoài phạm vi yêu cầu chính (yêu cầu nêu HOSE/HNX), nhưng Appendix III QĐ22 có thể liên quan; không đọc được nên không suy luận.
- **Không dùng mirror làm primary:** không tra mirror/nguồn thứ cấp để điền số.

## 7) Kết luận (phần nào đủ encode)

- **Đủ encode (đã có evidence từ trước, không phải do lần này):** chỉ các rule text-level đã nêu — Art.15(1) weekday Mon–Fri trừ ngày nghỉ pháp luật; Art.31(3) danh mục trường hợp đặc biệt (không kèm số %); Art.33(2),(4) reference = prior close và có điều chỉnh ex-right. **Chưa đủ để implement trading engine** vì thiếu số biên độ/bước giá/lô/phiên.
- **Chưa đủ encode (BLOCKED):** toàn bộ giá trị số HOSE/HNX được yêu cầu — biên độ thường/đặc biệt %, bảng bước giá theo khoảng giá, lô chẵn/lẻ/thỏa thuận, giờ ATO/liên tục/ATC/thỏa thuận/nghỉ trưa, quy tắc làm tròn khi trần/sàn bằng tham chiếu, ngày hiệu lực theo điều khoản.
- **Khuyến nghị bước tiếp theo:** (1) dùng OCR tiếng Việt (`vie` tessdata) hoặc công cụ OCR bảng có kiểm soát trên `/tmp/qd22.pdf` (48 trang) rồi đối chiếu thủ công từng số với ảnh gốc; (2) hoặc mở PDF trong viewer và trích thủ công Appendix III; (3) chỉ encode sau khi có giá trị số kèm trang/bảng rõ ràng từ primary PDF.

## 8) Dấu vết kỹ thuật

- URL primary: `https://stream.vnx.vn/VNX//Legal/2026031816145088VNX.Quy-che-niem-yet_QD22.pdf`
- File hoàn chỉnh: `/tmp/qd22.pdf` (13MB, 48 pages, PDF 1.7, Producer Pdftools SDK, ModDate 2026-03-18 06:45:11 UTC, có `%%EOF`).
- File hỏng trước đó: bản tải đầu 2.5MB truncated (không `%%EOF`, xref lỗi) — đã bị ghi đè bởi bản 13MB hoàn chỉnh.
- Công cụ có sẵn: `pdftotext`/`pdftoppm`/`pdfinfo` (poppler 24.02.0), `python3`, `pymupdf/fitz`, `pypdf`, `pikepdf`, `tesseract` (eng/osd only). Không có `qpdf`, `mutool`, `gs`, tessdata `vie`.
- Browser: OpenCode Browse connected (Chrome). PDF viewer render được nhưng DOM không truy cập được text; model không hỗ trợ image input.
