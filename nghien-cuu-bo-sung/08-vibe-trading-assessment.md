# Đánh giá tĩnh: HKUDS/Vibe-Trading

**Ngày:** 24/12/2026  
**Repo:** https://github.com/HKUDS/Vibe-Trading  
**Commit được xem:** `47e1b89f3c5428e65f332a5e3d38603f652bc783` (2026-12-24)  
**Phương pháp:** chỉ đọc GitHub API/raw file; **không clone, không cài, không chạy, không gọi dữ liệu thị trường, không dùng credentials**. Có query OSV cho 36 gói chính trong lock file. Đây là audit tĩnh, không phải pentest hay kiểm chứng pháp lý.

---

## 1. Kết luận ngắn

**Không nên dùng repo này làm hệ thống chính, không dùng cho live trading, và chưa đủ điều kiện để đưa vào shortlist “dùng được ngay”.**

Tuy nhiên, đây là một **repo tham khảo tốt**: phần engine HOSE được viết nghiêm túc hơn mặt bằng chung, có test cho tick/lot/band/settlement, và có nhiều ý tưởng về kiểm soát lookahead, chi phí, provenance dữ liệu.

**Xếp loại đề xuất:**

| Mục đích | Kết luận |
|---|---|
| Dùng làm nền backtest chính cho dự án | **Không** — data rights, thanh khoản, chi phí và cash settlement chưa đạt |
| Dùng để nghiên cứu/đọc code, tham khảo rule HOSE | **Có** — nên giữ làm reference |
| Thí điểm backtest HOSE daily trong sandbox | **Có điều kiện** — chỉ với local data có quyền, container cách ly, không LLM key/live broker |
| Paper trading/live trading | **Không** — không có connector VN, rủi ro thực thi và bảo mật chưa phù hợp |
| Đưa vào `chuc-nang-hoan-thien.md` | **Không** — chưa có evidence verified/usable |

**Điểm tổng hợp:** khoảng **2,5/5 để dùng trực tiếp**; **4/5 để tham khảo thiết kế**.

---

## 2. Repo là gì?

- Định danh: “Vibe-Trading: Your Personal Trading Agent”.
- Không phải thư viện backtest thuần: đây là **AI agent** có web UI, CLI, MCP, skills, memory, paper trading, connector broker, và backtest đa thị trường.
- Quy mô tại commit đang xem: khoảng **4.404 mục** trong Git tree, **43.355 star**, **6.823 fork**, **103 open issue**; package `vibe-trading-ai` phiên bản **0.1.21**, classifier **Beta**.
- License code: **MIT**. `NOTICE` ghi có bundle thành phần Qlib theo Apache-2.0 và font theo OFL; không thấy copyleft trong phần lõi.
- Có nhiều thị trường và nhiều nguồn dữ liệu, nhưng phần Việt Nam chỉ là **HOSE cash equity, daily bar**.

Star/fork cao không thay thế được audit; repo cập nhật rất nhanh (commit cuối trong ngày 24/12/2026), nên API/cấu trúc có thể thay đổi.

---

## 3. Điểm mạnh đáng ghi nhận

### 3.1. Engine HOSE có mô hình rule rõ ràng

`agent/backtest/engines/vietnam_equity.py` mô tả và implement:

- **Long-only**, từ chối `allow_short=True` thay vì giả lập short không có thật.
- **T+2** cho chứng khoán, không cho same-day round trip.
- **Biên ±7%** cho HOSE phiên bình thường; có tham số `price_limit` cho phiên đặc biệt.
- **Bước giá** 10/50/100 VND theo vùng giá.
- **Lô chẵn 100 cp**; odd lot 1–99 bị loại có chủ đích.
- **Phí môi giới 0,15%/chiều** và **thuế bán 0,1%** làm default, có thể override.
- Giá trần/sàn được làm tròn về bước giá theo hướng không vượt biên, thay vì `base * 1.07` ngây thơ.

Đây là mức chi tiết hiếm thấy ở một repo đa thị trường.

### 3.2. Test khá tốt cho rule engine

Các file đáng đọc:

- `agent/tests/test_vietnam_equity_engine.py`
- `agent/tests/test_vietnam_backtest_smoke.py`
- `agent/tests/test_composite_vietnam_rules.py`

Test bao phủ:

- tick grid, round up/down;
- giá trần/sàn;
- lot rounding và odd lot;
- short bị chặn;
- T+2, kể cả trường hợp mua thêm làm “re-arm” thời gian hold;
- partial reduction không lách được settlement;
- band check không dùng close của chính bar quyết định (tránh lookahead);
- composite engine không lấy nhầm rule của thị trường khác.

Điểm mạnh là test **kiểm tra đúng lỗi tinh vi**, không chỉ test happy path.

