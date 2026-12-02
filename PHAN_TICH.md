# Phân tích và thiết kế: sổ quỹ Circle K

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp biên / lỗi |
|---|---|---|---|
| 1. Xem sổ - toàn bộ | Chọn `1` | Mỗi giao dịch theo thứ tự sổ, kèm số dư sau giao dịch | Sổ rỗng: `Sổ quỹ đang trống.`; số dư tính bằng một lượt duyệt |
| 1. Xem sổ - gần nhất | Chọn `2`, nhập `k` | In tối đa `k` giao dịch, mới nhất trước | `k` không phải số nguyên dương: `Lỗi: Số giao dịch phải là số nguyên dương` |
| 2. Ghi giao dịch | Loại `THU`/`CHI` và số tiền nguyên dương | Sinh mã kế tiếp, ghi cuối sổ, in mã và số dư mới | Loại sai: `Lỗi: Loại giao dịch phải là THU hoặc CHI`; tiền sai: `Lỗi: Số tiền phải là số nguyên dương`; chi quá số dư: `Lỗi: Không đủ tiền trong quỹ: số dư <tiền>`; sổ không đổi khi lỗi; chi vừa bằng số dư được phép |
| 3. Báo cáo - tổng | Chọn `1` | In tổng thu, tổng chi và số dư cuối ca | Sổ rỗng vẫn có số dư bằng quỹ đầu ca |
| 3. Báo cáo - top chi | Chọn `2` | In tối đa ba giao dịch chi, lớn nhất trước | Khoản chi hòa tiền giữ thứ tự trong sổ; không có khoản chi: `Chưa có khoản chi nào.`; không sửa sổ |
| 4. Đo hiệu năng | Chọn `4` | Thời gian tính số dư và `getsizeof` của list với 20k, 40k, 80k giao dịch | Giá trị thời gian phụ thuộc máy và tải hệ thống |
| 5. Thoát | Chọn `5` | In số dư và `Chốt ca với số dư <tiền>. Tạm biệt!` | — |
| Menu chính / phụ | Chọn mục | Chức năng tương ứng | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; menu phụ sai: `Lựa chọn không hợp lệ.` |

`make_book()` sao chép từng giao dịch để các cập nhật không làm thay đổi dữ liệu mẫu. Mã mới bằng số giao dịch hiện có cộng một, định dạng ít nhất ba chữ số.

## 2. Luồng chương trình

1. Tạo sổ mẫu, số dư ban đầu lấy từ `OPENING`.
2. Lặp menu chính. Menu chỉ xử lý I/O và gọi các hàm nghiệp vụ.
3. Khi ghi giao dịch, chuẩn hóa loại, kiểm tra loại và số tiền, rồi kiểm tra số dư nếu là `CHI`. Chỉ sau khi tất cả kiểm tra qua mới nối giao dịch vào sổ.
4. Khi xem toàn bộ, tính danh sách số dư tích lũy một lượt rồi ghép từng giá trị với giao dịch tương ứng.
5. Khi xem báo cáo, tính tổng bằng một lượt; top chi được sắp trong list riêng nên sổ gốc không đổi.
6. Lỗi dữ liệu được in ra và menu tiếp tục hoạt động.

## 3. Hai cách tính số dư từng dòng

Nếu tính lại từ đầu cho mỗi giao dịch thứ `i`, phải xử lý `1 + 2 + ... + n = n(n+1)/2` giao dịch. Một lượt duyệt chỉ xử lý `n` giao dịch, giữ số dư hiện tại rồi cộng/trừ giao dịch tiếp theo.

| Cách | Số giao dịch được xử lý với n mục | Big-O thời gian | Bộ nhớ làm việc (không tính list kết quả) |
|---|---:|---:|---:|
| Cộng lại từ đầu cho mỗi dòng | `n(n+1)/2` | `O(n²)` | `O(1)` |
| Một lượt duyệt, giữ số dư hiện tại | `n` | `O(n)` | `O(1)` |

Với `n = 40.000`, cách đầu xử lý `800.020.000` mục; cách một lượt xử lý `40.000`. Trên phép đo dưới đây, một lượt mất khoảng `1,22 ms` ở 40.000 giao dịch. Nếu lấy thời gian đó làm mốc tuyến tính, cách tính lặp có thể ở cỡ `1,22 ms × 20.000 ≈ 24,4 giây`; đây là ngoại suy thô, không phải số đo trực tiếp. Cả hai cách đều cần `O(n)` bộ nhớ cho list kết quả nếu phải trả về số dư của mọi dòng.

## 4. Số đo trên máy chạy đáp án

Đo bằng Python 3.14; `benchmark` lấy trung bình 5 lần chạy hàm tính số dư cho mỗi cỡ sổ. Thời gian cụ thể thay đổi theo máy.

| n | Tính số dư (ms) | `getsizeof` list sổ (byte) |
|---:|---:|---:|
| 20.000 | 0,60 | 173.016 |
| 40.000 | 1,22 (x2,0) | 351.064 (x2,0) |
| 80.000 | 2,49 (x2,0) | 711.960 (x2,0) |

Khi `n` tăng gấp đôi, thời gian gần gấp đôi, phù hợp với độ phức tạp tuyến tính. Kích thước list cũng xấp xỉ gấp đôi. `sys.getsizeof(book)` chỉ đo đối tượng list ngoài (bao gồm vùng tham chiếu tới các phần tử), **không** cộng kích thước các list con giao dịch, chuỗi mã và số tiền bên trong.
