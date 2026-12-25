# 05 — SSI Fast Connect: điều khoản / quyền sử dụng dữ liệu (data rights)

**Ngày lập:** 24/12/2026  
**Người lập:** subagent nghiên cứu (đọc tài liệu công khai)  
**Trạng thái:** ĐỢI KIỂM TRA / CHƯA CÓ XÁC NHẬN BẰNG VĂN BẢN TỪ SSI. Không phải tư vấn pháp lý.

## Phạm vi và phương pháp

- **Đã đọc trực tiếp (webfetch, không API, không đăng ký, không credentials):**
  - EN Terms: https://developers.ssi.com.vn/en/term-condition
  - VI Terms: https://developers.ssi.com.vn/vi/term-condition
  - Terms of Use & Environments: https://developers.ssi.com.vn/en/docs/getting-started/terms-and-environments
  - FAQ Service Overview: https://developers.ssi.com.vn/en/docs/faq/service-overview
  - Registration: https://developers.ssi.com.vn/en/docs/getting-started/registration
- **Bối cảnh dự án đã đọc:** `ke-hoach.md`, `lich-su-tiep-tuc.md`, `tai-lieu-tai-chinh-va-nguon-du-lieu.md` (mục 2, 4), `review-checklist-vn-data-backtest.md`, `huong-dan-thuc-hanh-paper-only.md`.
- **Không làm:** không gọi API SSI, không tải dữ liệu, không đăng ký, không gửi credentials/thư, không suy đoán quyền ngoài văn bản đọc được.

## 1) Bảng trích dẫn điều khoản và đánh giá (permitted / unclear / prohibited)

Ghi chú: "Permitted" chỉ khi văn bản cho phép rõ ràng cho mục đích cụ thể. "Prohibited" khi văn bản cấm rõ. "Unclear" khi văn bản không nói tới hoặc có xung đột/thiếu chi tiết. Quyền sử dụng dữ liệu phải được SSI xác nhận bằng văn bản cho đúng bối cảnh.

