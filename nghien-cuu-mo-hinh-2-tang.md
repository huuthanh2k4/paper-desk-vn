# Nghiên cứu: mô hình 2 tầng (học có giám sát + học tăng cường) cho Paper Desk

Ngày: 25/12/2026. Trạng thái: **chỉ nghiên cứu, chưa code**.

## 1. Mục tiêu và ràng buộc

- Mục tiêu: cải thiện tỷ lệ thắng/lãi so với bot SMA 5/20 hiện tại, bằng cách kết hợp model học có giám sát (dự báo tín hiệu) và học tăng cường (ra quyết định mua/bán).
- Dữ liệu hiện có: thị trường tổng hợp 8 mã, 300 phiên, seed 42; chưa có dữ liệu thị trường thật.
- Phần cứng: CPU (torch CPU), không GPU; sklearn 1.6.1, LightGBM 4.6.0, XGBoost 3.4.1, gymnasium đã có; chưa có stable-baselines3 (cài bằng pip, miễn phí).
- Nguyên tắc: free-first; không dùng API trả phí; LLM không được tự quyết định mua/bán hay tính PnL; không broker/tiền thật.
- Đánh giá phải tránh nhìn trước tương lai, tránh chọn cấu hình trên tập test, báo cáo cả kết quả xấu.

## 2. Nguồn đánh giá cao đã xem (lọc bỏ repo/bài ít sao, ít vote)

### 2.1. GitHub
- **AI4Finance-Foundation/FinRL** (~17,4k sao): framework RL tài chính phổ biến nhất; có ensemble PPO/A2C/DDPG, rolling window, nhiều tutorial.
- **wangshub/RL-Stock** (~3,8k sao): DQN cho cổ phiếu Trung Quốc, code đơn giản dễ tham khảo.
- **charliedream1/ai_quant_trade** (~6,9k sao): nền tảng tổng hợp ML/DL/RL, nhiều ví dụ.
- **TorchTrade/torchtrade** (~431 sao): framework RL modular (PPO, DQN, offline RL...).
- **StateOfTheArt-quant/sharpe** (51 sao): framework hợp nhất supervised + RL; ít sao nhưng đúng ý tưởng, chỉ tham khảo khái niệm.
- Đã bỏ qua: `Hybrid-CLSTM` (1 sao), `Automated-Stock-Trading-Bot` (0 sao) — không đủ độ tin cậy theo yêu cầu.

### 2.2. Kaggle (bài có vote/medal cao)
- **Deep Reinforcement Learning for Trading** (franoisgeorgesjulien, ~135 upvote, bronze medal): PPO + MLP policy, 5000 nến giờ, 834 lệnh, 456 thắng / 377 thua, PnL 20.002,99.
- **AlphaAdept: Beating Market with RL**: PPO bằng Stable-Baselines3 + Gymnasium, có phần kiểm thử agent.
- **Deep Reinforcement Learning with Stock Trading** (phamtheanh97): ensemble PPO + A2C + DDPG + SAC + TD3.
- **Deep Reinforcement Learning for Stock Trading from Scratch** (FinRL tutorial): pipeline chuẩn raw data → feature engineering → môi trường → train → backtest.

### 2.3. Bài báo / kỹ thuật
- **FinRL ensemble (Yang et al., ICAIF 2020)**: PPO/A2C/DDPG, cứ 3 tháng retrain, validate 3 tháng chọn agent Sharpe cao nhất, giao dịch quý sau. Kết quả trên DJIA: Sharpe 2,81, lợi nhuận năm 52,61%, drawdown tối đa 7,09% (train 2009–giữa 2020, test giữa 2020–giữa 2021).
- **FinRL Contest 2023/2024 ensemble**: ensemble nhiều agent (PPO/SAC/DDPG) giảm drawdown tối đa tới 4,17% và tăng Sharpe tới 0,21 so với agent đơn; nhờ chạy song song nhiều môi trường.
- **Data Cross-Segmentation for Improved Generalization in RL Based Algorithmic Trading** (CMU + Kenanga, 2023): pipeline 2 tầng GRU dự báo → PPO quyết định; điểm quan trọng nhất: **tập train của model dự báo và tập train của RL phải không trùng nhau**; chia dữ liệu thành các khối (quarters/halves) rồi để model dự báo học trên khối này và dự báo trên khối khác cho RL học. Khi dùng toàn bộ dữ liệu, RL overfit và test Sharpe giảm dần; cross-segmentation theo quý có generalization tốt nhất. Kể cả có phí giao dịch 0,1%, chỉ phương án quarters và second-half giữ được Sharpe test dương (quanh 0,2).
- **Ensemble RL through Classifier Models** (Xiong, 2025/2026): kết hợp nhiều RL agent + classifier (SVM, decision tree, logistic regression) bằng bỏ phiếu/ngưỡng phương sai. Ensemble **thường** tốt hơn nhưng **có điều kiện**: DJ30 best Sharpe 0,8532; SSE50 2,4693; HSTech10 chỉ 1,9893 so với SAC đơn 1,9675. Nhạy với ngưỡng τ, nhóm classifier, cặp RL agent và thị trường.
- **TFJ-DRL** (2020) và **MSF-DRL** (2022): huấn luyện đồng thời/iterative supervised + RL hoặc trích đặc trưng LSTM/CNN rồi đưa vào RL; tốn compute hơn, để giai đoạn sau.
- **Outperforming algorithmic trading RL systems: A supervised approach** (2022): có trường hợp model supervised (ResNet-LSTM actor) thắng RL — vì vậy luôn phải so sánh với supervised-only.
- **Bailey & López de Prado, The Deflated Sharpe Ratio** (2014) và **Advances in Financial Machine Learning** (2018): cảnh báo backtest overfitting khi thử nhiều cấu hình; dùng purging/embargo cho nhãn nhiều phiên và CPCV/walk-forward; báo cáo số lần thử (trials) và Sharpe sau khi chiết khấu.