### 3.3. Có ý thức về provenance và price caliber

- Loader có ghi chú rõ Yahoo `.VN` chỉ HOSE; HNX/UPCoM không được hỗ trợ.
- Có phân loại `split_dividend`, `split`, `raw`, `unknown` cho nguồn giá.
- Có local loader cho CSV/Parquet/DuckDB, phù hợp nếu dự án có dataset có quyền sử dụng.
- Có cảnh báo khi trộn nguồn/caliber khác nhau.

### 3.4. Một số biện pháp bảo mật tốt

- Dockerfile dùng base image digest, Python lock có hash, chạy non-root.
- Có user `vibe-sandbox` riêng cho code do LLM sinh.
- `SECURITY.md` nêu rõ backtest subprocess vẫn **có network** và không nên chạy strategy không tin cậy trong môi trường có secrets.
- Runner có AST scanner chặn import/exec/network/process/filesystem-write trong code strategy; đây là defense-in-depth, không phải sandbox tuyệt đối.

### 3.5. Kỷ luật backtest

- Fill theo open của bar kế tiếp, signal bị shift 1 bar.
- Có validation: Monte Carlo, bootstrap Sharpe CI, walk-forward.
- Có cost multiplier và extra slippage.
- Có cơ chế cảnh báo khi thiếu dữ liệu, khi giá không hợp lệ, khi benchmark lệch caliber.

---

## 4. Rủi ro và điểm chặn chính

### P0 — Chưa có quyền dữ liệu

Đây là điểm chặn lớn nhất với dự án.

- Repo MIT chỉ là license **code**, không phải license **dữ liệu**.
- Với Việt Nam, nguồn network mặc định là **Yahoo/yfinance**, chỉ HOSE.
- Không thấy tài liệu trong repo xác nhận quyền dùng Yahoo cho research, backtest, lưu cache, tạo derived data hoặc chia sẻ nội bộ.
- Nếu dùng AI agent, dữ liệu/prompt có thể đi qua LLM provider bên thứ ba; điều này càng làm hẹp khả năng dùng dữ liệu có điều khoản bảo mật.
- Local loader là đường sạch nhất, nhưng chỉ dùng được nếu dự án có dataset và quyền sử dụng rõ ràng.

**Kết luận:** chưa thể coi output backtest của repo là “usable” cho dự án, kể cả khi code chạy đúng.

### P0 — Mô hình thanh khoản gần như không có

- `_inactive_equity_bar` trong `agent/backtest/engines/base.py` chỉ chặn bar volume 0 cho `us_equity`, `hk_equity`, `a_share`; **không có `vietnam_equity`**.
- Không thấy mô hình **ADV/volume participation**, market impact, hay giới hạn size theo thanh khoản.
- Lệnh được fill tại open + slippage cố định, với mọi khối lượng.

Với cổ phiếu HOSE thanh khoản thấp, backtest có thể mua/bán khối lượng lớn ở giá không tưởng, tạo ra lợi nhuận ảo. Đây là lỗi nghiêm trọng với VN small/mid cap.

### P0 — Chưa mô hình thanh toán tiền bán

- Engine có hold T+2 cho **chứng khoán**, nhưng khi bán, `self.capital` được cộng ngay (`base.py:2488`), kể cả partial reduction (`base.py:2337`).
- Không thấy ledger/settlement cho **tiền bán**.
- Hệ quả: chiến lược có thể dùng tiền bán chưa về để mua tiếp trong cùng bar/phiên, trong khi chính repo mô tả chu kỳ T+2.

Đây là lỗi realism quan trọng với chiến lược turnover cao.

### P0 — Chi phí chưa đầy đủ

`calc_commission` chỉ có:

- phí môi giới 0,15%/chiều;
- thuế bán 0,1%.

Không thấy:

- phí giao dịch của sở;
- phí lưu ký/VSDC;
- phí clearing;
- minimum fee của broker;
- thuế/phí cho nhà đầu tư tổ chức/nước ngoài.

Có thể override bằng `execution_cost_multiplier`, nhưng đó là phẳng, không itemized. Vì vậy **net return mặc định có xu hướng lạc quan**.

Ngoài ra, claim “thuế 0,1% vẫn giữ theo Nghị định 253/2026” trong docstring **chưa được kiểm chứng độc lập** trong audit này; báo cáo thuế nội bộ của dự án cũng đang để trạng thái unverified.

### P0 — T+2 có thể đang sớm hơn mô tả

Docstring nói cổ phiếu thường về **trong phiên chiều T+2** và có thể bán chiều T+2. Nhưng engine cho phép bán khi `elapsed >= 2`, tức **open của bar N+2**, trong khi fill của base engine là ở open.