| # | Nguồn / Mục | Trích dẫn nguyên văn (EN / VI) | Đánh giá | Áp dụng cho use-case dự án |
|---|---|---|---|---|
| 1 | Terms §1 (EN) https://developers.ssi.com.vn/en/term-condition | EN: “"Fast Connect API" is the communication protocols that allows Client to integrate to get market information and/or place orders to SSI's core trading systems. Customers who have registered to use Fast Connect API service can use the service-related support tools provided by SSI from time to time.” | **Unclear (phạm vi dữ liệu)** | Xác nhận có "market information" và "place orders"; không mô tả loại dữ liệu market info, quyền lưu trữ/phái sinh/phân phối. |
| 2 | Terms §1 (VI) https://developers.ssi.com.vn/vi/term-condition | VI: “Dịch vụ Fast Connect API là bộ giao thức kết nối cho phép Khách hàng tích hợp để nhận thông tin thị trường và/hoặc chuyển lệnh giao dịch vào hệ thống đặt lệnh của SSI. Khách hàng đăng ký sử dụng dịch vụ FastConnect API có thể sử dụng các công cụ hỗ trợ giao dịch liên quan đến dịch vụ này do SSI cung cấp theo từng thời kỳ.” | **Unclear** | Tương đương EN; không bổ sung quyền dữ liệu. |
| 3 | Terms §2 (EN/VI) | EN: “Client using the Fast Connect API service are responsible for keeping provided APIs and information secure.” VI: “Khách hàng sử dụng dịch vụ Fast Connect API có trách nhiệm bảo mật các thông tin xác thực (khóa bí mật) và các thông tin được cung cấp qua API.” | **Permitted with obligation / Unclear boundary** | Bảo mật credentials và thông tin nhận qua API là nghĩa vụ. Không nói rõ "thông tin được cung cấp qua API" được lưu bao lâu, ở đâu, ai được truy cập nội bộ. |
| 4 | Terms §3, gạch đầu dòng 1-3 (EN) | EN: “Any access/transaction to/on the Client's trading account through the API provided by SSI to the Client or other identifiers provided by SSI to the Client shall be considered a Client's access and transaction.” “The Client places a trading order and is responsible for the accuracy of the order as well as the result of the transaction.” “The Client is responsible for the transactions made from orders placed through this method.” | **Permitted (theo điều kiện đăng ký/trading) / Rủi ro cao** | Xác nhận API có thể tác động tài khoản thật. Dự án này **không** đặt lệnh thật; chỉ coi là rủi ro cần chặn kỹ thuật. |
| 5 | Terms §3 (VI) tương ứng | VI: “Bất cứ hành động truy cập/giao dịch nào vào/trên tài khoản giao dịch của Khách hàng thông qua API do SSI cung cấp cho Khách hàng hoặc các yếu tố định danh khác do SSI cung cấp cho Khách hàng đều được coi là Khách hàng truy cập và giao dịch.” “Khách hàng đặt lệnh giao dịch và chịu trách nhiệm về tính chính xác của lệnh đặt cũng như kết quả giao dịch.” “Khách hàng chịu trách nhiệm về các giao dịch được thực hiện từ các lệnh được đặt thông qua phương thức này.” | **Permitted (trading, có trách nhiệm) / Rủi ro cao** | Khớp EN. |
| 6 | Terms §3 — **cấm cung cấp API info cho người khác** (EN) | EN: “Client is not allowed to provide API information to anyone.” | **Prohibited** | Cấm cung cấp "API information" cho bất kỳ ai. Ranh giới "anyone" có bao gồm contractor/cloud operator/hỗ trợ kỹ thuật không được nêu rõ → phải hỏi SSI. |
| 7 | Terms §3 — **cấm cung cấp API info cho người khác** (VI) | VI: “Khách hàng không được cung cấp thông tin xác thực (khóa bí mật) API cho bất kỳ đối tượng nào khác.” | **Prohibited (credentials) / narrower wording** | Bản VI ở bullet này nói rõ "thông tin xác thực (khóa bí mật) API" (hẹp hơn EN "API information"). **Khác biệt ngôn ngữ quan trọng**: phải xin SSI xác nhận bản nào chi phối và phạm vi "API information". |
| 8 | Terms §3 — **mục đích sử dụng + cấm bên thứ ba + gốc/xử lý** (EN) | EN: “Information received from the API is for the Client's securities trading purposes only. Client is not allowed to use for other purposes, not allowed to provide any third party, whether part or all the information, original or processed information.” | **Prohibited (ngoài trading purpose; cung cấp bên thứ ba; gốc hoặc đã xử lý)** | Đây là chặn cứng nhất. "Securities trading purposes only" có thể không bao gồm research/backtest/paper-trading/ML training nếu SSI diễn giải hẹp. "Original or processed information" tạo rủi ro cho derived data/features/labels/snapshots chia sẻ. |
| 9 | Terms §3 — **mục đích sử dụng + cấm bên thứ ba + gốc/xử lý** (VI) | VI: “Thông tin nhận được từ API chỉ phục vụ cho mục đích giao dịch chứng khoán của Khách hàng. Khách hàng không được sử dụng cho mục đích khác, không được cung cấp cho bên thứ ba bất kỳ dù là một phần hay toàn bộ thông tin, thông tin nguyên gốc hay đã được xử lý.” | **Prohibited** | Khớp EN; xác nhận "một phần hay toàn bộ", "nguyên gốc hay đã được xử lý". |
| 10 | Terms §4.1 Term and Renewal (EN) | EN: “The Fast Connect API service has a default validity period of one (01) year from the activation date.” “To ensure service continuity, the system will automatically send a reminder notification to the registered email address fourteen (14) days prior to the service expiration date.” “Customers may confirm renewal online via SSI's notification to continue using the Service without interruption. Any subsequent renewal period, if approved by SSI, shall be one (01) year from the expiration date of the preceding term.” | **Unclear cho data retention** | Đây là thời hạn **dịch vụ**, không phải thời hạn được **lưu giữ dữ liệu**. Không có câu nào cho phép giữ cache/raw/derived sau khi hết hạn/chấm dứt. |
| 11 | Terms §4.1 (VI) | VI: “Dịch vụ FastConnect API có thời hạn hiệu lực mặc định là 01 (một) năm kể từ thời điểm kích hoạt.” “Nhằm đảm bảo tính liên tục của giao dịch, hệ thống sẽ thực hiện gửi thông báo nhắc nhở tự động qua Email đăng ký vào thời điểm 14 (mười bốn) ngày trước khi dịch vụ hết hạn.” “Khách hàng có thể thực hiện xác nhận gia hạn trực tuyến tại thông báo của SSI để tiếp tục sử dụng Dịch vụ mà không làm gián đoạn kết nối. Thời gian gia hạn của các lần kế tiếp nếu được SSI chấp thuận sẽ là 01 năm kể từ ngày hết hạn của thời hạn hiệu lực trước đó.” | **Unclear cho data retention** | Khớp EN. |
| 12 | Terms §4.2 Auto suspension (EN/VI) | EN: “If the system does not record any connection signal or transaction from the Customer's API identifier for a continuous period of ninety (90) days, the service will be set to a Temporarily Suspended status.” VI: “Nếu hệ thống không ghi nhận bất kỳ tín hiệu kết nối hoặc giao dịch nào từ định danh API của Khách hàng trong vòng 90 (chín mươi) ngày liên tục, dịch vụ sẽ được chuyển sang trạng thái Tạm ngừng hoạt động.” | **Operational constraint / Unclear** | Ảnh hưởng vận hành (có thể bị tạm ngừng nếu không kết nối 90 ngày). Không cấp quyền dữ liệu; không nói quyền giữ data khi bị tạm ngừng. |
| 13 | Terms §4.3 Service Termination (EN) | EN: “SSI reserves the right to discontinue providing this service to the Customer at its sole discretion at any time without prior notice.” | **Rủi ro chấm dứt cao / Unclear hậu chấm dứt** | SSI có quyền chấm dứt đơn phương, không báo trước. Không nêu nghĩa vụ xóa/được giữ dữ liệu đã nhận. |
| 14 | Terms §4.3 (VI) | VI: “SSI có quyền ngừng cung cấp dịch vụ này cho Khách hàng theo quyết định của SSI bất cứ khi nào cần thiết mà không cần phải thông báo cho Khách hàng.” | **Rủi ro chấm dứt cao / Unclear** | Khớp EN. |
| 15 | Terms of Use & Environments — UAT/Production (https://developers.ssi.com.vn/en/docs/getting-started/terms-and-environments) | “UAT (User Acceptance Testing): A testing environment for development and integration. Simulated data; trades do not affect real accounts.” “UAT environment details will be announced once the environment is ready for customer trials.” | **Unclear (UAT availability)** | UAT là dữ liệu mô phỏng (nếu có). Không xác nhận UAT đã sẵn sàng cho khách hàng; không xác nhận quyền dùng dữ liệu UAT cho research/backtest. |
| 16 | Terms of Use & Environments — Data limits | “OHLCV daily: From the security's first trading date. OHLCV intraday (1m, 5m, 15m, 30m, 1h): Last 1 year. CSV file download: Download link valid for 30 minutes.” | **Unclear (quyền lưu sau tải)** | Mô tả khả năng kỹ thuật/giới hạn. Link CSV hết hạn 30 phút không phải giấy phép lưu trữ dài hạn; không nói được phép cache bao lâu. |
| 17 | Terms of Use & Environments — Trading orders warning | “Trading orders placed via the API are real orders that directly affect your securities account. Thoroughly test your logic before deploying to production.” | **Operational warning** | Củng cố chặn live trading trong dự án. |
| 18 | FAQ Service Overview (https://developers.ssi.com.vn/en/docs/faq/service-overview) | “SSI currently does not charge for the FastConnect API service.” “Registration and activation happen entirely through the Developer Portal...” “UAT ... SSI will notify you once the UAT environment is ready for use.” | **Unclear / conflict with Registration page** | "Không thu phí" không phải quyền sử dụng dữ liệu. FAQ nói đăng ký online qua portal; Registration page nói liên hệ chi nhánh/hotline và email kích hoạt 2–4 giờ làm việc → mâu thuẫn quy trình, cần SSI xác nhận. |
| 19 | Registration (https://developers.ssi.com.vn/en/docs/getting-started/registration) | “Visit an SSI branch/transaction office or contact hotline 1900545471 to register for the FastConnect API service.” “You will receive an activation confirmation email within 2-4 business hours” “Read and agree to the [Terms of Service](/en/term-condition)” | **Unclear process** | Quy trình mâu thuẫn với FAQ; không bổ sung data rights. |

### Đánh giá theo use-case (tóm tắt)

| Use-case | Đánh giá | Lý do từ văn bản | Cần SSI xác nhận bằng văn bản |
|---|---|---|---|
| Nhận market info qua API cho mục đích giao dịch chứng khoán của chính Client | **Có thể được phép nếu đã đăng ký/được cấp quyền và tuân thủ Terms** | §1, §3 cho phép nhận market info / mục đích giao dịch chứng khoán. | Phạm vi "securities trading purposes" có bao gồm pre-trade research nội bộ của chính Client không. |
| Lưu/cache raw data local để phục vụ giao dịch của chính Client | **Unclear** | §2 yêu cầu bảo mật thông tin nhận qua API; §4.1 chỉ nói thời hạn dịch vụ; không có điều khoản retention/cache/deletion. | Có được cache không, bao lâu, mã hóa/kiểm soát truy cập, phải xóa khi hết hạn/chấm dứt không. |
| Research/backtest nội bộ (không đặt lệnh) | **Unclear / rủi ro cao** | §3 giới hạn "securities trading purposes only" (EN) / "chỉ phục vụ cho mục đích giao dịch chứng khoán của Khách hàng" (VI). Backtest có thể bị coi là "other purposes". | Có coi quantitative research/backtest/paper-trading nội bộ là phục vụ mục đích giao dịch của Client không; điều kiện nào. |
| Dùng dữ liệu để tạo derived data/features/indicators/model signals | **Unclear / rủi ro cao** | §3 cấm dùng cho mục đích khác; cấm cung cấp bên thứ ba "original or processed information" / "thông tin nguyên gốc hay đã được xử lý". "Processed/đã xử lý" có thể bao trùm derived. | Derived features/labels/model outputs có bị xem là "processed information" bị hạn chế không; có được giữ nội bộ không. |
| Lưu historical snapshots/DB nội bộ dài hạn | **Unclear** | Không có quyền lưu trữ rõ; §4.3 cho phép chấm dứt bất cứ lúc nào. | Retention period, backup, deletion upon termination/suspension. |
| Chia sẻ raw/processed cho contractor/cloud/vendor/đội ngoài | **Prohibited / rất rủi ro** | §3 EN: "not allowed to provide API information to anyone" và "not allowed to provide any third party..." §3 VI: cấm cung cấp khóa bí mật cho đối tượng khác; cấm cung cấp bên thứ ba thông tin nguyên gốc/đã xử lý. | Có ngoại lệ cho nhà thầu xử lý dữ liệu thay mặt Client (processor) với NDA/DPA không; ai chịu trách nhiệm. |
| Chia sẻ aggregate/anonymized dataset hoặc công bố kết quả có thể tái tạo dữ liệu | **Unclear / rủi ro cao** | §3 cấm cung cấp bên thứ ba "part or all... original or processed information". Không có ngoại lệ aggregate/anonymized. | Aggregate/anonymized/summary statistics có bị coi là processed information không; tiêu chuẩn ẩn danh/an toàn. |
| Publication (blog/paper/report) có kèm bảng số liệu trích từ API | **Unclear / rủi ro cao** | Có thể bị xem là cung cấp "part... of the information" cho bên thứ ba hoặc dùng ngoài mục đích trading. | Có được công bố số liệu tổng hợp/đồ thị không; cần attribution/approval trước không. |
| Dùng cho paper trading/simulated trading nội bộ | **Unclear** | Mục đích "trading" có thể được hiểu là giao dịch thật; paper trading không phải giao dịch thật nhưng có thể hỗ trợ quyết định giao dịch. | SSI có coi paper/simulated trading là nằm trong mục đích giao dịch chứng khoán của Client không. |
| Dùng cho sản phẩm/dịch vụ cung cấp tín hiệu cho người khác | **Prohibited** | Vượt "trading purposes only" của Client và cung cấp thông tin/xử lý cho bên thứ ba. | Không nên theo đuổi nếu không có giấy phép thương mại/redistribution riêng bằng văn bản. |
| Dùng dữ liệu UAT mô phỏng cho dev/test | **Unclear** | UAT có dữ liệu mô phỏng; "ready for customer trials" chưa được công bố. Terms không cấp quyền rõ cho UAT data. | UAT có sẵn không; quyền lưu/log/share dữ liệu mô phỏng; có phản ánh production không. |

## 2) Khác biệt EN/VI và mâu thuẫn cần làm rõ

1. **§3 bullet về "API information" (EN) vs "khóa bí mật" (VI):** EN cấm cung cấp "API information to anyone" (rộng). VI cấm cung cấp "thông tin xác thực (khóa bí mật) API..." (hẹp hơn). Cần SSI xác nhận bản điều khoản nào chi phối và phạm vi thực tế.
2. **Registration flow conflict:** FAQ nói đăng ký/activate online qua Developer Portal; Registration page nói liên hệ chi nhánh/hotline 1900545471, email kích hoạt 2-4 giờ làm việc, ký hợp đồng điện tử. Terms/FAQ cũng nói UAT sẽ thông báo khi sẵn sàng.
3. **"No fee" ≠ data rights:** FAQ nói "does not charge..." nhưng không cấp quyền lưu trữ/redistribute/derived use.
4. **Service term ≠ data retention:** §4.1 là thời hạn dịch vụ 1 năm; không phải quyền giữ data 1 năm.

## 3) Bản nháp thư xin xác nhận (KHÔNG GỬI)

### 3A. Tiếng Việt (email/công văn ngắn)

**Chủ đề:** Đề nghị SSI xác nhận bằng văn bản phạm vi sử dụng dữ liệu FastConnect API cho mục đích nghiên cứu/backtest nội bộ

Kính gửi: Bộ phận FastConnect / Pháp chế / Phụ trách dữ liệu thị trường, Công ty Chứng khoán SSI,

Chúng tôi đang đánh giá việc sử dụng dịch vụ FastConnect API (tài liệu tham chiếu: Terms and Conditions for Fast Connect API Service Registration, mục 3, 4.1, 4.3). Để đảm bảo tuân thủ điều khoản, chúng tôi kính đề nghị SSI xác nhận bằng văn bản các nội dung sau trước khi lưu trữ hoặc sử dụng dữ liệu:

1. **Phạm vi mục đích:** "Mục đích giao dịch chứng khoán của Khách hàng" theo Điều 3 có bao gồm các hoạt động nội bộ sau không: (a) nghiên cứu định lượng, (b) backtest lịch sử, (c) paper/simulated trading, (d) xây dựng đặc trưng/tín hiệu nội bộ hỗ trợ quyết định giao dịch của chính Khách hàng?
2. **Lưu trữ/cache:** Khách hàng có được lưu/cache dữ liệu nhận từ API trên hệ thống nội bộ không? Nếu có: thời hạn lưu trữ tối đa, điều kiện bảo mật, và yêu cầu xóa khi hết hạn/tạm ngừng/chấm dứt dịch vụ (Điều 4.1, 4.2, 4.3)?
3. **Dữ liệu gốc/đã xử lý/derived:** Dữ liệu phái sinh (derived data), đặc trưng (features), chỉ báo, nhãn, kết quả mô hình, snapshot phục vụ backtest có bị xem là "thông tin nguyên gốc hay đã được xử lý" theo Điều 3 không? Việc lưu và sử dụng nội bộ các dữ liệu này có được phép không?
4. **Chia sẻ nội bộ/nhà thầu:** "Bên thứ ba/bất kỳ đối tượng nào" theo Điều 3 có bao gồm nhân sự nội bộ, nhà thầu, dịch vụ cloud/hosting/backup vận hành thay mặt Khách hàng không? Nếu có thể dùng nhà thầu/cloud, SSI yêu cầu điều kiện pháp lý/kỹ thuật nào (NDA/DPA, kiểm soát truy cập, logging, cấm tái sử dụng)?
5. **Tổng hợp/công bố:** Khách hàng có được công bố kết quả nghiên cứu dạng tổng hợp/ẩn danh (không lộ dữ liệu gốc/đã xử lý cấp bản ghi) không? Tiêu chuẩn "tổng hợp/ẩn danh" SSI chấp nhận là gì?
6. **Phạm vi dữ liệu và chất lượng:** SSI xác nhận giúp: (a) OHLCV là raw hay adjusted; (b) có corporate actions/dividend/split đầy đủ và lịch sử điều chỉnh; (c) có danh sách mã delisted/suspended và universe theo thời điểm (point-in-time) không; (d) chính sách revision/correction và timezone/SLA.
7. **Phạm vi truy cập/thuê bao:** Điều kiện cấp quyền UAT/Production cho tài khoản cá nhân/tổ chức; quota/rate limit; dữ liệu intraday/history; có phân biệt quyền market-data và trading; phí (nếu có).
8. **Xung đột ngôn ngữ:** Trong trường hợp khác biệt diễn đạt giữa bản tiếng Việt và tiếng Anh của Terms, bản nào là bản chi phối?

Chúng tôi cam kết không sử dụng dữ liệu ngoài phạm vi SSI cho phép, không chia sẻ dữ liệu/credentials cho bên thứ ba, và không kết nối giao dịch thật trong giai đoạn đánh giá.

Trân trọng,  
[Tên / Tổ chức]  
[Chức danh]  
[Email liên hệ]  
[Số điện thoại]  
[Ngày]

### 3B. English (short email/letter)

**Subject:** Request for written confirmation of permitted FastConnect API data use for internal research/backtesting

Dear SSI FastConnect / Legal / Market Data team,

We are evaluating SSI FastConnect API (reference: Terms and Conditions for Fast Connect API Service Registration, Sections 3, 4.1, 4.3). To ensure compliance, we kindly request SSI's written confirmation on the following points before storing or using any data:

1. **Purpose scope:** Does "securities trading purposes only" (Section 3) include the following internal activities: (a) quantitative research, (b) historical backtesting, (c) paper/simulated trading, and (d) building internal features/signals supporting the Client's own trading decisions?
2. **Storage/cache:** May the Client store/cache API-received data on internal systems? If yes: maximum retention period, security requirements, and deletion obligations upon service expiry/suspension/termination (Sections 4.1, 4.2, 4.3).
3. **Original/processed/derived data:** Are derived data, features, indicators, labels, model outputs, and backtest snapshots considered "original or processed information" under Section 3? May they be stored and used internally?
4. **Internal sharing/contractors:** Does "any third party/anyone" under Section 3 include internal staff, contractors, or cloud/hosting/backup providers acting on the Client's behalf? If processors are allowed, what legal/technical conditions apply (NDA/DPA, access controls, logging, no reuse)?
5. **Aggregation/publication:** May the Client publish aggregated/anonymized research results that do not expose record-level original/processed information? What anonymization/aggregation standard does SSI accept?
6. **Data scope and quality:** Please confirm: (a) whether OHLCV is raw or adjusted; (b) corporate actions/dividend/split coverage and adjustment history; (c) delisted/suspended symbols and point-in-time universe availability; (d) revision/correction policy and timezone/SLA.
7. **Access/subscription:** UAT/Production eligibility for individual/organizational accounts; quotas/rate limits; intraday/history access; market-data vs trading permission separation; fees (if any).
8. **Language precedence:** If there is any difference between Vietnamese and English Terms wording, which version prevails?

We commit not to use data beyond SSI-permitted scope, not to share data/credentials with third parties, and not to place live trades during evaluation.

Sincerely,  
[Name / Organization]  
[Title]  
[Contact email]  
[Phone]  
[Date]

## 4) Nguồn dữ liệu thay thế (license/terms sơ bộ)

Nguyên tắc: chỉ kết luận khi có trang license/terms chính thức. Không tải dữ liệu, không dùng thử API. "Có thể dùng" ở đây chỉ nói về tình trạng giấy phép/điều kiện tiếp cận đã quan sát, **không** phải phê duyệt dùng dữ liệu.

| Nguồn | Loại | Evidence (trang chính thức) | License/terms quan sát được | Đánh giá rủi ro | Kết luận sơ bộ |
|---|---|---|---|---|---|
| SSI FastConnect API | API chính thức (broker/exchange-connected vendor) | https://developers.ssi.com.vn/en/term-condition ; /vi/term-condition ; docs pages | Terms riêng; §3 giới hạn mục đích giao dịch chứng khoán, cấm cung cấp bên thứ ba thông tin gốc/đã xử lý (EN/VI có khác diễn đạt nhỏ). §4.1 term 1 năm; §4.3 chấm dứt bất kỳ lúc nào. | **Cao** cho research/backtest/derived/share nếu không có written confirmation. | **Chưa thể dùng cho dự án** cho đến khi SSI xác nhận bằng văn bản. |
| Vnstock (gói Python `vnstock`) | Thư viện/phân phối phần mềm + kết nối nguồn bên thứ ba | https://github.com/thinh-vu/vnstock ; https://raw.githubusercontent.com/thinh-vu/vnstock/main/LICENSE.md ; README trên repo | LICENSE.md (đọc 24/12/2026): "kho này... không còn chứa mã nguồn của sản phẩm hiện hành"; từ gen 5 dùng Rust core + Python interface, phát hành gói dựng sẵn theo giấy phép riêng; bản có hiệu lực tại https://vnstocks.com/onboard/giay-phep-su-dung ; "Giấy phép phần mềm Vnstock không cấp quyền sử dụng dữ liệu, nội dung, nhãn hiệu hoặc tài sản của nguồn bên thứ ba. Điều kiện của từng nguồn do người dùng tự kiểm tra và tuân thủ." Bản quyền 2022–2026 Vnstock, bảo lưu mọi quyền. README cũng nêu "không phải nhà cung cấp dữ liệu", "không cấp quyền sử dụng dữ liệu của bên thứ ba", khuyên không cài từ repo này. | **Cao** (license phần mềm riêng + không cấp quyền dữ liệu nguồn; repo cũ không còn source hiện hành). | **Không đưa vào shortlist dùng cho dữ liệu**. Chỉ có thể xem xét sau khi đọc license hiệu lực hiện hành và xác minh quyền dữ liệu từng nguồn riêng. |
| FiinGroup/FiinPro/FiinQuant (FiinPro X, API Datafeed, FiinQuant) | Dịch vụ dữ liệu thương mại có license | https://fiinpro.com/ ; https://fiinquant.vn/ ; https://fiingroup.vn/en/terms-and-conditions.html ; search result chỉ ra https://fiingroup.vn/TermsAndConditions có link "Terms and Conditions of FiinPro/FiinGate/FiinConnex/FiinTrade Click here to download" | Trang Terms & Conditions website chung (đọc được) chỉ là điều khoản sử dụng website, không phải data license. Trang FiinGroup/TermsAndConditions có các link T&C sản phẩm nhưng fetch trả 404 khi truy cập trực tiếp (không xác minh được nội dung). FiinPro/FiinQuant được mô tả là sản phẩm/dịch vụ thương mại (API/WebSocket/Datafeed, đăng ký/gói). | **Trung bình-cao** (thương mại, có vẻ có hợp đồng/điều khoản sản phẩm riêng nhưng chưa đọc được text license cụ thể). | **Chưa kết luận quyền dùng**. Có thể là ứng viên "được cấp phép" nếu ký hợp đồng đúng phạm vi (research/backtest/cache/derived), nhưng phải lấy và đọc T&C/contract cụ thể trước. |
| Vietstock DataFeed | Dịch vụ dữ liệu thương mại (API/Sync/Streaming) | https://datafeed.vietstock.vn/ ; https://dichvu.vietstock.vn/du-lieu-tai-chinh/datafeed---du-lieu-tai-chinh-tich-hop-chuyen-nghiep ; https://vietstock.vn/condition.htm (fetch không trả nội dung hữu ích) | Không tìm thấy license/terms datafeed công khai trong các trang đã fetch. Trang condition.htm không đọc được nội dung rõ ràng qua webfetch. Sản phẩm được bán theo yêu cầu ("Mua dữ liệu", liên hệ tư vấn). | **Trung bình-cao** (chưa có public data license; commercial). | **Chưa kết luận quyền dùng**. Cần xin điều khoản hợp đồng/data license bằng văn bản. |
| HOSE market data / index data | Sản phẩm dữ liệu chính thức sở | https://www.hsx.vn/en/dich-vu/cung-cap-thong-tin ; https://www.hsx.vn/vi/tin-tuc/hose-bieu-gia-dich-vu-cung-cap-thong-tin-tai-so-gdck-tp-hcm/2407149 ; Ground Rules PDF (snippet từ search) https://staticfile.hsx.vn/Uploads/UploadDocuments/2500747/20260929_QD736-SGDHCM_GROUND%20RULES%20FOR%20HOSE%20EQUITY%20INDICES.pdf | Trang cung cấp thông tin mô tả sản phẩm/phương thức giao (leased line/internet/vendor/email/FTP) và liên hệ bộ phận. Quyết định biểu giá 2407149 công bố giá theo loại feed/use. Ground Rules index (snippet thấy qua search): "All intellectual property rights... owned by VNX and HOSE... Any reproduction ... without prior consent ... prohibited..." (cần đọc full PDF). Không thấy public "research/backtest redistribution" license. | **Trung bình** cho dữ liệu chính thức nhưng quyền sử dụng/redistribution phải theo hợp đồng/chấp thuận HOSE/VNX. | **Chỉ dùng khi có hợp đồng/cấp phép chính thức đúng mục đích**. Không suy ra quyền redistribution từ việc có sản phẩm data feed. |
| VSDC | Cơ quan hạ tầng thị trường (bù trừ/lưu ký) | https://vsdc.vn/ (chưa đọc terms data) | Chưa kiểm tra trang điều khoản data. Dữ liệu nghiệp vụ thường có quy chế riêng. | **Unknown** | **Chưa kết luận** (chưa có evidence terms). |
| DNSE OpenAPI / các broker API khác | API broker/platform | Ví dụ docs public: https://developers.dnse.com.vn/docs/dnse/market-data (chỉ thấy docs kỹ thuật trong search snippet) | Chưa đọc terms/license. Docs kỹ thuật không phải data license. | **Unknown-Cao** | **Chưa kết luận**. Phải đọc terms riêng từng bên. |

## 5) Kết luận: có thể dùng gì ngay / chưa thể dùng gì

### Có thể dùng ngay (trong phạm vi đã có evidence)

- **Tài liệu công khai đã đọc** (Terms/FAQ/Registration/docs SSI, LICENSE/README Vnstock, trang mô tả sản phẩm Fiin/Vietstock/HOSE) để lập checklist và câu hỏi pháp lý.
- **Quy trình paper-only nội bộ** với dữ liệu đã có quyền rõ ràng (hiện **chưa có** nguồn nào trong dự án được xác nhận đủ quyền). Có thể chuẩn bị code/checklist nhưng không nạp dữ liệu chưa cleared.
- **Dữ liệu mẫu/synthetic do tự tạo** cho unit test logic (không phải dữ liệu thị trường lấy từ nguồn bị hạn chế).

### Chưa thể dùng (blocker)

- **SSI FastConnect data (mọi dạng: raw, cached, processed/derived, snapshot, feature, aggregate)** cho research/backtest/paper-trading/chia sẻ: **CHƯA ĐƯỢC PHÉP theo evidence hiện có** vì §3 giới hạn "securities trading purposes only" và cấm cung cấp bên thứ ba thông tin gốc/đã xử lý; không có xác nhận written cho research/backtest/retention/derived/contractor.
- **Gọi SSI API / tải / cache dữ liệu SSI**: bị chặn cho đến khi có written confirmation.
- **Vnstock làm nguồn data**: license phần mềm riêng; không cấp quyền dữ liệu bên thứ ba; repo không còn source hiện hành. Không dùng.
- **FiinPro/FiinQuant/Vietstock DataFeed/HOSE data feed**: chưa có văn bản license/contract phù hợp mục đích dự án được đọc/xác nhận → chưa dùng.
- **Chia sẻ cho contractor/cloud/LLM bên ngoài** bất kỳ dữ liệu nhận từ API có điều khoản như SSI: mặc định coi là bị cấm/rủi ro cao cho đến khi có ngoại lệ bằng văn bản.

### Hành động tiếp theo (không thực hiện trong task này)

1. Gửi thư xin xác nhận SSI (bản nháp ở mục 3) qua kênh chính thức; lưu phản hồi bằng văn bản.
2. Nếu SSI không cho phép research/backtest/derived/cache: tìm nguồn có hợp đồng data license rõ (FiinGroup/Vietstock/HOSE/VNX) cho đúng mục đích.
3. Với mọi nguồn được chọn: lưu license/contract, manifest quyền, retention, và mapping use-case → điều khoản.
4. Không promote bất kỳ data pipeline nào sang "hoàn thiện" khi chưa có rights + security + market-rules gates.
