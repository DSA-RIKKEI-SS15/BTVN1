# Phân tích lỗi — Bài 7: Gom chuyến theo quận trên bảng điều phối Xanh SM

## 1. Chạy tay `group_by_district` trên mã hiện tại

Khởi tạo ban đầu:
`groups = dict.fromkeys(["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"], [])`
→ Cả 3 khóa `"Ba Đình"`, `"Cầu Giấy"`, `"Hai Bà Trưng"` đều trỏ cùng tới **một đối tượng list duy nhất** (gọi là `L1 = []`).

Trạng thái `groups` sau từng chuyến:

| Bước | Chuyến | Trạng thái `groups` |
|---|---|---|
| Khởi tạo | — | `{'Ba Đình': [], 'Cầu Giấy': [], 'Hai Bà Trưng': []}` (3 khóa cùng trỏ `L1`) |
| 1 | `("CX101", "Ba Đình")` | `{'Ba Đình': ['CX101'], 'Cầu Giấy': ['CX101'], 'Hai Bà Trưng': ['CX101']}` |
| 2 | `("CX102", "Cầu Giấy")` | `{'Ba Đình': ['CX101', 'CX102'], 'Cầu Giấy': ['CX101', 'CX102'], 'Hai Bà Trưng': ['CX101', 'CX102']}` |
| 3 | `("CX103", "Ba Đình")` | `{'Ba Đình': ['CX101', 'CX102', 'CX103'], 'Cầu Giấy': ['CX101', 'CX102', 'CX103'], 'Hai Bà Trưng': ['CX101', 'CX102', 'CX103']}` |
| 4 | `("CX104", "Long Biên")` | `{'Ba Đình': ['CX101', 'CX102', 'CX103'], 'Cầu Giấy': ['CX101', 'CX102', 'CX103'], 'Hai Bà Trưng': ['CX101', 'CX102', 'CX103'], 'Khác': ['CX104']}` |
| 5 | `("CX105", "Cầu Giấy")` | `{'Ba Đình': ['CX101', 'CX102', 'CX103', 'CX105'], 'Cầu Giấy': ['CX101', 'CX102', 'CX103', 'CX105'], 'Hai Bà Trưng': ['CX101', 'CX102', 'CX103', 'CX105'], 'Khác': ['CX104']}` |
| 6 | `("CX106", "Ba Đình")` | `{'Ba Đình': ['CX101', 'CX102', 'CX103', 'CX105', 'CX106'], 'Cầu Giấy': ['CX101', 'CX102', 'CX103', 'CX105', 'CX106'], 'Hai Bà Trưng': ['CX101', 'CX102', 'CX103', 'CX105', 'CX106'], 'Khác': ['CX104']}` |
| 7 | `("CX107", "Gia Lâm")` | `{'Ba Đình': ['CX101', 'CX102', 'CX103', 'CX105', 'CX106'], 'Cầu Giấy': ['CX101', 'CX102', 'CX103', 'CX105', 'CX106'], 'Hai Bà Trưng': ['CX101', 'CX102', 'CX103', 'CX105', 'CX106'], 'Khác': ['CX107']}` |

**Số đối tượng `list` khác nhau trong `groups` sau khi kết thúc:** chỉ có **2** đối tượng `list` khác nhau (1 list dùng chung cho `"Ba Đình"`, `"Cầu Giấy"`, `"Hai Bà Trưng"`, và 1 list riêng cho `"Khác"`).

**Kiểm chứng bằng `id(...)`:**
```python
for k, v in groups.items():
    print(k, id(v))
print("Số list khác nhau:", len({id(v) for v in groups.values()}))
```
Khi chạy với mã cũ, `id(groups["Ba Đình"]) == id(groups["Cầu Giấy"]) == id(groups["Hai Bà Trưng"])` (cùng một địa chỉ bộ nhớ), chỉ riêng `id(groups["Khác"])` là khác → tổng cộng `len({id(v) for v in groups.values()}) == 2`.

---

## 2. Nguyên nhân `dict.fromkeys(districts, [])` dùng chung list và cách sửa