## 3. Các cách làm hiệu quả rút ra

1. **Hai tầng tách dữ liệu (ưu tiên)**: model dự báo học trên tập A, xuất xác suất trên tập B; RL học trên tập B; test trên tập C. Không cho model dự báo và RL học cùng một dữ liệu.
2. **Ensemble model dự báo**: nhiều seed/mô hình, lấy trung bình xác suất + độ lệch chuẩn/entropy làm thước đo bất định.
3. **PPO là lựa chọn ổn định nhất** cho RL trading theo nhiều nguồn; A2C/DDPG hoặc DQN làm baseline/ensemble. State nên gồm cả xác suất dự báo + vị thế + tiền mặt + PnL + khả năng bán (T+2).
4. **Reward phải tính phí/thuế/slippage**, phạt drawdown hoặc turnover; nếu không RL sẽ học lướt nhiều để hack reward.
5. **Action space đơn giản trước**: `{gửi lệnh mua 1 lô, gửi lệnh bán toàn bộ, giữ}`; chỉ mở rộng nếu cần.
6. **Rolling retrain/validation**: FinRL dùng cửa sổ 63 phiên train/63 phiên validate; với dữ liệu ngắn của Paper Desk cần cửa sổ nhỏ hơn (ví dụ 60 train / 20 validate / 20 test mỗi seed).
7. **Classifier/gating**: chỉ cho RL mua khi xác suất tăng vượt ngưỡng (trừ biên phí), hoặc ensemble có trọng số; nhưng không kỳ vọng đây là "phép màu" — bài classifier ensemble cho thấy lợi ích phụ thuộc dữ liệu.
8. **Luôn có baseline**: mua-nắm-giữ, SMA 5/20, random, supervised-only, RL-only, hai tầng, gating. Nếu hai tầng không thắng được baseline trên seed chưa thấy thì kết luận là không cải thiện.

## 4. Thiết kế đề xuất cho Paper Desk (chưa triển khai)

### Dữ liệu và đặc trưng
- 8 mã, 300 phiên; bắt đầu giao dịch index 30 → 269 phiên.
- Đặc trưng mỗi mã (20–40 chiều): lợi suất 1/3/5/10/20 phiên, tỷ lệ giá so với SMA 5/10/20/50/100, độ biến động 5/10/20, RSI 3/6/14/30, MACD/histogram, Bollinger %B, ATR, z-score khối lượng, thân/râu nến, chênh lệch open-close, biến động thị trường chung.
- Nhãn: lợi suất 5 phiên tới. Vì phí+thuế+slippage khứ hồi ~0,5–0,7%, dùng 3 lớp: giảm / trung tính (trong biên chi phí) / tăng; hoặc hồi quy lợi suất.
- Chuẩn hóa theo thời gian (chỉ dùng dữ liệu quá khứ), không dùng z-score toàn bộ chuỗi.

### Tầng 1 — Học có giám sát (free)
- Ứng viên: `HistGradientBoostingClassifier` / LightGBM / LogisticRegression / RandomForest.
- Ensemble 5 seed, hiệu chỉnh xác suất (Platt/isotonic) trên validation; đầu ra: P(giảm), P(trung tính), P(tăng), entropy và độ bất đồng giữa các model.
- Chỉ giữ 1 mô hình/siêu tham số cuối dựa trên validation; không tune trên test.