Nếu mua ở open N, bán ở open N+2 là trước thời điểm chiều T+2 mà chính docstring mô tả. Đây có thể là **sớm khoảng nửa phiên**. Test đang pin đúng rule 2 bar, nên test không bắt được điểm này.

Khuyến nghị nếu thí điểm: dùng `vn_settlement_bars=3` để thận trọng, hoặc chỉ bán ở bar N+3; sau đó kiểm chứng lại bằng dữ liệu/official rule.

### P1 — Giá Yahoo là adjusted, không phải giá giao dịch gốc

- Yahoo loader áp dụng adjustment cho dividend/split.
- Engine HOSE lại áp tick grid và biên ±7% lên chuỗi adjusted.
- Giá adjusted không phải giá tham chiếu/giá giao dịch thật; sau điều chỉnh, giá có thể lệch grid và biên so với phiên thực.

Điều này làm cho band/tick chỉ là **xấp xỉ**, không phải mô phỏng exchange-grade. Local loader với giá raw là đường tốt hơn.

### P1 — Chỉ HOSE, không HNX/UPCoM

- `yahoo_loader.py` ghi rõ HNX và UPCOM không được hỗ trợ.
- Test `test_unlisted_symbol_is_omitted_not_raised` cho thấy mã HNX/UPCoM trả về rỗng và **không raise**.
- Người dùng có thể tưởng universe có HNX/UPCoM nhưng thực tế bị thiếu âm thầm.

Không có derivatives, không có intraday đáng tin cậy, không có odd-lot, không có foreign ownership, không có VN-Index/fundamentals.

### P1 — Không có universe as-of / delisted

- Nguồn Yahoo mặc định là danh sách hiện tại.
- Không thấy cơ chế universe point-in-time, delisted stocks, ticker changes.
- Điều này tạo **survivorship bias** và look-ahead trong việc chọn cổ phiếu.

Local loader có thể khắc phục nếu dự án tự cung cấp universe as-of, nhưng repo không làm sẵn.

### P1 — Beta, thay đổi nhanh, surface rất lớn

- Version 0.1.21, classifier Beta.
- Hàng ngày có commit/issue/PR.
- Hàng nghìn file, nhiều connector broker, web UI, MCP, channel chat, skills.
- Không nên coi đây là dependency ổn định cho production research nếu không pin commit và tự maintain fork.

### P1 — OSV có một cảnh báo trong lock

Query 36 gói chính trong `requirements-lock.txt`:

- `pillow==13.0.0` bị **GHSA-rr9w-vmjp-9cg9 / CVE-2026-137940**, mức **Moderate**, lỗi local DoS khi dùng `ImageMath` với ảnh TIFF crafted.
- Tại thời điểm tra, advisory ghi vulnerable `<= 13.0.0`, **chưa có first_patched_version**.
- Mức ảnh hưởng thực tế với backtest core có thể thấp, nhưng nếu dùng web UI/upload ảnh thì cần vá/theo dõi.

Đây không phải full SCA; chỉ là kiểm tra mẫu.

### P2 — Rủi ro prompt injection / data exfiltration

- Agent đọc web/news/tài liệu, gọi tool, chạy code.
- Nếu dùng với dữ liệu nội bộ hoặc API key, prompt injection từ nội dung ngoài có thể dẫn tới tool call ngoài ý muốn.
- `SECURITY.md` đã cảnh báo đúng, nhưng không biến agent thành môi trường an toàn cho dữ liệu nhạy cảm.

---

## 5. Đánh giá theo gate của dự án

| Gate | Kết quả | Ghi chú |
|---|---|---|
| License code rõ | **Đạt** | MIT; NOTICE đầy đủ cho Qlib/font |
| Data rights rõ | **Không đạt** | Yahoo/yfinance chưa có quyền; local data chưa có |
| Không phụ thuộc paid API | **Đạt một phần** | Có thể dùng Yahoo free, nhưng không ổn định/không có SLA |
| Backtest HOSE realistic | **Không đạt** | Thiếu liquidity, cash settlement, full fees, official reference data |
| HNX/UPCoM/derivatives | **Không đạt** | Chỉ HOSE cash equity |
| Security đủ cho dữ liệu nhạy cảm | **Không đạt** | Agent + generated code + network; chỉ nên dùng isolated |
| Repo ổn định để pin | **Không đạt** | Beta, commit hàng ngày, surface lớn |
| Có test cho rule VN | **Đạt một phần** | Test tốt nhưng toàn synthetic/mock; chưa có golden data HOSE |
| Có thể thí điểm trong sandbox | **Có điều kiện** | Container, local data, không LLM key, không broker |

---

## 6. Nên dùng repo này thế nào?

### Không nên

