# Kết quả mô phỏng 1 tuần (5 phiên) — HPG, bot SMA 5/20

- Chạy 500 kịch bản synthetic (seed 1..500), mỗi kịch bản 269 phiên (300 phiên, bắt đầu từ index 30).
- Thời gian chạy: 113.8 giây. DB :memory:, không gọi mạng, không đụng dữ liệu thật.
- Mỗi kịch bản: vốn 10.000.000 ₫, phí mua/bán 0,15%, thuế bán 0,1%, T+2, biên ±7%, bước giá như app.

## 1) Toàn kỳ 269 phiên

| Chỉ số | Trung bình | Trung vị | Nhỏ nhất → Lớn nhất | P5 / P95 | % kịch bản lỗ / lãi |
|---|---|---|---|---|---|
| Bot SMA 5/20 | -0.33% | -0.28% | -8.41% → 9.32% | -5.24% / 4.90% | 54.0% / 41.8% |
| Mua-nắm-giữ HPG (phí mua) | 4.66% | 3.47% | -32.95% → 53.73% | -16.15% / 29.00% | 41.4% / 58.6% |

- Bot thắng mua-nắm-giữ: **36.0%** kịch bản.
- Drawdown tối đa trung bình: -3.35% (xấu nhất -10.34%).
- Số lệnh khớp/kịch bản: trung bình 11.0 (nhỏ nhất 0, lớn nhất 23).
- Phí+thuế trung bình/kịch bản: 57.385 ₫
- Trạng thái token cuối: {'wounded': 265, 'dead': 9, 'alive': 226}

## 2) 1 tuần = 5 phiên (gộp mọi cửa sổ 5 phiên trượt)

| Chiến lược | Trung bình | Trung vị | Nhỏ nhất → Lớn nhất | P5 / P95 | % tuần lỗ / lãi |
|---|---|---|---|---|---|
| Bot SMA 5/20 (nav) | -0.01% | 0.00% | -2.59% → 2.86% | -0.68% / 0.70% | 25.9% / 22.1% |
| Mua-nắm-giữ (giá, chưa phí) | 0.10% | 0.00% | -8.88% → 9.24% | -3.48% / 3.74% | 46.9% / 49.9% |

- Tổng số cửa sổ 5 phiên: **132.500** (bot) / **132.500** (mua-giữ).

## 3) Riêng tuần đầu tiên sau khi bắt đầu (5 phiên đầu)

| Chiến lược | Trung bình | Trung vị | Nhỏ nhất → Lớn nhất | P5 / P95 | % lỗ / lãi |
|---|---|---|---|---|---|
| Bot SMA 5/20 | -0.00% | 0.00% | -0.79% → 1.11% | -0.14% / 0.01% | 6.6% / 5.8% |
| Mua-nắm-giữ | 0.66% | 0.57% | -5.35% → 7.08% | -3.19% / 4.06% | 37.2% / 59.6% |

## Ghi chú
- Dữ liệu synthetic theo seed (random walk + chu kỳ sin), không phải giá thật; kết quả chỉ để hiểu hành vi chiến lược trong simulator, không phải dự báo thị trường.
- Kết quả chi tiết từng seed: `data/week_test_result.json`.
