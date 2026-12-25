# Kết quả mô phỏng 1 năm (252 phiên) — HPG, bot SMA 5/20

- 500 kịch bản synthetic (seed 1..500), mỗi kịch bản 252 phiên giao dịch (~1 năm), DB :memory:, không gọi mạng.
- Vốn 10.000.000 ₫, phí 0,15%/lệnh, thuế bán 0,1%, T+2, biên ±7%.

## Bot SMA 5/20
- Tiền cuối trung bình: 9.952.370 ₫ → lỗ trung bình 47.630 ₫ (−0,48%)
- Trung vị: 9.963.493 ₫ → lỗ 36.507 ₫
- Thấp nhất: 9.129.114 ₫ (lỗ 870.886 ₫) · Cao nhất: 10.861.388 ₫ (lãi 861.388 ₫)
- P5/P95: 9.482.280 ₫ / 10.475.690 ₫
- 279 kịch bản lỗ / 199 lãi / 22 hòa
- Số lệnh khớp trung bình 10,4 (0–21); drawdown trung bình −3,23% (xấu nhất −10,34%)
- Phí+thuế trung bình 54.240 ₫
- Token cuối: 219 sống / 272 bị thương / 9 chết

## Mua-nắm-giữ HPG (cùng kỳ)
- Tiền cuối trung bình: 10.297.400 ₫ → lãi trung bình 297.400 ₫ (+2,97%)
- Trung vị: 10.167.738 ₫
- Thấp nhất: 7.085.060 ₫ · Cao nhất: 14.773.098 ₫
- 225 kịch bản lỗ / 275 lãi
- Bot thắng mua-nắm-giữ: 41,0% kịch bản

## Ghi chú
- Dữ liệu synthetic theo seed, không phải giá thật; không phải dự báo thị trường.
- Chi tiết: `data/year_test_result.json`.
