# Bảng 3 · Smart Engagement Automation

LumaPlay có sẵn sự kiện đã phân tích và một số phản hồi AI. Hãy xây dựng quy trình quyết định khi nào được gửi phản hồi, khi nào cần người duyệt, bỏ qua hoặc chuyển chuyên trách. Mọi thao tác gửi đều chạy trên bộ mô phỏng.

[Đọc đề và yêu cầu M1–M4](DE_THI.md) · [Đề gốc trên Drive](https://docs.google.com/document/d/112ccbJ8lu9-YjyYP6b3eqBeOHpC8BUwm/edit?usp=drivesdk&ouid=117228288404188032702&rtpof=true&sd=true)

## Bài giải và cách chạy

Quy trình theo policy lưu quyết định, trạng thái, người duyệt và các lần gửi vào SQLite. Gửi qua dữ liệu Delivery_Simulator; mỗi message_id chỉ ghi nhận một lần thành công. Tiến trình API kiểm tra lại hàng đợi mỗi giây, tôn trọng retry-after và giới hạn tốc độ. Với sự kiện tự tạo chưa có lượt giao trong simulator, kết quả gửi là FAILED.

Dùng Python 3.8 trở lên. Chạy từ thư mục repo:

```sh
python -m unittest -v
python solution.py --limit 3
python solution.py --batch --out results.jsonl
python solution.py --serve --port 8000
```

Mở http://127.0.0.1:8000/examples để xem đầu vào mẫu. Trong cửa sổ PowerShell thứ hai, gửi một mẫu tới API:

```powershell
$event = @(Invoke-RestMethod http://127.0.0.1:8000/examples)[0]
$body = [Text.Encoding]::UTF8.GetBytes(($event | ConvertTo-Json -Depth 8))
Invoke-RestMethod http://127.0.0.1:8000/process -Method Post -ContentType "application/json; charset=utf-8" -Body $body
```

Xem hàng đợi qua `GET /queue`, xem nhật ký qua `GET /audit?message_id=MSG000003`. Duyệt bằng `POST /review` với JSON `{"message_id":"MSG000003","decision":"APPROVE","reviewer":"demo"}` cho một mã đang PENDING. Dùng REJECT để từ chối. Dữ liệu trạng thái lưu trong workflow.sqlite3. Khi chạy theo lô, các lần thử lại đến hạn do tiến trình API xử lý.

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

Kiểm thử nghiệp vụ nằm trong test_solution.py. API nhận sự kiện mới để giám khảo chọn ca demo.

[Hướng dẫn kết nối HKT của BTC](https://docs.google.com/document/d/1xjhNESDRJasYP-oxp3lHQFMjfT-BTvKX/edit).

Workbook tham chiếu: [Films](https://drive.google.com/file/d/12NgRmltAJ3hVwlmQBdt1bzlEH_yBdmj5/view?usp=drivesdk) · [Activity](https://docs.google.com/spreadsheets/d/1LnE3dHFiOa8kiAUtEg812qaZGXVby0pH/edit?usp=drivesdk&ouid=117228288404188032702&rtpof=true&sd=true)

## Kết nối HKT

Client tùy chọn cần `python -m pip install websocket-client`. Đặt HKT_URL bằng địa chỉ WebSocket đầy đủ của BTC và HKT_API_KEY bằng khóa đúng môi trường. Chạy `python hkt_client.py`. Client gửi ACK và kết quả qua cùng kết nối. Kiểm tra cấu trúc output với cấu hình chấm của BTC trước phiên Official.
