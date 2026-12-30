"""Khung giờ đông chuyến của ứng dụng gọi xe Be: cửa sổ trượt."""


def make_trips():
    """Có sẵn. Số chuyến xe mỗi giờ từ giờ 0 đến giờ 23."""
    return [40, 25, 15, 10, 20, 60, 180, 420, 510, 300, 220, 260,
            340, 280, 210, 230, 310, 480, 510, 420, 300, 210, 130, 70]


def check_window(text, hours):
    """Có sẵn. Kiểm tra số giờ của khung."""
    t = text.strip()
    if not t.isdigit() or not 1 <= int(t) <= hours:
        raise ValueError("Số giờ phải là số nguyên từ 1 đến %d" % hours)
    return int(t)


def window_sums(trips, k):
    """Trả tổng của mọi khung k giờ liên tiếp bằng kỹ thuật cửa sổ trượt."""
    n = len(trips)
    if not isinstance(k, int) or k < 1 or k > n:
        return []

    # Tính tổng khung đầu tiên.
    current = sum(trips[:k])
    sums = [current]

    # Mỗi bước bỏ giờ cũ nhất và thêm giờ mới nhất.
    for i in range(k, n):
        current += trips[i] - trips[i - k]
        sums.append(current)

    return sums


def busiest(trips, k):
    """Trả (giờ bắt đầu, tổng) của khung đông nhất; hòa thì chọn khung sớm nhất."""
    sums = window_sums(trips, k)
    if not sums:
        return None

    best_start = 0
    best_total = sums[0]
    for start in range(1, len(sums)):
        if sums[start] > best_total:
            best_start = start
            best_total = sums[start]
    return best_start, best_total


def quietest(trips, k):
    """Trả (giờ bắt đầu, tổng) của khung vắng nhất; hòa thì chọn khung sớm nhất."""
    sums = window_sums(trips, k)
    if not sums:
        return None

    best_start = 0
    best_total = sums[0]
    for start in range(1, len(sums)):
        if sums[start] < best_total:
            best_start = start
            best_total = sums[start]
    return best_start, best_total


def moving_average(trips, k):
    """Trả trung bình trượt từng khung, làm tròn một chữ số thập phân."""
    sums = window_sums(trips, k)
    if not sums:
        return []
    return [round(total / k, 1) for total in sums]