- **Nguyên nhân:** Trong Python, biểu thức `[]` được đánh giá **đúng một lần** trước khi truyền làm tham số `value` cho `dict.fromkeys`. Hàm `fromkeys` gán **cùng tham chiếu (reference)** đến đối tượng `list` đó cho mọi khóa trong `districts` chứ không sao chép ra list mới. Vì `list` là kiểu khả biến (mutable), thao tác `.append()` ở bất kỳ khóa nào cũng làm thay đổi danh sách chung của tất cả các khóa.
- **Cách khởi tạo lại (mỗi quận một list riêng):**
```python
groups = {district: [] for district in districts}
```
Với dict comprehension, biểu thức `[]` được tạo mới ở **mỗi vòng lặp**, nên mỗi quận sở hữu một đối tượng `list` hoàn toàn độc lập.

---

## 3. Lỗi cột `"Khác"` chỉ còn chuyến cuối và hai cách sửa

- **Dòng gây lỗi:**
```python
groups["Khác"] = [code]
```
Mỗi khi gặp một chuyến ở quận ngoài danh sách, dòng này tạo một list mới `[code]` rồi **ghi đè** lên `groups["Khác"]`, làm mất toàn bộ các chuyến `"Khác"` trước đó (chuyến `CX104` bị `CX107` ghi đè).

- **Cách sửa 1 — dùng `setdefault`:**
```python
groups.setdefault("Khác", []).append(code)
```

- **Cách sửa 2 — dùng `if` kiểm tra khóa:**
```python
if "Khác" not in groups:
    groups["Khác"] = []
groups["Khác"].append(code)
```

- **So sánh độ phức tạp:** Cả hai cách đều có cùng độ phức tạp thời gian trung bình là **$O(1)$** (tra cứu khóa trong bảng băm + `append` vào cuối `list`). Cách dùng `setdefault` gọn hơn và chỉ băm khóa `"Khác"` một lần thay vì hai lần ở trường hợp khóa đã tồn tại.

---

## 4. Lỗi của `max(groups, key=len)` và cách viết lại `busiest`

- **`max(groups, key=len)` so sánh cái gì?**
  Khi duyệt trực tiếp một `dict` (`groups`), Python duyệt qua các **khóa (tên quận — kiểu `str`)**, không phải các giá trị (list chuyến). Do đó `key=len` tính **độ dài chuỗi tên quận** (`len(district)`), chứ không phải số lượng chuyến (`len(groups[district])`).

- **Vì sao kết quả kịch bản là `"Hai Bà Trưng"`?**
  - `len("Ba Đình") = 7`
  - `len("Cầu Giấy") = 8`
  - `len("Hai Bà Trưng") = 12` (dài nhất)
  - `len("Khác") = 4`
  Nên `max` chọn `"Hai Bà Trưng"` dù quận này có 0 chuyến.

- **Viết lại `busiest` bằng một vòng lặp (đúng quy tắc bằng nhau lấy quận đứng trước):**
```python
def busiest(groups):
    if not groups:
        return None
    best_district = None
    max_trips = -1
    for district, trip_list in groups.items():
        if len(trip_list) > max_trips:
            max_trips = len(trip_list)
            best_district = district
    return best_district
```

---

## 5. Đổi `>` thành `>=` trong `busiest` và tầm quan trọng của quy tắc hòa

- **Nếu đổi `>` thành `>=`:** Khi hai (hoặc nhiều) quận có cùng số chuyến cao nhất, điều kiện `len(trip_list) >= max_trips` vẫn đúng ở các quận đứng sau, nên `best_district` sẽ bị ghi đè liên tục và kết quả trả về sẽ là **quận đứng sau cùng** (thay vì quận đứng trước).
- **Vì sao đặc tả cần quy tắc rõ ràng cho trường hợp bằng nhau?**
  - Đảm bảo hàm có tính **tất định (deterministic)**: cùng một đầu vào luôn cho ra đúng một đầu ra duy nhất.
  - Giúp viết test tự động (unit test) chính xác, tránh tình trạng nhiều lập trình viên hiểu khác nhau.
  - Trong vận hành thực tế (bảng điều phối), trưởng ca biết rõ thứ tự ưu tiên theo danh sách quận đang theo dõi thay vì kết quả thay đổi tùy tiện.

---

## 6. Độ phức tạp thuật toán (Big-O) của `group_by_district` sau khi sửa

Gọi $k$ là số quận theo dõi (`len(districts)`) và $n$ là số chuyến (`len(trips)`):

