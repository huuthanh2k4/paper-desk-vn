# Market rules — agent claims awaiting primary-source validation

**Status: ĐỢI KIỂM TRA.** Đây là bản giữ nguyên các claim do agent market-rules báo cáo để không làm mất nghiên cứu; không dùng làm implementation spec. Một số URLs là secondary sources, một số claims có lỗi/không nhất quán. Đã resolve riêng holiday labels HOSE 2027 bằng trực tiếp PDF 2356/TB-SGDHCM; các rule khác tiếp tục pending.

## Reported claims to verify

Agent báo cáo đã thêm nội dung vào `tai-lieu-tai-chinh-va-nguon-du-lieu.md` và `review-checklist-vn-data-backtest.md`, gồm:
- HOSE/HNX/UPCoM: sessions, lots, ticks, bands, reference-price rules.
- Exchange/VSDC fees, brokerage cap, settlement, taxes and dividends.
- Mốc HNX→HOSE 28/12/2026.

## Known issues found by principal reviewer and independent audit

1. “Thứ Hai–Thứ Năm” is false; trading days are Mon–Fri except official holidays. Settlement example was also wrong (Thu T+0 → Fri T+1 → Mon T+2, excluding holidays). Corrected summary wording in `tai-lieu-tai-chinh-va-nguon-du-lieu.md`.
2. HOSE ±40% and HNX ±40% special bands reported by agent are wrong per independent audit of QĐ 22/2026: HOSE special cases ±20%; HNX ±30%. UPCoM ±40% only applies to specified cases.
3. VWAP threshold for cash-dividend ex-right reference was incorrectly applied to HOSE/HNX; audit says their criterion is prior close, UPCoM uses VWAP as specified.
4. HNX afternoon ATC and after-hours session omitted; HNX session rules need full correction.
5. Sources HSC, HODL, reviewchungkhoan, hethongphapluat, VBMA are not the primary exchange/regulator source (VBMA file URL also reported 404). Replace with HOSE/VNX/HNX/VSDC/SSC/government documents.
6. Fee/tax claims need effective-date and exact-clause verification; 0.15% brokerage is not a verified “usual” rate. Dividend-in-shares tax cannot assume 10,000 VND face value for every issuer.
7. HOSE official 2027 holiday PDF was directly opened and visually checked with OpenCode Browse: https://staticfile.hsx.vn/Uploads/UploadDocuments/2520608/20261211%20-%20HOSE%20-%20Thong%20bao%20thi%20truong%20ve%20lich%20nghi%20giao%20dich%20nam%202027.pdf . Notice 2356/TB-SGDHCM dated 11/12/2026, page 2 table: 27/07/2027 is “Ngày Tổ quốc tri ân và Ngày Thương binh, liệt sĩ”; 24/11/2027 is “Ngày Văn hóa Việt Nam”. This resolves the label conflict only; it does not verify other market rules.

## Second independent audit result (still not final)

> **Status correction:** the HOSE 2027 holiday label lines below have now been superseded by direct Browse reading of official notice 2356/TB-SGDHCM page 2 (see item 7 above). Other market-rule statements below remain unverified.

A second free-agent audit gives corrections and a more detailed rule summary. It also explicitly says several signed original PDFs were not opened; therefore preserve the source distinction and keep these values out of code until primary verification.

- Claims reported from QĐ 22/2026: regular HOSE ±7%, special ±20%; regular HNX ±10%, special ±30%. UPCoM QĐ 23: regular ±15%, specified special cases ±40%.
- HOSE/HNX trade Mon–Fri except holidays; HNX has ATC and after-hours sessions omitted by first report.
- HOSE 2027 holiday PDF primary URL: https://staticfile.hsx.vn/Uploads/UploadDocuments/2520608/20261211%20-%20HOSE%20-%20Thong%20bao%20thi%20truong%20ve%20lich%20nghi%20giao%20dich%20nam%202027.pdf . The audit reports PDF dated 14/12/2026 although listing was posted 11/12/2026; keep document date distinct.
- QĐ 1541 service fee claims and Luật 109/NĐ 253 tax claims reported, but original PDFs need direct reading; no hardcoded brokerage 0.15%.
- QĐ 39 T+2 reported confirmed via VSDC, but 13:00 allocation deadline was read from 2024 version, not directly from 2025 QĐ 39.
- HNX last session 23/12 and pause 24–25/12 were not found in an exchange notice by the auditor; do not use as verified.

## End-of-session verification status (2026-12-23)

This retained agent report is not an implementation specification. Some official PDF pages/articles were later checked directly by Browse: QĐ22 Arts.15/31/33, QĐ23 Arts.12/17/22, QĐ54 cover and Art.7 cash-blocking cutoffs, and selected QĐ1541 rows. None of those documents has been fully clause-verified in this session; QĐ39 is a predecessor, QĐ54 current Art.2/stock availability remains pending, QĐ22 Appendix III and QĐ23 band percentage remain pending, and tax clauses are not directly verified. See the updated evidence log in `tai-lieu-tai-chinh-va-nguon-du-lieu.md`.

### Latest findings (source-grade labels)

- **Direct Browse verification (partial):** HOSE holiday labels in notice 2356/TB-SGDHCM page 2; QĐ22 Art.15(1) printed p.15 (weekday), Art.31(3) printed p.24 (special-case categories only), Art.33 printed p.26 (reference-price text); QĐ23 Art.12/17/22 printed pp.8/9/12 (sessions/units/odd lots; percentage band not seen); QĐ54 Art.7 printed pp.8–9 (cash obligation/blocking cutoffs only); QĐ1541 Article 1/2 and selected exchange-price rows. Exact evidence and remaining gaps are in `tai-lieu-tai-chinh-va-nguon-du-lieu.md`.
- **Still pending direct verification:** QĐ22 Appendix III numerical bands/ticks/sessions; QĐ23 percentage bands and remaining detailed rules; QĐ54 Art.2(2) cycle and customer stock-allocation availability; QĐ1541 VSDC custody rows; Law109/Decree253/Circular87 tax clauses. QĐ39 is a historical predecessor and its old cutoff is not a current rule. HNX notice 60023655 is official/search-indexed, not visually reopened in this session.
- **Conflict requiring recheck:** final agent output mislabels the 27/07/2027 holiday as “Vietnamese Culture Day” and lists “Vietnam Cultural Day” again on 24/11/2027. Earlier HOSE-extracted table identifies 27/07 as “Ngày Tổ quốc tri ân và Ngày Thương binh, liệt sĩ” and 24/11 as “Ngày Văn hóa Việt Nam”. Keep exact official PDF wording and do not use the agent's duplicate event labels.
- **Fee terminology caution:** 0.027%/0.018% are described in reports as exchange service charges; do not call them customer brokerage. TT 128 brokerage cap claim and “current ~0.15%” are distinct; no universal 0.15% is established.
- **Tax caution:** stock-sale 0.1% is reported for individuals; corporate taxpayers differ. Dividend-in-shares tax and effective dates need original law/decree clause review.
- HNX last session 23/12 and pause 24–25/12/2026 were not confirmed by the latest agent from an exchange notice.
- No code/data/backtest was run; no rule values have been promoted to implementation.

## Next verification after reconnect

- Open official signed PDFs for QĐ 22, QĐ 23, QĐ 54, QĐ 1541 and relevant tax documents (Browse when connected; webfetch returned unsupported PDF type in this environment). QĐ39 is a historical predecessor; do not use it for current settlement rules.
- Cross-check exact clause, effective date and venue/security type; keep third-party mirrors marked secondary.
- Keep candidate values out of backtest engine until verified.
