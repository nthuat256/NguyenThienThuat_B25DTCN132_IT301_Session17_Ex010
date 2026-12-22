# Phân tích và thiết kế: thứ tự lấy hàng Lazada

## 1. Input / Output

| Hàm | Input | Output |
|---|---|---|
| `priority_rank` | Chuỗi mức ưu tiên | 0 (Hỏa tốc), 1 (Nhanh), 2 (Tiêu chuẩn); bỏ khoảng trắng hai đầu, không phân biệt hoa thường. Nhãn khác hoặc rỗng: -1. |
| `time_to_minutes` | Chuỗi giờ HH:MM | Số phút từ 0 giờ (08:05 → 485); sai dạng, giờ ngoài 00–23 hoặc phút ngoài 00–59: -1. |
| `dispatch_order` | List các tuple (mã, nhãn, giờ), đều là chuỗi | List dòng đơn hợp lệ đã xếp, sau đó dòng bỏ qua theo thứ tự nhận. Rỗng: ["Không có đơn"]. |

- B1: nhãn có khoảng trắng, khác hoa thường vẫn hợp lệ, in nhãn chuẩn.
- B2: kiểm tra nhãn trước giờ; nhãn sai báo lỗi nhãn, giờ sai báo lỗi giờ. Không loại các đơn hợp lệ khác.
- B3: cùng mức, cùng giờ thì so mã theo thứ tự chuỗi tăng dần.
- B4: tạo danh sách mới, không sửa orders; danh sách rỗng trả thông báo.
- B5: 5.000 đơn đã xếp và 3 đơn Hỏa tốc cuối danh sách phải đưa lên đầu trong 1 giây.

## 2. Thiết kế dữ liệu so sánh

Mỗi đơn hợp lệ lưu thành tuple (hạng, số phút, mã, giờ gốc). Python so sánh tuple từ trái sang phải. Ba phần tử đầu quyết định thứ tự; nếu cả ba bằng nhau thì giờ gốc cũng giống nhau vì giờ đúng định dạng. Nhãn chuẩn lấy từ LABELS theo hạng.

Mã giả:

    nếu orders rỗng: trả ["Không có đơn"]
    valid = [], skipped = []
    với mỗi (mã, nhãn, giờ):
        hạng = priority_rank(nhãn)
        nếu hạng == -1: thêm lỗi nhãn vào skipped, tiếp tục
        phút = time_to_minutes(giờ)
        nếu phút == -1: thêm lỗi giờ vào skipped, tiếp tục
        thêm (hạng, phút, mã, giờ) vào valid
    xếp valid bằng insertion sort
    tạo các dòng theo valid, nối skipped, trả kết quả

## 3. Chọn thuật toán

Giả sử 5.000 đơn đầu đã đúng thứ tự, 3 đơn nhỏ nhất ở cuối, theo thứ tự mã tăng dần như test. Đếm phép so sánh khóa đơn, không tính kiểm tra chỉ số.

| Thuật toán | Số so sánh ước lượng | Nhận xét |
|---|---:|---|
| Selection | 5003 × 5002 / 2 = 12.512.503 | Luôn quét phần còn lại, dù gần đúng thứ tự. |
| Bubble có cờ, quét trái sang phải, thu hẹp cuối | 5002 + 5001 + 5000 + 4999 = 20.002 | Mỗi lượt một đơn nhỏ có thể đi sang trái một vị trí; cần 3 lượt dịch và 1 lượt xác nhận không đổi. |
| Insertion | 4999 + 5000 + 5001 + 5002 = 20.002 | Phần đã xếp chỉ cần một so sánh mỗi đơn; chỉ dịch khi cần. |

Chọn Insertion sort vì dữ liệu gần có thứ tự, ít đơn mới. Không phải lúc nào Bubble có cờ cũng nhanh như trường hợp đã xếp hoàn toàn: các đơn nhỏ cuối danh sách vẫn cần nhiều lượt quét. Insertion xử lý trực tiếp từng đơn mới, không cần lượt quét xác nhận toàn danh sách. Số so sánh trên là cho cách cài đặt và giả định đã nêu; nếu thứ tự 3 đơn cuối khác thì số so sánh có thể khác.

## 4. Giải thuật dispatch_order và lưu đồ