- **Khởi tạo `{district: [] for district in districts}`:** tốn $O(k)$ thời gian và $O(k)$ bộ nhớ.
- **Vòng lặp qua $n$ chuyến:** mỗi chuyến thực hiện kiểm tra `district in groups` tốn $O(1)$ trung bình và `append` vào list tốn $O(1)$ trung bình → tổng vòng lặp tốn $O(n)$.
- **Tổng độ phức tạp:**
  - Thời gian: **$O(k + n)$** (trung bình).
  - Không gian: **$O(k + n)$** (lưu tối đa $k + 1$ khóa và tổng cộng $n$ mã chuyến).

- **Kiểm tra `district in groups` tốn bao nhiêu và vì sao không kiểm tra `district in districts`?**
  - `groups` là `dict` (cài đặt bằng bảng băm - hash table), nên `district in groups` tốn **$O(1)$ trung bình**.
  - `districts` là `list`, nên `district in districts` phải duyệt tuyến tính từ đầu đến cuối, tốn **$O(k)$** cho mỗi chuyến → toàn bộ vòng lặp sẽ tăng lên **$O(n \cdot k)$**, chậm đi đáng kể khi số quận và số chuyến lớn.

---

## 7. Năm bộ dữ liệu thử (Test Cases)

| # | Trường hợp | Đầu vào (`trips`, `districts`) | Kết quả mong đợi (`group_by_district` & `busiest`) |
|---|---|---|---|
| 1 | **Không có chuyến** | `trips = []`<br>`districts = ["Ba Đình", "Cầu Giấy"]` | `{'Ba Đình': [], 'Cầu Giấy': []}` (không có khóa `"Khác"`)<br>`busiest` → `"Ba Đình"` |
| 2 | **Mọi chuyến đều ở quận ngoài danh sách** | `trips = [("CX201", "Long Biên"), ("CX202", "Gia Lâm")]`<br>`districts = ["Ba Đình", "Cầu Giấy"]` | `{'Ba Đình': [], 'Cầu Giấy': [], 'Khác': ['CX201', 'CX202']}`<br>`busiest` → `"Khác"` |
| 3 | **Danh sách quận rỗng** | **3a:** `trips = []`, `districts = []`<br>**3b:** `trips = [("CX301", "Long Biên")]`, `districts = []` | **3a:** `{}` → `busiest` = `None`<br>**3b:** `{'Khác': ['CX301']}` → `busiest` = `"Khác"` |
| 4 | **Hai quận bằng số chuyến** | `trips = [("CX401", "Cầu Giấy"), ("CX402", "Ba Đình")]`<br>`districts = ["Ba Đình", "Cầu Giấy"]` | `{'Ba Đình': ['CX402'], 'Cầu Giấy': ['CX401']}`<br>`busiest` → `"Ba Đình"` (đứng trước trong `groups`) |
| 5 | **Quận tên dài nhất nhưng ít chuyến nhất** | `trips = [("CX501", "Ba Đình"), ("CX502", "Ba Đình"), ("CX503", "Hai Bà Trưng")]`<br>`districts = ["Hai Bà Trưng", "Ba Đình"]` | `{'Hai Bà Trưng': ['CX503'], 'Ba Đình': ['CX501', 'CX502']}`<br>`busiest` → `"Ba Đình"` (2 chuyến > 1 chuyến) |

---

## 8. Thứ tự khóa của `dict` trả về và lý do `"Khác"` luôn đứng cuối

- **Thứ tự khóa:** Giữ đúng thứ tự các quận trong `districts`, và nếu có ít nhất một chuyến ngoài danh sách thì khóa `"Khác"` nằm ở vị trí cuối cùng.
- **Vì sao `"Khác"` luôn đứng cuối mà không cần sắp xếp?**
  Từ Python 3.7 trở lên, `dict` đảm bảo **bảo toàn thứ tự chèn khóa (insertion order)**. Trong `group_by_district`, toàn bộ các khóa thuộc `districts` được chèn vào `groups` trước ngay tại bước khởi tạo. Khóa `"Khác"` chỉ được chèn vào sau đó (khi gặp chuyến đầu tiên không thuộc `districts` trong vòng lặp), nên nó tự động nằm ở cuối cùng mà không cần bất kỳ thao tác sắp xếp nào.
