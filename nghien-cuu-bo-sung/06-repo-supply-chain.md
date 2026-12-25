# 06 - Repo Supply-Chain Gate (Static): `bt` và `backtesting.py`

**Ngày truy cập:** 2026-12-24 (Asia/Ho_Chi_Minh context của workspace; kiểm tra tĩnh từ môi trường hiện tại)  
**Phạm vi:** static supply-chain gate only. **Không clone full repo, không cài đặt, không chạy code, không gọi market-data API, không gửi credentials.**  
**Nguồn cho phép dùng:** `raw.githubusercontent.com`, `github.com`, `pypi.org`, `api.osv.dev` (và GitHub API endpoints để kiểm tra accessibility; ghi mã lỗi).  
**Bối cảnh đọc trước (không chỉnh sửa):** `ke-hoach.md`, `lich-su-tiep-tuc.md`, `repo-shortlist-static.md`, `review-checklist-vn-data-backtest.md`, `nguon-hoc-thuat-backtest-methodology.md` (mục 5).

## 1) Audit table

| Repo | Evidence (URL) | License / obligations | Build/install hooks | Network/secrets signals | Data fixtures | Gate |
|---|---|---|---|---|---|---|
| `pmorissette/bt` (v1.4.1) | LICENSE: https://raw.githubusercontent.com/pmorissette/bt/master/LICENSE ; pyproject: https://raw.githubusercontent.com/pmorissette/bt/master/pyproject.toml ; Makefile: https://raw.githubusercontent.com/pmorissette/bt/master/Makefile ; workflow: https://raw.githubusercontent.com/pmorissette/bt/master/.github/workflows/build.yaml ; workflows API: https://api.github.com/repos/pmorissette/bt/contents/.github/workflows | MIT. Obligations: giữ copyright notice + permission notice trong "all copies or substantial portions"; phần mềm cung cấp "AS IS", không warranty/liability. Không có nghĩa vụ copyleft/network-source như AGPL. | Build backend `hatchling` + `hatch-cython`; requires `Cython>=0.29.25`, `setuptools`. Wheel hook build Cython target `*/core.py` (`bt/core*.so/.pyd/.dylib` artifacts). Makefile có `uv pip install .` / `.[develop]`, `python -m build`, `cibuildwheel`, `twine upload`. Install/build-from-source có thể thực thi build backend/Cython/native toolchain. | Workflow `.github/workflows/build.yaml` (200) dùng actions pin SHA (checkout/setup/cpp/upload-artifact/codecov/publish-unit-test-result). Có `secrets.CODECOV_TOKEN` cho codecov action; `permissions` giới hạn (`contents: read`, `checks: write`, `pull-requests: write`). Không thấy `curl|wget` lạ, không thấy exfil command; nhưng CI vẫn chạy install (`make develop`) và build wheels trên runner (network đến package registries/actions là bình thường). | Không thấy CSV/parquet/fixture/sample data trong repo tree scan qua GitHub tree API (163 blobs; filter csv/parquet/data/fixture/sample không match). README dùng synthetic prices; ffn có thể dùng external data ở runtime nhưng không phải bundled fixture được kiểm tra ở đây. | **CONDITIONAL** (không pass để cài/chạy ngay). |
| `kernc/backtesting.py` (PyPI 0.6.6 / repo master) | LICENSE: https://raw.githubusercontent.com/kernc/backtesting.py/master/LICENSE.md ; setup: https://raw.githubusercontent.com/kernc/backtesting.py/master/setup.py ; pyproject: https://raw.githubusercontent.com/kernc/backtesting.py/master/pyproject.toml ; CI: https://raw.githubusercontent.com/kernc/backtesting.py/master/.github/workflows/ci.yml ; deploy docs: https://raw.githubusercontent.com/kernc/backtesting.py/master/.github/workflows/deploy-docs.yml ; deploy script: https://raw.githubusercontent.com/kernc/backtesting.py/master/.github/deploy-gh-pages.sh ; doc build: https://raw.githubusercontent.com/kernc/backtesting.py/master/doc/build.sh | AGPL-3.0-or-later. Main obligations: copyleft cho modified/covered works; khi convey phải cung cấp Corresponding Source theo AGPL; giữ notices/license. **Section 13 (network interaction):** nếu bạn sửa Program và phiên bản sửa của bạn cho người dùng tương tác từ xa qua mạng máy tính, bạn phải "prominently offer" cơ hội nhận Corresponding Source của phiên bản sửa, cung cấp access qua network server miễn phí bằng phương thức chuẩn. Section 13 cũng cho phép link/combine với work GPLv3 thành combined work (phần covered vẫn theo AGPL, phần GPLv3 giữ GPLv3). Warranty/disclaimer sections 15-17. | `setup.py` dùng `setuptools` + `setuptools_scm`/`setuptools_git` trong `setup_requires` (install-time hook surface cũ); package data included. Không thấy Cython/native extension build trong setup.py, nhưng sdist/install path vẫn thực thi setup code. `doc/build.sh` thực thi notebooks (`jupyter-nbconvert --execute`) khi build docs. | `ci.yml` (200) pin actions SHA; chạy `pip install` từ PyPI/pre-release và chạy tests/docs build. `deploy-docs.yml` (200) **không pin SHA** (`actions/checkout@v4`, `actions/setup-python@v5`, `actions/cache@v4`) => supply-chain drift risk; dùng `secrets.GITHUB_TOKEN` đưa vào env `GH_PASSWORD` và gọi `.github/deploy-gh-pages.sh`. `deploy-gh-pages.sh` clone/push bằng URL có token `https://kernc:$GH_PASSWORD@github.com/$GITHUB_REPOSITORY.git` (secret exposure risk nếu script/context bị thay đổi). `doc/build.sh` chạy notebook execute, có network link checking bằng `curl`, và khi release chèn Google Analytics/AdSense scripts vào HTML. Tránh chạy deploy/docs-release workflow trong môi trường nhạy cảm. | Bundled test data: `backtesting/test/GOOG.csv`, `EURUSD.csv`, `BTCUSD.csv` (đọc từ `backtesting/test/__init__.py`, 200). Provenance comments: GOOG daily NASDAQ:GOOG 2004-2013; EURUSD hourly 2017-04 to 2018-02; BTCUSD monthly 2012-2024. **Không thấy license/terms cho data files** trong code/manifest scan; AGPL code license không tự cấp quyền data. Cần xác nhận quyền sử dụng/redistribution cho sample data trước khi đóng gói/chia sẻ. | **CONDITIONAL/FAIL for uncontrolled use** (FAIL nếu mục đích cần license tương thích non-AGPL hoặc cần network service mà không đáp ứng AGPL §13; CONDITIONAL chỉ cho local isolated evaluation sau gate deps/sandbox/data rights). |

