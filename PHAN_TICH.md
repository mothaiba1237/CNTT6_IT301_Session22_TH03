# Phân tích và thiết kế: Be Peak Hours CLI

## 1. Input / Output và trường hợp biên

| Chức năng | Input | Output bình thường | Trường hợp biên |
|---|---|---|---|
| Xem số chuyến | Không có | In từng giờ `h: số chuyến`, cuối cùng `Có n giờ` | Danh sách rỗng in `Có 0 giờ` |
| Khung đông nhất | `k` (số nguyên 1..n) | Trả `(giờ bắt đầu, tổng)`; CLI in khung và số chuyến | k không hợp lệ hoặc list rỗng: `None`; k=1/k=n hợp lệ; hòa chọn sớm nhất |
| Khung vắng nhất | `k` (số nguyên 1..n) | Trả `(giờ bắt đầu, tổng)`; CLI in khung và số chuyến | k không hợp lệ hoặc list rỗng: `None`; hòa chọn sớm nhất |
| Trung bình trượt | `k` (số nguyên 1..n) | List trung bình mỗi khung, làm tròn 1 chữ số | k không hợp lệ hoặc list rỗng: `[]`; k=n có một giá trị |
| Thoát | Lựa chọn 5 | In `Tạm biệt!` và kết thúc | Lựa chọn khác 1..5 báo không hợp lệ và tiếp tục |

Với chức năng 2–4, `check_window` nhận chuỗi số nguyên từ 1 đến n. Nhập 0, lớn hơn n, chữ hoặc bỏ trống đều in: `Lỗi: Số giờ phải là số nguyên từ 1 đến n`. Hàm nghiệp vụ không gọi `input()`, `print()` và không sửa list chuyến gốc.

## 2. Luồng chương trình

1. Tạo danh sách chuyến bằng `make_trips()`, lấy `n = len(trips)`.
2. In menu, đọc lựa chọn.
3. Chọn 1: in số chuyến từng giờ.
4. Chọn 2, 3 hoặc 4: nhập `k`, kiểm tra bằng `check_window`.
5. Gọi `busiest`, `quietest` hoặc `moving_average`, định dạng và in kết quả.
6. Nếu dữ liệu sai: bắt `ValueError`, in `Lỗi: ...`, tiếp tục vòng lặp.
7. Chọn 5: in `Tạm biệt!` và thoát; lựa chọn khác báo không hợp lệ.

## 3. Cửa sổ trượt `window_sums`

**Các bước:**

- B1: Đặt `n = len(trips)`. Nếu k không phải số nguyên, k < 1 hoặc k > n, trả `[]`.
- B2: Cộng k phần tử đầu tiên để có tổng cửa sổ đầu.
- B3: Lưu tổng đầu vào kết quả.
- B4: Với mỗi giờ mới có chỉ số i từ k đến n−1, cập nhật `current = current + trips[i] - trips[i-k]`: thêm giờ mới và bỏ giờ cũ ra khỏi cửa sổ.
- B5: Lưu tổng mới. Hết dữ liệu thì trả danh sách tổng.

**Lưu đồ dạng chữ:**

`Bắt đầu → kiểm tra k → không hợp lệ: trả [] → tính tổng k giờ đầu → lặp i=k..n-1: cộng giờ mới, trừ giờ cũ, lưu tổng → trả danh sách → Kết thúc`

**Chạy tay với k = 3 (5 khung đầu):**

| Khung | Giờ thêm vào | Giờ bỏ ra | Tổng mới |
|---|---:|---:|---:|
| 0h–2h | 0h, 1h, 2h (khởi tạo) | — | 40+25+15 = 80 |
| 1h–3h | 3h: 10 | 0h: 40 | 80+10−40 = 50 |
| 2h–4h | 4h: 20 | 1h: 25 | 50+20−25 = 45 |
| 3h–5h | 5h: 60 | 2h: 15 | 45+60−15 = 90 |
| 4h–6h | 6h: 180 | 3h: 10 | 90+180−10 = 260 |

## 4. Số khung và quy tắc khi bằng nhau

Với n giờ và khung dài k (1 ≤ k ≤ n), số khung là `n - k + 1`. Nếu k > n thì không đủ dữ liệu tạo một khung hoàn chỉnh, số khung bằng 0. k=1 có n khung; k=n có đúng một khung.

Trong `busiest`, dùng điều kiện **`>`**, không dùng `>=`. Chỉ cập nhật khi tổng mới lớn hơn tổng tốt nhất; nếu bằng nhau giữ vị trí đã gặp trước. Ví dụ k=1, giờ 8 và giờ 18 đều có 510 chuyến nên kết quả là `8h-8h`. `quietest` dùng `<` để giữ khung vắng nhất xuất hiện sớm.

## 5. Số phép cộng và Big-O

Với n=300.000, k=100.000, số khung là `300.000 - 100.000 + 1 = 200.001`.

- **Cách cũ cộng lại từng khung:** mỗi khung cần k−1 phép cộng, tổng `200.001 × 99.999 = 19.999.899.999` phép cộng. Độ phức tạp `O((n-k+1)k)`, thường viết `O(nk)`.
- **Cửa sổ trượt:** tính tổng khung đầu cần k−1 phép cộng; mỗi khung tiếp theo chỉ cần một phép cộng để thêm giờ mới và một phép trừ để bỏ giờ cũ. Có 200.000 lần cập nhật. Tổng số thao tác tuyến tính theo n, độ phức tạp `O(n)`.
- Bộ nhớ cho danh sách tổng là `O(n-k+1)`. Các hàm chỉ đọc dữ liệu đầu vào, không thay đổi list `trips`.
