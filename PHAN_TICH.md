# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các bưu cục | Không có | `1. <Tên>: <m> bưu phẩm` cho từng bưu cục | Danh sách rỗng nếu không có bưu cục |
| 2. Nhận bưu phẩm | `office_text` (`str`), `code` (`str`), `time_text` (`str`) | `Đã nhận <MÃ> tại bưu cục <Tên>` | `Lỗi: Bưu cục phải từ 1 đến <k>` (ưu tiên cao nhất); `Lỗi: Mã bưu phẩm phải có dạng VP và 4 chữ số`; `Lỗi: Mã bưu phẩm đã có: <MÃ>`; `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`; `Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)` |
| 3. Xem bảng kê chung | Không có | Các dòng `show_rows(rows)` + `Tổng <n> bưu phẩm, <c> phép so sánh` | Bẫy 2: bảng kê rỗng, `Tổng 0 bưu phẩm, 0 phép so sánh`; Bẫy 3: dữ liệu từng bưu cục giữ nguyên |
| 4. Xem bưu phẩm trong khung giờ | `start_text` (`str`), `end_text` (`str`) | Các dòng `show_rows(rows)` (tính cả 2 đầu) | `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`; `Không có bưu phẩm trong khung giờ này` |
| 5. Thoát | Không có | `Tạm biệt!` | Nhập sai menu: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `offices = make_offices()` trong `main()`.
2. Lặp vô hạn: gọi `show_menu()`, đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
3. Nếu `choice == "1"`: in từng bưu cục kèm số lượng bưu phẩm.
4. Nếu `choice == "2"`: đọc bưu cục, mã, giờ; gọi `add_parcel(...)` trong `try/except ValueError`, in kết quả hoặc `Lỗi: <thông báo>`.
5. Nếu `choice == "3"`: gọi `rows, count = merge_all(offices)`, gọi `show_rows(rows)`, in `Tổng <n> bưu phẩm, <c> phép so sánh`.
6. Nếu `choice == "4"`: đọc giờ bắt đầu/kết thúc; gọi `in_window(...)` trong `try/except ValueError`; nếu rỗng in `Không có bưu phẩm trong khung giờ này`, ngược lại gọi `show_rows(rows)`.
7. Nếu `choice == "5"`: in `Tạm biệt!` và `break`.
8. Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_all(offices)`
- Khởi tạo `acc = []`, `total_comps = 0`.
- Với mỗi `(_, parcels)` trong `offices`:
  - `acc, comps = merge_two(acc, parcels)`
  - `total_comps += comps`
- Trả về `(acc, total_comps)`.

### Lưu đồ (dạng các bước điều khiển)
- `[Bắt đầu]` -> `acc = []`, `total = 0`, `i = 0`
- `[Kiểm tra i < len(offices)]`
  - Đúng -> `acc, c = merge_two(acc, offices[i][1])` -> `total += c` -> `i += 1` -> quay lại kiểm tra
  - Sai -> `[Trả về acc, total]` -> `[Kết thúc]`

### Chạy tay trên `make_offices()`
- **Ban đầu**: `acc = []`, `total = 0`.
- **Sau BC1 (Cầu Giấy - 3 mục)**: `merge_two([], BC1)` -> `0` phép so sánh; cộng dồn: **0**.
  - `acc`: `[07:10 VP1001, 08:40 VP1004, 10:05 VP1007]`
- **Sau BC2 (Hà Đông - 2 mục)**: `merge_two(acc, BC2)` -> `4` phép so sánh; cộng dồn: **4**.
  - `acc`: `[07:10 VP1001, 07:10 VP1002, 08:40 VP1004, 09:00 VP1005, 10:05 VP1007]`
- **Sau BC3 (Long Biên - 3 mục)**: `merge_two(acc, BC3)` -> `7` phép so sánh; cộng dồn: **11**.
  - `acc`: `[06:55 VP1003, 07:10 VP1001, 07:10 VP1002, 08:40 VP1004, 08:40 VP1006, 09:00 VP1005, 10:05 VP1007, 11:30 VP1008]`

## 4. Quy định cùng giờ

- Trong `merge_two(left, right)`, điều kiện `left[i][0] <= right[j][0]` ưu tiên phần tử từ `left` khi hai giờ bằng nhau (tính ổn định / stability).
- Trong `merge_all(offices)`, ta trộn từ trái sang phải (`acc` là tích lũy của các bưu cục đứng trước, `parcels` là bưu cục đứng sau). Vì vậy mọi bưu phẩm cùng giờ ở bưu cục đứng trước luôn nằm ở `left` và được giữ nguyên thứ tự trước bưu cục đứng sau.

## 5. Chi phí khi có k bưu cục

- Ở lần trộn thứ `t` (`t = 1..k-1`), `acc` có kích thước `t*m`, `parcels` có kích thước `m`, nên số phần tử được chép/xử lý là `(t + 1)*m` (hoặc tổng độ dài hai mảng đầu vào là `(2t + 1)*m`). Tổng theo `t` có bậc `k^2 * m / 2` (tức `O(k^2 * m)`), dẫn đến Bẫy 5 bị chậm khi `k = 20, m = 2000`.
- **Gợi ý trộn ít tốn hơn**: dùng **trộn từng cặp theo cây nhị phân (divide-and-conquer / merge tree)** hoặc **min-heap (`heapq`)** giữ con trỏ `(time, office_idx, item_idx)` của `k` bưu cục, giảm chi phí thời gian xuống `O(k * m * log k)`.