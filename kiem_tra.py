"""Tự kiểm tra bài làm. Chạy trong thư mục của bài: python kiem_tra.py

Các mục kiểm tra hàm nghiệp vụ và chạy main.py tự động với kịch bản phím có dữ liệu sai.
"""
import os as _os
import subprocess as _sp
import sys as _sys
import threading as _threading
import random


def run_limited(task, seconds, message):
    """Chạy task tối đa seconds giây."""
    box, errors = [], []

    def target():
        try:
            box.append(task())
        except BaseException as error:
            errors.append(error)

    worker = _threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(seconds)
    if errors:
        raise errors[0]
    assert box, message
    return box[0]


def run_cli(seconds=10):
    """Chạy main.py với các phím thử định sẵn."""
    keys = "\n".join(KEYS) + "\n"
    env = dict(_os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH="", PYTHONNOUSERSITE="1")
    try:
        r = _sp.run([_sys.executable, "-S", "main.py"], input=keys, capture_output=True,
                    text=True, encoding="utf-8", timeout=seconds, env=env)
    except _sp.TimeoutExpired:
        raise AssertionError("main.py không dừng: kiểm tra chức năng Thoát và vòng lặp menu")
    assert "Traceback" not in r.stderr, "main.py dừng vì lỗi: " + r.stderr.strip().split("\n")[-1]
    return r.stdout


def appear_in_order(out, lines):
    """Kiểm tra các thông báo xuất hiện đúng thứ tự."""
    pos = 0
    for line in lines:
        found = out.find(line, pos)
        assert found >= 0, f'không thấy "{line}" (hoặc xuất hiện sai thứ tự)'
        pos = found + len(line)


from chuyen_theo_gio import make_trips, window_sums, busiest, quietest, moving_average


def brute(trips, k):
    """Cách cộng trực tiếp để đối chiếu trên dữ liệu nhỏ."""
    if k <= 0 or k > len(trips):
        return []
    return [sum(trips[s:s + k]) for s in range(len(trips) - k + 1)]


def check_sums():
    trips = make_trips()
    original = list(trips)
    for k in range(1, 25):
        assert window_sums(trips, k) == brute(trips, k), "sai với k = %d" % k
    assert window_sums(trips, 24) == [sum(trips)]
    assert window_sums(trips, 1) == trips
    assert window_sums(trips, 0) == []
    assert window_sums(trips, 25) == []
    assert window_sums([], 1) == []
    assert window_sums(trips, -3) == []
    assert trips == original, "không được sửa list gốc"

    rng = random.Random(22)
    for _ in range(200):
        values = [rng.randint(0, 30) for _ in range(rng.randint(0, 12))]
        k = rng.randint(-1, 13)
        assert window_sums(values, k) == brute(values, k), (values, k)


def check_best():
    trips = make_trips()
    for k in (1, 2, 3, 6, 24):
        sums = brute(trips, k)
        assert busiest(trips, k) == (sums.index(max(sums)), max(sums))
        assert quietest(trips, k) == (sums.index(min(sums)), min(sums))

    assert busiest(trips, 1) == (8, 510)
    assert busiest([5, 5, 5, 5], 2) == (0, 10)
    assert quietest([5, 5, 5, 5], 2) == (0, 10)
    assert quietest([9, 1, 1, 9, 1, 1], 2) == (1, 2)
    assert busiest(trips, 25) is None
    assert quietest([], 1) is None
    assert moving_average([10, 20, 40, 5], 3) == [23.3, 21.7]
    assert moving_average(trips, 24) == [round(sum(trips) / 24, 1)]
    assert moving_average(trips, 30) == []


def check_big():
    rng = random.Random(22)
    trips = [rng.randint(0, 900) for _ in range(300000)]
    sums = run_limited(
        lambda: window_sums(trips, 100000), 2,
        "300.000 giờ, khung 100.000 giờ phải xong trong 2 giây"
    )
    assert len(sums) == 200001
    assert sums[0] == sum(trips[:100000])
    assert sums[-1] == sum(trips[-100000:])
    got = run_limited(lambda: busiest(trips, 100000), 2, "busiest phải xong trong 2 giây")
    assert got == (sums.index(max(sums)), max(sums))


def check_cli():
    out = run_cli()
    appear_in_order(out, [
        "23h: 70 chuyến",
        "Có 24 giờ",
        "Đông nhất: 17h-19h, 1410 chuyến",
        "Đông nhất: 8h-8h, 510 chuyến",
        "Vắng nhất: 2h-4h, 45 chuyến",
        "Vắng nhất: 0h-23h, 5550 chuyến",
        "Trung bình trượt 6 giờ (19 khung): 28.3 51.7 117.5 200.0 248.3 281.7 315.0 341.7 318.3 268.3 256.7 271.7 308.3 336.7 360.0 375.0 371.7 341.7 273.3",
        "Trung bình trượt 24 giờ (1 khung): 231.2",
        "Lỗi: Số giờ phải là số nguyên từ 1 đến 24",
        "Lỗi: Số giờ phải là số nguyên từ 1 đến 24",
        "Lỗi: Số giờ phải là số nguyên từ 1 đến 24",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Tạm biệt!",
    ])


CHECKS = [
    ("Tổng mọi khung k giờ: k = 1, k = cả ngày, k không hợp lệ", check_sums),
    ("Khung đông/vắng nhất, hòa chọn sớm nhất, trung bình trượt", check_best),
    ("300.000 giờ với khung 100.000 giờ trong 2 giây", check_big),
    ("Chạy main.py theo kịch bản menu tự động", check_cli),
]

KEYS = [
    "1", "2", "3", "2", "1", "3", "3", "3", "24", "4", "6",
    "4", "24", "2", "0", "2", "25", "3", "abc", "7", "5",
]


if __name__ == "__main__":
    passed = 0
    for name, check in CHECKS:
        try:
            check()
            print("ĐẠT      |", name)
            passed += 1
        except AssertionError as error:
            print("CHƯA ĐẠT |", name, "-", error)
        except Exception as error:
            print("LỖI      |", name, "-", type(error).__name__, error)
    print(f"Kết quả: {passed}/{len(CHECKS)} mục đạt")