- B1: Nếu đầu vào rỗng, trả thông báo.
- B2: Tạo valid và skipped; duyệt từng đơn.
- B3: Kiểm tra mức trước, giờ sau; lưu lỗi theo thứ tự nhận hoặc thêm tuple hợp lệ.
- B4: Duyệt từ phần tử thứ hai. Giữ current, dịch các phần tử lớn hơn sang phải rồi chèn current.
- B5: Định dạng đơn hợp lệ bằng nhãn chuẩn, nối các lỗi và trả về.

```mermaid
flowchart TD
    A[Bắt đầu] --> B{Danh sách rỗng?}
    B -->|Có| C[Trả Không có đơn]
    B -->|Không| D[Duyệt từng đơn]
    D --> E{Nhãn hợp lệ?}
    E -->|Không| F[Ghi lỗi nhãn]
    E -->|Có| G{Giờ hợp lệ?}
    G -->|Không| H[Ghi lỗi giờ]
    G -->|Có| I[Thêm tuple vào valid]
    F --> J{Còn đơn?}
    H --> J
    I --> J
    J -->|Có| D
    J -->|Không| K[Insertion sort valid]
    K --> L[Định dạng và nối lỗi]
    L --> M[Trả kết quả]
```

## 5. Chạy tay kịch bản

Bỏ qua LZ1005 và LZ1007 khi kiểm tra; các mã dưới đây đại diện cho tuple hợp lệ. Sau mỗi lượt chèn:

| Lượt | Danh sách |
|---|---|
| Ban đầu | LZ1001 |
| Chèn LZ1002 | LZ1002, LZ1001 |
| Chèn LZ1003 | LZ1003, LZ1002, LZ1001 |
| Chèn LZ1004 | LZ1003, LZ1004, LZ1002, LZ1001 |
| Chèn LZ1006 | LZ1003, LZ1006, LZ1004, LZ1002, LZ1001 |
| Chèn LZ0999 | LZ0999, LZ1003, LZ1006, LZ1004, LZ1002, LZ1001 |

Kết quả:

    LZ0999 | Hỏa tốc | 08:40
    LZ1003 | Hỏa tốc | 08:40
    LZ1006 | Hỏa tốc | 08:40
    LZ1004 | Nhanh | 07:55
    LZ1002 | Nhanh | 08:20
    LZ1001 | Tiêu chuẩn | 08:05
    Bỏ qua LZ1005: mức ưu tiên 'Siêu tốc' không hợp lệ
    Bỏ qua LZ1007: giờ '25:10' không hợp lệ
    ['Không có đơn']

## 6. Bộ dữ liệu thử

Ký hiệu A/B/C là mã đơn; T = Tiêu chuẩn, N = Nhanh, H = Hỏa tốc. Kết quả mong đợi được xác định theo quy tắc trước khi chạy.

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| [] | Không có đơn | Đúng |
| A: " hỏa tốc ", 08:40; B: "NHANH", 07:00 | A H 08:40; B N 07:00 | Đúng, nhãn chuẩn |
| X: Siêu tốc, 25:10; Y: rỗng, 08:00 | Hai lỗi nhãn X, Y | Đúng, ưu tiên lỗi nhãn |
| Z: N 24:00; T: N 8:05; U: N 07:60; V: N ab:cd | Bốn lỗi giờ theo thứ tự | Đúng |
| C, A, B đều H 08:40 | A, B, C | Đúng |
| A: T 08:05; B: T 07:00 | B, A; nguồn giữ nguyên | Đúng |
| 5000 đơn T đã xếp + 3 đơn H | 3 đơn H đứng đầu, đủ 5003 dòng | Đúng, khoảng 0,009 giây trong lần đo |

Đã chạy `pytest -q`: 5 passed (0,07 giây). Chạy `python dieu_phoi.py` cho đúng kịch bản trên. Thời gian có thể thay đổi theo máy.

## 7. Độ phức tạp

Gọi n là số đơn, m là số đơn hợp lệ. Kiểm tra và tạo kết quả O(n). Insertion sort tốt nhất O(m) khi đã đúng thứ tự, xấu nhất O(m²) khi đảo ngược. Tổng tốt nhất O(n), xấu nhất O(n²). Với dữ liệu gần đúng thứ tự, thời gian phụ thuộc số lần dịch (số cặp nghịch thế), O(n + I). Bộ nhớ phụ O(n) do valid, skipped và kết quả mới; phần xếp tại chỗ chỉ dùng O(1) bộ nhớ phụ. Không sửa orders.