### Tầng 2 — Học tăng cường (free)
- **PPO** (stable-baselines3, miễn phí) với MLP nhỏ `[64, 64]`; baseline thêm DQN hoặc A2C.
- State: đặc trưng thị trường đã chọn + xác suất tín hiệu từ tầng 1 + vị thế hiện tại (số cổ, giá vốn, PnL tạm) + tiền mặt khả dụng + cổ khả dụng (T+2) + tỷ trọng vốn.
- Action: `0 = giữ`, `1 = gửi mua 1 lô`, `2 = gửi bán toàn bộ` (khớp phiên sau theo đúng engine hiện tại).
- Reward: thay đổi NAV sau phí/thuế/slippage; có thể trừ thêm phạt drawdown/turnover; episode 269 phiên.
- Kết hợp với tầng 1: (a) RL nhận xác suất làm input; (b) gating: chỉ cho phép mua khi P(tăng) > ngưỡng và bán khi P(giảm) > ngưỡng; (c) ensemble/gating có trọng số; (d) RL-only để so sánh.
- Lưu ý chi phí CPU: PPO nhỏ chạy được trên CPU nhưng cần nhiều seed và nhiều bước; dự kiến chỉ train trên tập seed nhỏ (ví dụ 20–50 seed) và đánh giá trên 100–200 seed giữ lại.

### Chia dữ liệu và đánh giá
- Chia theo seed: train 1–300, validation 301–400, test 401–500 (không đụng test đến cuối).
- Trong mỗi seed, dùng tỷ lệ thời gian: train 60% đầu, validation 20% tiếp, test 20% cuối; purge/embargo ≥ 5 phiên quanh ranh giới vì nhãn nhìn 5 phiên tới.
- Với RL: áp dụng cross-segmentation: model dự báo train trên khối A, dự báo trên khối B; RL train trên B; test trên C. Không dùng cùng khối cho cả hai tầng.
- Chỉ số: NAV cuối trung bình/trung vị, % kịch bản lãi/lỗ/hòa, Sharpe (theo phiên, annualized), Sortino, Calmar, drawdown tối đa, số lệnh, phí+thuế, win rate, exposure; khoảng tin cậy bootstrap; Deflated Sharpe với số cấu hình đã thử.
- Tiêu chí thành công đề xuất: trên test (seed chưa thấy), trung bình dương và thắng SMA 5/20 + mua-nắm-giữ, drawdown không tệ hơn, DSR ≥ 0,95; nếu không đạt thì báo cáo trung thực là chưa cải thiện.

## 5. Rủi ro và lý do không nên code vội

- **Dữ liệu tổng hợp không có tín hiệu thật**: random walk + chu kỳ sin; model có thể học luôn chu kỳ của generator. Kết quả chỉ xác nhận pipeline, không chứng minh hiệu quả thị trường thật. Muốn có ý nghĩa phải có dữ liệu thị trường thật (đang chờ user đồng ý + nguồn/license).
- **Overfitting**: 269 phiên/seed là rất ít so với 20+ năm dữ liệu của bài CMU; thử nhiều cấu hình dễ chọn nhầm "kết quả may mắn". Vì vậy bắt buộc báo cáo số trial, dùng DSR, purge/embargo, và test nhiều seed.
- **RL không ổn định**: khác seed train có thể ra kết quả khác nhau; cần ensemble nhiều seed.
- **Sai lệch phân phối giữa tầng 1 và tầng 2**: nếu prediction trên train quá tốt so với test, RL học "giả định lạc quan"; cross-segmentation giảm rủi ro này.
- **Reward hacking**: RL có thể lướt nhiều để tối ưu reward; reward phải ròng chi phí và phạt turnover.
- **Tầng 1 có thể đã đủ tốt hơn RL**: bài 2022 cho thấy supervised có thể thắng RL; luôn so sánh.
- **Ràng buộc thị trường VN**: T+2, lô 100, biên ±7%, không bán khống; simulator đã có các quy tắc này, RL environment phải dùng đúng ledger hoặc mô phỏng tương đương.

## 6. Các model miễn phí chia việc

| Việc | Công cụ miễn phí |
|---|---|
| Model dự báo tầng 1 | scikit-learn, LightGBM, XGBoost (CPU) |
| RL tầng 2 | stable-baselines3 (PPO/A2C/DQN), Gymnasium, torch CPU |
| Tối ưu siêu tham số | Optuna (miễn phí, chạy local) |
| Backtest/đánh giá | numpy, pandas, scipy, sklearn metrics; script tự viết |
| Tài liệu/test boilerplate | LLM miễn phí/local nếu cần, chỉ viết code/test, không ra quyết định giao dịch |
| Không dùng | API trả phí, broker, dữ liệu chưa có license |

## 7. Việc tiếp theo (chờ user chốt)

1. Chuyển tài liệu này thành kế hoạch triển khai chi tiết (file, hàm, thứ tự thử nghiệm, tiêu chí dừng) — vẫn chưa code.
2. Hoặc chờ có dữ liệu thị trường thật rồi mới thiết kế lại đặc trưng/nhãn cho phù hợp.