## 2) Dependency / version table

Latest versions lấy từ PyPI JSON API ngày 2026-12-24.

| Package | Role / repo | Declared range (source) | Latest PyPI version (2026-12-24) | Requires-Python (PyPI) | Notes |
|---|---|---|---:|---|---|
| `bt` | target repo | `version=1.4.1` (pyproject) | 1.4.1 | >=3.9 | https://pypi.org/pypi/bt/json |
| `ffn` | bt runtime | `>=1.1.2` | 1.4.1 | >=3.9 | Unpinned minimum; old minimum can resolve differently. https://pypi.org/pypi/ffn/json |
| `pyprind` | bt runtime | `>=2.11` | 2.11.3 | (not declared) | https://pypi.org/pypi/pyprind/json |
| `tqdm` | bt runtime | `>=4` | 4.70.2 | >=3.10 | Very wide range. https://pypi.org/pypi/tqdm/json |
| `hatchling` | bt build backend | required in build-system | (not queried) | - | Build/install surface; pin before any build. |
| `hatch-cython` | bt build hook | required in build-system | (not queried) | - | Executes Cython build hook. |
| `Cython` | bt build | `>=0.29.25` | (not queried) | - | Native build toolchain; unpinned range. |
| `setuptools` | bt build / btpy setup | required in build-system / setup | (not queried) | - | Build/install surface. |
| `backtesting` | target repo | `0.6.6` on PyPI | 0.6.6 | >=3.9 | https://pypi.org/pypi/backtesting/json |
| `numpy` | backtesting runtime | `>=1.17.0` | 2.5.5 | >=3.12 | Range allows very old vulnerable minimums; latest has higher Python floor. https://pypi.org/pypi/numpy/json |
| `pandas` | backtesting runtime | `>=0.25.0, !=0.25.0` | 3.1.2 | >=3.11 | Wide range. https://pypi.org/pypi/pandas/json |
| `bokeh` | backtesting runtime | `>=3.0.0, !=3.0.*, !=3.2.*` | 3.10.2 | >=3.12 | Range excludes some 3.0/3.2 but still broad. https://pypi.org/pypi/bokeh/json |
| `setuptools_git` | backtesting setup_requires | unpinned | (not queried) | - | Install-time dependency hook. |
| `setuptools_scm` | backtesting setup_requires | unpinned | (not queried) | - | Install-time dependency hook. |

