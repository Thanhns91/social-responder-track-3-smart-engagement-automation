# Bảng 3 · Smart Engagement Automation

LumaPlay có sẵn sự kiện đã phân tích và một số phản hồi AI. Hãy xây dựng quy trình quyết định khi nào được gửi phản hồi, khi nào cần người duyệt, bỏ qua hoặc chuyển chuyên trách. Mọi thao tác gửi đều chạy trên bộ mô phỏng.

[Đọc đề và yêu cầu M1–M4](DE_THI.md) · [Đề gốc trên Drive](https://docs.google.com/document/d/112ccbJ8lu9-YjyYP6b3eqBeOHpC8BUwm/edit?usp=drivesdk&ouid=117228288404188032702&rtpof=true&sd=true)

## Chạy thử

Dùng Python 3.8 trở lên. Từ thư mục repo, chạy:

```sh
python starter.py --limit 3
python -m unittest -v
```

Lệnh đầu đọc ba đầu vào thật dưới dạng JSON. Khi đã cài đặt hàm `process`, chạy `python starter.py --run --limit 3` để xem đầu ra của đội.

## Dữ liệu dùng cho bảng thi

| File CSV | Số dòng |
|---|---:|
| [Brand_Policy](data/Brand_Policy.csv) | 12 |
| [Automation_Policy](data/Automation_Policy.csv) | 12 |
| [Knowledge](data/Knowledge.csv) | 3,663 |
| [Social_Events](data/Social_Events.csv) | 1,700 |
| [Delivery_Simulator](data/Delivery_Simulator.csv) | 2,029 |

Dữ liệu trích từ các workbook trong thư mục Học Sinh của BTC. CSV dùng UTF-8, giữ tên cột, ô trống và thời gian GMT+7.

Các sự kiện đã lọc theo `RESPONSE_EVALUATED`. Nối các lần giao qua `message_id` rồi xét `delivery_attempt`; dùng simulator cho thao tác gửi.

## Bản nộp

Hoàn thành bốn mô-đun trong đề, bổ sung kiểm thử nghiệp vụ và hướng dẫn chạy API hoặc dashboard. Chuẩn bị demo trực tiếp với ba ca BTC chọn.

[Hướng dẫn kết nối HKT của BTC](https://docs.google.com/document/d/1xjhNESDRJasYP-oxp3lHQFMjfT-BTvKX/edit).

Workbook tham chiếu: [Films](https://drive.google.com/file/d/12NgRmltAJ3hVwlmQBdt1bzlEH_yBdmj5/view?usp=drivesdk) · [Activity](https://docs.google.com/spreadsheets/d/1LnE3dHFiOa8kiAUtEg812qaZGXVby0pH/edit?usp=drivesdk&ouid=117228288404188032702&rtpof=true&sd=true)
