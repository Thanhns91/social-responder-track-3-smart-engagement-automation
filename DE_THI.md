SOCIAL RESPONDER – ĐỀ THI HỌC SINH, SINH VIÊN – BẢNG 3
Duyệt và gửi phản hồi tự động
Smart Engagement Automation
LumaPlay có sẵn sự kiện đã phân tích và một số phản hồi AI. Hãy xây dựng quy trình quyết định khi nào được gửi phản hồi, khi nào cần người duyệt, bỏ qua hoặc chuyển chuyên trách. Mọi thao tác gửi đều chạy trên bộ mô phỏng.
1. Dữ liệu được cấp
Activity (Bang3): Social_Events, chỉ lấy RESPONSE_EVALUATED, cùng Delivery_Simulator. Films (Bang2): dùng Automation_Policy, Brand_Policy và Knowledge để kiểm tra căn cứ.
2. Sản phẩm cần làm
- M1. Chọn AUTO_REPLY, HUMAN_REVIEW, IGNORE hoặc ESCALATE và ghi lý do.
- M2. Chỉ gửi phản hồi đủ điều kiện qua mô phỏng.
- M3. Cho người duyệt chấp thuận hoặc từ chối, lưu người duyệt và trạng thái.
- M4. Theo dõi lần gửi, xử lý lỗi tạm thời và ngăn gửi trùng. Cho phép tra lại toàn bộ diễn biến theo message_id.
3. Gợi ý thử nghiệm
Thử một ca đủ điều kiện tự động, một ca cần duyệt và một ca gửi lại sau lỗi hoặc trùng yêu cầu. Độ tin cậy cao vẫn có thể đi kèm nội dung rủi ro.
4. Nộp bài và trình diễn
Nộp mã nguồn, README hướng dẫn chạy và bộ kiểm thử. Demo trên ba ca do ban tổ chức chọn qua một API hoặc một dashboard chạy trực tiếp trên dữ liệu đầu vào.
