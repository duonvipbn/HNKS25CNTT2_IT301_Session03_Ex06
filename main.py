"""Chương trình menu dòng lệnh sổ quỹ Circle K. Chạy: python main.py"""
from so_quy import make_book, money, balance, running_balances, add_tx, totals, top_expenses, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== CIRCLE K LÊ LỢI - SỔ QUỸ TRONG CA =====")
    print("1. Xem sổ quỹ")
    print("2. Ghi giao dịch")
    print("3. Báo cáo")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def format_tx(tx):
    """Một dòng giao dịch: "GD001 | THU | 450.000đ"."""
    return f"{tx[0]} | {tx[1]} | {money(tx[2])}"


def view_menu(book):
    """Chức năng 1, menu phụ: 1 toàn bộ kèm số dư sau mỗi giao dịch; 2 k giao dịch gần nhất (mới nhất trước)."""
    if not book:
        print("Sổ quỹ đang trống.")
        return

    print("1. Toàn bộ kèm số dư  2. k giao dịch gần nhất")
    choice = input("Chọn cách xem: ").strip()
    if choice == "1":
        balances = running_balances(book)
        for tx, current_balance in zip(book, balances):
            print(f"{format_tx(tx)} | số dư {money(current_balance)}")
    elif choice == "2":
        count_text = input("Số giao dịch: ")
        try:
            count = _parse_positive(count_text, "Số giao dịch phải là số nguyên dương")
            for tx in reversed(book[-count:]):
                print(format_tx(tx))
        except ValueError as error:
            print(f"Lỗi: {error}")
    else:
        print("Lựa chọn không hợp lệ.")


def add_menu(book):
    """Chức năng 2: hỏi loại và số tiền; in mã mới và số dư hoặc "Lỗi: <thông báo>"."""
    kind = input("Loại (THU/CHI): ")
    amount = input("Số tiền (đồng): ")
    try:
        tx = add_tx(book, kind, amount)
        print(f"Đã ghi {tx[0]}. Số dư: {money(balance(book))}")
    except ValueError as error:
        print(f"Lỗi: {error}")


def report_menu(book):
    """Chức năng 3, menu phụ: 1 tổng thu, tổng chi, số dư; 2 top 3 khoản chi lớn nhất."""
    print("1. Tổng thu, tổng chi, số dư  2. Top 3 khoản chi lớn nhất")
    choice = input("Chọn báo cáo: ").strip()
    if choice == "1":
        income, expenses, current_balance = totals(book)
        print(f"Tổng thu: {money(income)}")
        print(f"Tổng chi: {money(expenses)}")
        print(f"Số dư: {money(current_balance)}")
    elif choice == "2":
        biggest = top_expenses(book, 3)
        if not biggest:
            print("Chưa có khoản chi nào.")
        else:
            for tx in biggest:
                print(format_tx(tx))
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian tính số dư và kích thước list sổ với n = 20.000, 40.000, 80.000."""
    rows = benchmark(SIZES)
    print("n | tính số dư (ms) | getsizeof list sổ (byte)")
    previous_time = None
    for size, elapsed_ms, list_size in rows:
        line = f"{size} | {elapsed_ms:.2f}"
        if previous_time is not None and previous_time > 0:
            line += f" (x{elapsed_ms / previous_time:.1f})"
        print(f"{line} | {list_size}")
        previous_time = elapsed_ms


def _parse_positive(text, message):
    """Đổi dữ liệu người dùng nhập thành số nguyên dương."""
    normalized = text.strip()
    if not normalized.isdecimal() or int(normalized) <= 0:
        raise ValueError(message)
    return int(normalized)


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    book = make_book()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            return

        if choice == "1":
            view_menu(book)
        elif choice == "2":
            add_menu(book)
        elif choice == "3":
            report_menu(book)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print(f"Chốt ca với số dư {money(balance(book))}. Tạm biệt!")
            return
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
