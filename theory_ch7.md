# Chương 7: RS-Tree và Cơ sở dữ liệu Video
## Lưu trữ và Truy vấn phân đoạn Video

### 1. Bài toán chi tiết
Video là dữ liệu đa phương tiện phức tạp gồm nhiều phân đoạn (segments). Mỗi phân đoạn có các đặc trưng (features) và khoảng thời gian (start_frame, end_frame). Để truy vấn hiệu quả, ta cần một cấu trúc chỉ mục mạnh mẽ như **RS-Tree** (Segment Tree tích hợp R-Tree).

### 2. Thuật toán RS-Tree hoạt động thế nào?
RS-Tree là sự kết hợp giữa:
- **Segment Tree**: Quản lý các khoảng thời gian (unidimensional intervals).
- **R-Tree**: Quản lý các đặc trưng không gian đa chiều (multidimensional features).

#### Thao tác Insert khi thêm đặc trưng mới:
1. **Phân rã (Decomposition)**: Phân đoạn video được chia nhỏ thành các khoảng cơ bản trong Segment Tree.
2. **Định vị**: Tại mỗi node của Segment Tree chứa khoảng đó, ta thực hiện chèn vector đặc trưng vào cấu trúc R-Tree tương ứng của node đó.
3. **Cân bằng**: Cấu trúc R-Tree tự động cân bằng để đảm bảo thời gian truy vấn $O(\log N)$.

### 3. Thao tác xử lý Video để có dữ liệu (JSON/CSV)
Quy trình trích xuất thường gồm:
1. **Shot Detection**: Chia video thành các cảnh (shots) dựa trên sự thay đổi độ sáng hoặc histogram.
2. **Feature Extraction**: Với mỗi phân đoạn, trích xuất:
   - Màu sắc (Color Histogram).
   - Chuyển động (Motion Vectors).
   - Đối tượng (Object detection labels).
3. **Format**: Lưu kết quả dưới dạng:
   - **JSON**: Phù hợp cho cấu trúc cây phức tạp (như trong project hiện tại).
   - **CSV**: Phù hợp cho các bảng thuộc tính phẳng.

### 4. Các truy vấn trên RS-Tree
- **Point Query**: Tìm phân đoạn tại frame $f$ có chứa đặc trưng $x$.
- **Range Query**: Tìm các phân đoạn trong khoảng thời gian $[f_1, f_2]$ có đặc trưng nằm trong vùng $R$.
- **Similarity Query**: Tìm top K phân đoạn giống với một mẫu cho trước.

### 5. Hướng dẫn chạy Demo
1. Mở thư mục `rs_tree_project`.
2. Chạy lệnh: `python main.py`.
3. Giao diện:
   - Nhấn "Load JSON" để nạp dữ liệu video (ví dụ: `data/sample_video_90frames.json`).
   - Sử dụng "Query Panel" để thực hiện các loại truy vấn (8 hàm query trong sách).
   - Nhấn "Show Tree" để xem cấu trúc cây RS-Tree trực quan.