## 3) Advisory status (OSV / GitHub)

### OSV API queries (https://api.osv.dev/v1/query) — 2026-12-24

| Package | Version queried | HTTP status / result | Vuln IDs (from response) | Interpretation |
|---|---:|---|---|---|
| bt | 1.4.1 | HTTP 200, vulns=0 | [] | No OSV vulns returned for this exact package/version query; not proof of no issues. |
| ffn | 1.1.2 | HTTP 200, vulns=0 | [] | No OSV vulns returned for this exact query. |
| ffn | 1.4.1 | HTTP 200, vulns=0 | [] | No OSV vulns returned for this exact query. |
| PyPrind | 2.11.3 | HTTP 200, vulns=0 | [] | No OSV vulns returned for this exact query. |
| tqdm | 4.70.2 | HTTP 200, vulns=0 | [] | No OSV vulns returned for this exact query. |
| backtesting | 0.6.6 | HTTP 200, vulns=0 | [] | No OSV vulns returned for this exact query. |
| numpy | 1.17.0 | HTTP 200, vulns=6 | GHSA-5545-2q6w-2gh6, GHSA-6p56-wp2h-9hxr, GHSA-f7c7-j99h-c22f, GHSA-fpfv-jqm9-f5jm, PYSEC-2021-856 (+1 more not listed) | **Risk signal:** minimum-allowed range can select vulnerable versions. Must pin/adjudicate. |
| pandas | 0.25.0 | HTTP 200, vulns=1 | PYSEC-2020-73 | Minimum-allowed range can select vulnerable version. |
| bokeh | 3.0.0 | HTTP 200, vulns=2 | GHSA-793v-589g-574v, PYSEC-2026-1223 | Minimum-allowed range can select vulnerable version. |

### GitHub advisory / Dependabot checks (2026-12-24)

| Check | URL | Result | Status |
|---|---|---|---|
| GitHub advisories for `bt` (pip) | https://api.github.com/advisories?ecosystem=pip&affects=bt | HTTP 200, body `[]` | Query accessible but empty result; **inconclusive as “no advisories”** (coverage/query semantics limited). |
| GitHub Dependabot alerts for `pmorissette/bt` | https://api.github.com/repos/pmorissette/bt/dependabot/alerts?per_page=1 | HTTP 401, `{"message":"Requires authentication","status":"401"}` | **Inconclusive** (auth required). |
| GitHub advisories for `backtesting` (pip) | https://api.github.com/advisories?ecosystem=pip&affects=backtesting | HTTP 200, body `[]` | Query accessible but empty result; **inconclusive as “no advisories”**. |
| GitHub Dependabot alerts for `kernc/backtesting.py` | https://api.github.com/repos/kernc/backtesting.py/dependabot/alerts?per_page=1 | HTTP 401, `{"message":"Requires authentication","status":"401"}` | **Inconclusive** (auth required). |

**Advisory conclusion:** OSV exact-version queries executed (200). No OSV IDs returned for queried target package versions (`bt 1.4.1`, `backtesting 0.6.6`) and some queried dep versions, but minimum versions allowed by `backtesting.py` ranges (`numpy 1.17.0`, `pandas 0.25.0`, `bokeh 3.0.0`) have OSV vulnerabilities. GitHub Dependabot is **inconclusive** (401). GitHub advisory search returned 200/empty for selected package names but is **not sufficient** to conclude absence of advisories. Transitive deps and all allowed versions were **not** exhaustively queried.