- Không dùng làm “source of truth” cho rule HOSE.
- Không dùng để kết luận chiến lược có lãi.
- Không dùng live/paper trading với broker thật.
- Không chạy agent với API key, dữ liệu SSI, hoặc dữ liệu nội bộ trên máy cá nhân.
- Không copy nguyên engine vào dự án mà chưa kiểm chứng rule/chi phí.

### Có thể

1. **Đọc code và test** để học cách mô hình tick/lot/band/settlement.
2. **Dùng làm secondary cross-check**: nếu dự án tự viết engine, so kết quả trên cùng một dataset HOSE daily.
3. **Thí điểm có kiểm soát**:
   - container riêng, không mount home, không secrets;
   - chỉ dùng local CSV/Parquet có quyền;
   - chỉ HOSE daily;
   - đặt `vn_settlement_bars=3` để thận trọng;
   - thêm liquidity cap và full fee stack bên ngoài;
   - so với baseline độc lập (buy-and-hold, engine tự viết, hoặc dữ liệu official);
   - ghi rõ đây là “exploratory”, không phải validated.

### Nếu chỉ muốn học

Đọc theo thứ tự:

1. `agent/backtest/engines/vietnam_equity.py`
2. `agent/tests/test_vietnam_equity_engine.py`
3. `agent/tests/test_vietnam_backtest_smoke.py`
4. `agent/backtest/loaders/registry.py` phần `vietnam_equity`
5. `SECURITY.md` phần generated backtest code

Sau đó **tự viết lại** rule trong code của dự án, kèm citation chính thức; không copy nguyên trạng.

---

## 7. Việc cần làm trước khi cân nhắc dùng

1. **Quyền dữ liệu bằng văn bản** cho nguồn sẽ dùng (Yahoo/SSI/local vendor), gồm research, backtest, cache, derived data và chia sẻ nội bộ.
2. **Đối chiếu rule HOSE** với văn bản chính thức: tick, lot, band, T+2, odd lot, first-day/special sessions.
3. **Golden dataset HOSE** có ngày, mã, giá raw, corporate actions; so engine với một baseline độc lập.
4. **Bổ sung liquidity model**: ADV cap, volume participation, market impact, zero-volume bar cho VN.
5. **Bổ sung cash settlement** cho tiền bán; không cho dùng tiền chưa về.
6. **Bổ sung full fee stack**: broker + exchange + VSDC + clearing + thuế; itemized, có ngày hiệu lực.
7. **Security review**: pin commit, SBOM, OSV full, chạy trong container không secrets, không network trừ data loader.
8. **Xác nhận lại T+2**: test hiện tại có thể sớm nửa phiên; dùng 3 bar hoặc chứng minh bằng rule chính thức.

Chỉ sau các bước trên mới có thể nâng trạng thái từ “reference-only” lên “conditional candidate”.

---

## 8. Nguồn chính

- Repo: https://github.com/HKUDS/Vibe-Trading/tree/47e1b89f3c5428e65f332a5e3d38603f652bc783
- License: https://github.com/HKUDS/Vibe-Trading/blob/main/LICENSE
- NOTICE: https://github.com/HKUDS/Vibe-Trading/blob/main/NOTICE
- Package metadata: https://github.com/HKUDS/Vibe-Trading/blob/main/pyproject.toml
- VN engine: https://github.com/HKUDS/Vibe-Trading/blob/main/agent/backtest/engines/vietnam_equity.py
- VN tests:
  - https://github.com/HKUDS/Vibe-Trading/blob/main/agent/tests/test_vietnam_equity_engine.py
  - https://github.com/HKUDS/Vibe-Trading/blob/main/agent/tests/test_vietnam_backtest_smoke.py
  - https://github.com/HKUDS/Vibe-Trading/blob/main/agent/tests/test_composite_vietnam_rules.py
- Data routing: https://github.com/HKUDS/Vibe-Trading/blob/main/agent/backtest/loaders/registry.py
- Yahoo loader: https://github.com/HKUDS/Vibe-Trading/blob/main/agent/backtest/loaders/yahoo_loader.py
- Base engine: https://github.com/HKUDS/Vibe-Trading/blob/main/agent/backtest/engines/base.py
- Security: https://github.com/HKUDS/Vibe-Trading/blob/main/SECURITY.md
- Docker: https://github.com/HKUDS/Vibe-Trading/blob/main/Dockerfile
- OSV advisory: https://osv.dev/vulnerability/GHSA-rr9w-vmjp-9cg9

---

## 9. Trạng thái ghi nhận

- **Đã xem:** code, test, license, NOTICE, pyproject, registry, loader, base engine, SECURITY, Dockerfile, một phần README/changelog.
- **Chưa làm:** clone, cài, chạy, fetch dữ liệu, kiểm chứng rule pháp lý, pentest, full SCA.
- **Kết luận lưu:** reference-only; không promote; không live.
