"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def _parse_office_index(office_text, total_offices):
    """Kiểm tra và chuyển số bưu cục (đếm từ 1) sang chỉ số 0-based."""
    raw = str(office_text).strip()
    if not raw.isdigit():
        raise ValueError(f"Bưu cục phải từ 1 đến {total_offices}")
    idx = int(raw) - 1
    if idx < 0 or idx >= total_offices:
        raise ValueError(f"Bưu cục phải từ 1 đến {total_offices}")
    return idx


def _normalize_code(code):
    """Chuẩn hóa và kiểm tra mã bưu phẩm dạng VP + 4 chữ số."""
    norm = str(code).strip().upper()
    if not (len(norm) == 6 and norm[:2] == "VP" and norm[2:].isdigit()):
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")
    return norm


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục thứ office_text (đếm từ 1); trả (mã, tên bưu cục).

    Kiểm tra theo thứ tự: số bưu cục, mã (VP và 4 chữ số, không trùng ở mọi bưu cục), giờ, giờ không sớm hơn bưu phẩm cuối.
    """
    office_idx = _parse_office_index(office_text, len(offices))
    norm_code = _normalize_code(code)

    # Kiểm tra trùng mã trên toàn bộ bưu cục
    for _, parcels in offices:
        for _, existing_code in parcels:
            if existing_code == norm_code:
                raise ValueError(f"Mã bưu phẩm đã có: {norm_code}")

    parcel_time = check_time(time_text)

    office_name, target_parcels = offices[office_idx]
    if target_parcels and parcel_time < target_parcels[-1][0]:
        last_time = target_parcels[-1][0]
        raise ValueError(f"Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục ({last_time})")

    target_parcels.append((parcel_time, norm_code))
    return (norm_code, office_name)


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list MỚI; cùng giờ lấy left trước; trả (list, số phép so sánh)."""
    merged = []
    i = 0
    j = 0
    comparisons = 0

    while i < len(left) and j < len(right):
        comparisons += 1
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # Nối phần còn lại (tạo list mới, không chia sẻ tham chiếu với đầu vào)
    while i < len(left):
        merged.append(left[i])
        i += 1
    while j < len(right):
        merged.append(right[j])
        j += 1

    return merged, comparisons


def merge_all(offices):
    """Bảng kê chung: trộn lần lượt từng bưu cục vào kết quả (bắt đầu từ list rỗng); trả (list MỚI, tổng số phép so sánh).

    Cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Không sửa dữ liệu bưu cục.
    """
    accumulated = []
    total_comparisons = 0

    for _, parcels in offices:
        accumulated, comps = merge_two(accumulated, parcels)
        total_comparisons += comps

    return accumulated, total_comparisons


def in_window(offices, start_text, end_text):
    """Các bưu phẩm của bảng kê chung có giờ nhận từ start đến end (tính cả hai đầu)."""
    start_time = check_time(start_text)
    end_time = check_time(end_text)
    if start_time > end_time:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")

    manifest, _ = merge_all(offices)
    return [(t, code) for t, code in manifest if start_time <= t <= end_time]