## 4) Sample/fixture data license check

| Repo | Evidence | Finding |
|---|---|---|
| `bt` | Repo tree API scan https://api.github.com/repos/pmorissette/bt/git/trees/master?recursive=1 (2026-12-24, 163 blobs; no csv/parquet/fixture/sample match). README https://raw.githubusercontent.com/pmorissette/bt/master/README.md mentions synthetic prices and ffn. | No bundled sample data file identified in static scan. External market data fetched via user code/deps (if any) would have separate rights/terms; not covered by MIT code license. |
| `backtesting.py` | `backtesting/test/__init__.py` https://raw.githubusercontent.com/kernc/backtesting.py/master/backtesting/test/__init__.py ; data files https://raw.githubusercontent.com/kernc/backtesting.py/master/backtesting/test/GOOG.csv , https://raw.githubusercontent.com/kernc/backtesting.py/master/backtesting/test/EURUSD.csv , https://raw.githubusercontent.com/kernc/backtesting.py/master/backtesting/test/BTCUSD.csv ; MANIFEST.in https://raw.githubusercontent.com/kernc/backtesting.py/master/MANIFEST.in | Bundled CSV fixtures exist with provenance comments (GOOG NASDAQ 2004-2013, EURUSD hourly 2017-04/2018-02, BTCUSD monthly 2012-2024) but **no explicit data license/permission terms** found. Do **not** inherit AGPL code license as data redistribution/usage permission. Treat as rights-unverified before redistribution/commercial/research use beyond minimal local testing. |

## 5) Proposed minimal locked versions / SBOM / sandbox conditions

### Minimal lock proposal (before any sandbox run)

**`bt` (candidate local eval only):**
- Pin exact `bt==1.4.1` from reviewed source/tag/commit (record commit SHA before use).
- Pin runtime deps to reviewed exact versions (example baseline: `ffn==1.4.1`, `pyprind==2.11.3`, `tqdm==4.70.2`) only after transitive SBOM + OSV/registry review.
- Pin build deps (`hatchling`, `hatch-cython`, `Cython`, `setuptools`, wheel) to exact versions; prefer prebuilt wheel from trusted artifact after checksum/signature/provenance review over source build in sensitive env.
- Generate SBOM (CycloneDX/SPDX) from the exact locked environment before install; store SBOM + hashes.

**`backtesting.py` (candidate local eval only):**
- Pin exact `backtesting==0.6.6` and reviewed commit SHA.
- Pin runtime to exact, non-minimum versions that satisfy constraints and pass advisory review (do **not** use minimums `numpy 1.17.0`, `pandas 0.25.0`, `bokeh 3.0.0` given OSV hits). Candidate baseline needs compatibility test in disposable sandbox: `numpy`/`pandas`/`bokeh` exact versions selected by resolver but explicitly reviewed.
- Remove/avoid `setup_requires` install-time fetch behavior where possible; use modern build isolation with pinned build deps.
- Generate SBOM from lockfile/wheel; record hashes.

### Sandbox checklist (must pass before any run)

- [ ] Disposable VM/container; no production credentials, no SSH keys, no cloud tokens, no personal data mounts.
- [ ] Network-restricted by default (deny egress except package index mirror if explicitly approved); no market-data API calls.
- [ ] Use pinned lockfile/SBOM and immutable artifact hashes; no floating ranges.
- [ ] For `bt`: prefer vetted prebuilt wheel; if building from source, allow only controlled toolchain and review Cython/build hooks.
- [ ] For `backtesting.py`: do not run `doc/build.sh` release path, do not execute notebooks from untrusted edits, do not run deploy scripts, do not expose `GITHUB_TOKEN`.
- [ ] Run as non-root user; read-only mount source; writable scratch only.
- [ ] Capture logs, installed package list, and file diff; destroy sandbox after test.
- [ ] Data rights gate: only use synthetic or explicitly licensed local data; do not redistribute bundled fixtures without rights confirmation.

## 6) Gate decision

