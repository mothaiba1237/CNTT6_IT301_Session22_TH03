"""Chương trình menu dòng lệnh xem khung giờ đông chuyến của Be."""
from chuyen_theo_gio import (
    make_trips, check_window, busiest, quietest, moving_average
)


def show_menu():
    """In menu chính."""
    print()
    print("===== BE - KHUNG GIỜ ĐÔNG CHUYẾN =====")
    print("1. Xem số chuyến từng giờ")
    print("2. Khung giờ đông nhất")
    print("3. Khung giờ vắng nhất")
    print("4. Trung bình trượt")
    print("5. Thoát")


def span(start, k):
    """Đổi vị trí bắt đầu và độ dài thành chuỗi giờ."""
    return "%dh-%dh" % (start, start + k - 1)


def main():
    """Vòng lặp menu; mọi dữ liệu không hợp lệ đều được báo lỗi và cho nhập lại."""
    trips = make_trips()
    hours = len(trips)

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            for hour, count in enumerate(trips):
                print("%dh: %d chuyến" % (hour, count))
            print("Có %d giờ" % hours)

        elif choice in ("2", "3", "4"):
            try:
                k = check_window(input("Số giờ của khung: "), hours)
                if choice == "2":
                    result = busiest(trips, k)
                    if result is not None:
                        start, total = result
                        print("Đông nhất: %s, %d chuyến" % (span(start, k), total))
                elif choice == "3":
                    result = quietest(trips, k)
                    if result is not None:
                        start, total = result
                        print("Vắng nhất: %s, %d chuyến" % (span(start, k), total))
                else:
                    averages = moving_average(trips, k)
                    values = " ".join("%.1f" % value for value in averages)
                    print("Trung bình trượt %d giờ (%d khung): %s" %
                          (k, len(averages), values))
            except ValueError as error:
                print("Lỗi: %s" % error)

        elif choice == "5":
            print("Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
