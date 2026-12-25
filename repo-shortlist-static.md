# Ứng viên repo quant — khảo sát tĩnh ban đầu

**Trạng thái:** ĐỢI KIỂM TRA. Nội dung dưới đây gồm research metadata và static review source-level một phần (`bt`, `backtesting.py`); chưa clone/cài/chạy repo nào. Advisory checks inconclusive; không coi license hay CI là chứng minh an toàn. Chưa chọn repo cuối.

## Repo ứng viên

| Repo | License code cần biết | Hướng phù hợp | Nút thắt/ghi chú |
|---|---|---|---|
| [backtesting.py](https://github.com/kernc/backtesting.py) | AGPL-3.0 (LICENSE đầy đủ, §13 network-use obligation) | MVP đơn giản trên OHLCV ngày | Source-level audit thấy deps unpinned, GitHub advisory 404 và OSV lookup chưa làm được; docs workflow chạy notebooks/network, tránh trong smoke test. Local isolated test có thể sau khi exact deps/advisories được chọn; data rights chưa rõ; chưa chạy |
| [bt](https://github.com/pmorissette/bt) | MIT (LICENSE được agent đọc trực tiếp) | Danh mục và tái cân bằng định kỳ | Source-level audit đọc LICENSE/pyproject/Makefile/workflows; deps ranges chưa pin, advisory inconclusive, Cython/native build. Chỉ conditional sandbox; data rights chưa rõ, chưa chạy |
| [vectorbt](https://github.com/polakowo/vectorbt) | GitHub metadata `NOASSERTION`; LICENSE.md được báo cáo có Apache 2.0 + Commons Clause, cần đọc toàn văn/phạm vi version | Vectorized research/parameter sweeps | Không mô tả là Apache thuần; chưa legal review điều khoản PRO/Commons Clause, chưa audit deps/advisories/hooks; dữ liệu Yahoo không được cấp quyền nhờ repo |
| [QuantConnect Lean](https://github.com/QuantConnect/Lean) | Apache-2.0 | Event-driven backtest, nền tảng lớn | Cồng kềnh hơn MVP; dữ liệu trong repo có license riêng chưa rõ; không có adapter Việt Nam xác minh |
| [Microsoft Qlib](https://github.com/microsoft/qlib) | MIT | ML quant research | Data provider chính thức bị tạm tắt theo research agent; từng dataset cần license riêng; artifacts/config local phải coi như code |
| [Zipline Reloaded](https://github.com/stefan-jansen/zipline-reloaded) | Apache-2.0 | Học event-driven/bundles | Agent audit ghi release 3.2.1 ngày 25-10-2026; “maintenance mode” chưa được xác nhận, không nên khẳng định; WIKI rights chưa xác minh |
| [NautilusTrader](https://github.com/nautechsystems/nautilus_trader) | LGPL-3.0 (README còn khai báo thành phần MPL-2.0) | Event/tick engine cho nhu cầu nâng cao | Phiên bản được xem là v2 RC; quá nặng cho daily OHLCV MVP |
| [pysystemtrade](https://github.com/pst-group/pysystemtrade) | GPL-3.0 | Systematic futures/cost/risk architecture | Không tối ưu cho cổ phiếu spot; CSV sample theo báo cáo đã cũ; cần dữ liệu VN futures có quyền |
| [qstrader](https://github.com/mhallsmoore/qstrader) | MIT (agent ghi, chờ primary audit sâu) | Tách signal/portfolio/risk/broker | Cần xác minh bảo trì, data fixtures, cách cài và độ phù hợp hiện tại |
| [qf-lib](https://github.com/quarkfin/qf-lib) | Apache-2.0 (agent ghi, chờ primary audit sâu) | Modular/event-driven | Chưa xác minh chi tiết phiên bản, data/license, requirements và hoạt động bảo trì |
| [quantjourney-bt](https://github.com/QuantJourneyOrg/quantjourney-bt) | Apache-2.0 (agent ghi, chờ primary audit sâu) | Research packets/auditable workflow | Repo mới/ít độc lập xác nhận; cần audit nguồn, dependency và sample data |
| [quool](https://github.com/ppoak/quool) | GitHub metadata `NOASSERTION`; LICENSE file và phạm vi chưa xác minh toàn văn | Broker/data/strategy framework, thiên A-share theo mô tả | Agent audit ghi release v0.3 năm 2022 dù commit mới hơn; không chốt MIT hoặc ưu tiên trước khi xác minh license và broker/data terms |

## Shortlist sơ bộ — chưa phải quyết định cuối

1. **bt** — ứng viên đầu có điều kiện nếu phạm vi là portfolio/rebalance: MIT theo repo/GitHub metadata và audit agent ghi release v1.4.1 (10-10-2026). Cần legal review license, dependency/advisory/install-hook audit và đánh giá semantics; không có nghĩa data rights được giải quyết.
2. **backtesting.py** — ứng viên nếu muốn OHLCV daily đơn giản và chấp nhận AGPL-3.0 sau legal review. Cần cùng các kiểm tra dependency/hooks và data rights.
3. **Qlib** — chỉ khi mục tiêu ML được xác định; provider/dataset status và rights cần kiểm tra.

Đây là thứ tự nghiên cứu, không phải phê duyệt dùng/cài đặt. `vectorbt` GitHub trả NOASSERTION và license có Commons Clause theo file cần review; không coi là Apache thuần. Chưa có repo nào được duyệt chạy.

Mọi framework vẫn cần tự triển khai/kiểm tra: lịch giao dịch, phiên, lot/tick, biên độ, phí, thuế, T+2, corporate actions, survivorship, partial/no fill. Các yếu tố này phải xác minh với nguồn chính thức Việt Nam.

## Nguồn primary đã đối chiếu trong phiên

- backtesting.py license: https://raw.githubusercontent.com/kernc/backtesting.py/master/LICENSE.md (AGPL-3.0; §13 network-use clause); packaging: https://raw.githubusercontent.com/kernc/backtesting.py/master/setup.py; CI: https://raw.githubusercontent.com/kernc/backtesting.py/master/.github/workflows/ci.yml. Docs deploy executes notebooks/network checks and deploy script uses `GH_PASSWORD`; avoid these paths in any smoke test.
- bt license: https://github.com/pmorissette/bt/blob/master/LICENSE (MIT); package/build: https://github.com/pmorissette/bt/blob/master/pyproject.toml; Makefile: https://github.com/pmorissette/bt/blob/master/Makefile; build workflow: https://github.com/pmorissette/bt/blob/master/.github/workflows/build.yaml
- vectorbt license: https://github.com/polakowo/vectorbt/blob/master/LICENSE.md (Apache 2.0 + Commons Clause); README: https://github.com/polakowo/vectorbt
- Lean license: https://github.com/QuantConnect/Lean/blob/master/LICENSE; getting-started data instructions: https://quantconnect.com/docs/v2/lean-cli/key-concepts/getting-started
- Qlib license: https://github.com/microsoft/qlib/blob/main/LICENSE; README/data prep: https://github.com/microsoft/qlib
- Backtrader license: https://github.com/mementum/backtrader/blob/master/LICENSE (GPL-3.0); bị loại khỏi shortlist chính vì tín hiệu bảo trì/compatibility cần kiểm tra.
- Repo dataset chưa được đánh giá đầy đủ ở vòng này; không kế thừa license code sang dữ liệu.

## Audit tĩnh sâu `bt` — chưa chạy

- Agent đọc trực tiếp [MIT LICENSE](https://github.com/pmorissette/bt/blob/master/LICENSE): cho phép use/modify/distribute/sell theo điều kiện giữ notice; cần legal review nếu phân phối.
- [`pyproject.toml`](https://github.com/pmorissette/bt/blob/master/pyproject.toml) khai `bt` 1.4.1, Python >=3.9; build backend Hatchling, yêu cầu hatch-cython, Cython>=0.29.25, setuptools; wheel hook build Cython target `*/core.py`, có thể tạo native `.so/.pyd/.dylib`.
- Runtime deps ranges không pin chính xác: `ffn>=1.1.2`, `pyprind>=2.11`, `tqdm>=4`; Makefile dùng `uv pip install .` hoặc `.[develop]`; build từ source thực thi build backend/Cython.
- Build workflow dùng GitHub Actions pin SHA và test/build; CI evidence không chứng minh dependency hiện tại an toàn.
- GitHub advisory endpoint trả 404, Dependabot endpoint 401; đây là **inconclusive**, không phải “không có advisory”. OSV query chưa hoàn tất.
- **Conditional pass** chỉ cho disposable, resource-limited, network-restricted sandbox không credentials/sensitive mounts; ưu tiên artifact đã build từ nguồn tin cậy. Môi trường hiện tại chưa được xác nhận đáp ứng boundary này, do đó chưa cài/chạy.

## Hạn chế kiểm tra còn lại

Chưa audit deps/advisories độc lập qua OSV/SBOM; chưa đọc toàn văn license của mọi candidate (đặc biệt vectorbt/quool `NOASSERTION`); chưa đánh giá data rights cho fixtures/sample/Yahoo/WIKI/provider. Các repo khác chưa được audit build/hooks sâu như `bt`. Chưa kiểm tra VN adapter/rules. Không repo nào đã chạy; không diễn giải bảng này thành “repo an toàn” hoặc “dữ liệu được phép dùng”.