| Repo | Decision | Reasons |
|---|---|---|
| `bt` | **CONDITIONAL** | MIT license is clear/permissive (attribution/notice retention required) but does not guarantee safety. Static signals show native build surface (Cython/hatch-cython) and unpinned runtime/build deps. OSV exact-version queries for `bt 1.4.1` and selected deps returned 200/no vulns, but this is not exhaustive; Dependabot 401 and GitHub advisory query inconclusive for absence. No bundled sample data found in tree scan. May proceed only in disposable network-restricted sandbox with pinned lock/SBOM and vetted artifact/source after legal/data review. |
| `backtesting.py` | **FAIL (for production/networked/shared use as-is) / CONDITIONAL (local isolated eval only)** | AGPL-3.0 imposes copyleft and §13 network-source obligation for modified network-interactive versions. Deploy/docs workflow has supply-chain signals (unpinned actions in deploy-docs.yml, token-in-git-URL deploy script, notebook execution and network link checks in docs build). Dependencies unpinned; OSV shows vulnerable minimum-allowed versions for numpy/pandas/bokeh. Bundled GOOG/EURUSD/BTCUSD fixtures have no explicit data license. Only local isolated evaluation may be considered after pinning non-vulnerable deps, SBOM/advisory review, data-rights confirmation, and no deploy/docs-release paths. |

## 7) Evidence log (URLs + access date)

All accessed 2026-12-24:
- https://raw.githubusercontent.com/pmorissette/bt/master/LICENSE (HTTP 200)
- https://raw.githubusercontent.com/pmorissette/bt/master/pyproject.toml (HTTP 200)
- https://raw.githubusercontent.com/pmorissette/bt/master/Makefile (HTTP 200)
- https://raw.githubusercontent.com/pmorissette/bt/master/.github/workflows/build.yaml (HTTP 200)
- https://api.github.com/repos/pmorissette/bt/contents/.github/workflows (HTTP 200)
- https://api.github.com/repos/pmorissette/bt/git/trees/master?recursive=1 (HTTP 200, scanned)
- https://raw.githubusercontent.com/pmorissette/bt/master/README.md (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/LICENSE.md (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/setup.py (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/pyproject.toml (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/.github/workflows/ci.yml (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/.github/workflows/deploy-docs.yml (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/.github/deploy-gh-pages.sh (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/doc/build.sh (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/backtesting/test/__init__.py (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/backtesting/test/GOOG.csv (HTTP 200, header inspected)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/backtesting/test/EURUSD.csv (HTTP 200, header inspected)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/backtesting/test/BTCUSD.csv (HTTP 200, header inspected)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/MANIFEST.in (HTTP 200)
- https://raw.githubusercontent.com/kernc/backtesting.py/master/README.md (HTTP 200)
- https://pypi.org/pypi/bt/json (HTTP 200)
- https://pypi.org/pypi/ffn/json (HTTP 200)
- https://pypi.org/pypi/pyprind/json (HTTP 200)
- https://pypi.org/pypi/tqdm/json (HTTP 200)
- https://pypi.org/pypi/backtesting/json (HTTP 200)
- https://pypi.org/pypi/numpy/json (HTTP 200)
- https://pypi.org/pypi/pandas/json (HTTP 200)
- https://pypi.org/pypi/bokeh/json (HTTP 200)
- https://api.osv.dev/v1/query (HTTP 200 for all queried pairs listed above)
- https://api.github.com/advisories?ecosystem=pip&affects=bt (HTTP 200, empty array)
- https://api.github.com/repos/pmorissette/bt/dependabot/alerts?per_page=1 (HTTP 401)
- https://api.github.com/advisories?ecosystem=pip&affects=backtesting (HTTP 200, empty array)
- https://api.github.com/repos/kernc/backtesting.py/dependabot/alerts?per_page=1 (HTTP 401)

## 8) Limits / not done

- Không clone full repo, không chạy `pip install`, không chạy tests/build, không import package.
- Không tạo SBOM thực tế từ môi trường cài đặt (chỉ đề xuất).
- Không audit transitive dependency graph đầy đủ.
- Không query OSV cho mọi version trong range; chỉ kiểm tra một số exact versions (targets + minimums/selected).
- Không xác nhận quyền dữ liệu market/fixture ngoài bằng chứng tĩnh trong repo.
