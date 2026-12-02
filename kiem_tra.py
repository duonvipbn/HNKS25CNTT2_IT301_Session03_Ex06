"""Kiểm tra các hàm nghiệp vụ và luồng CLI của sổ quỹ Circle K."""
import subprocess
import sys
import timeit

from so_quy import (
    OPENING,
    add_tx,
    balance,
    benchmark,
    make_big_book,
    make_book,
    money,
    next_code,
    running_balances,
    top_expenses,
    totals,
)


def raises(message, task):
    try:
        task()
    except ValueError as error:
        assert str(error) == message, f'Báo "{error}", cần "{message}"'
        return
    raise AssertionError(f'Phải báo lỗi "{message}"')


def check_balance_and_running_totals():
    book = make_book()
    expected = [2450000, 2330000, 3310000, 3010000, 3225000, 3150000]
    assert running_balances(book) == expected
    assert balance(book) == expected[-1]
    assert running_balances([]) == []
    assert balance([]) == OPENING
    large_book = make_big_book(40000)
    elapsed = timeit.timeit(lambda: running_balances(large_book), number=1)
    assert elapsed < 1.0, f"40.000 giao dịch mất {elapsed:.3f}s, vượt giới hạn 1 giây"


def check_add_and_validation():
    book = make_book()
    original = [tx[:] for tx in book]
    assert add_tx(book, " chi ", "3150000") == ["GD007", "CHI", 3150000]
    assert balance(book) == 0
    before_invalid = [tx[:] for tx in book]
    raises("Không đủ tiền trong quỹ: số dư 0đ", lambda: add_tx(book, "CHI", "1"))
    raises("Loại giao dịch phải là THU hoặc CHI", lambda: add_tx(book, "OTHER", "1"))
    for bad_amount in ("0", "-5", "1.5", "chữ"):
        raises("Số tiền phải là số nguyên dương", lambda: add_tx(book, "THU", bad_amount))
    assert book == before_invalid
    assert len(original) == 6


def check_codes_totals_and_exact_balance():
    book = make_book()
    assert next_code(book) == "GD007"
    assert totals(book) == (1645000, 495000, 3150000)
    tx = add_tx(book, "CHI", str(balance(book)))
    assert tx == ["GD007", "CHI", 3150000]
    assert balance(book) == 0


def check_top_expenses_is_stable_and_non_mutating():
    book = [["A", "CHI", 50], ["B", "CHI", 100], ["C", "CHI", 100], ["D", "THU", 900]]
    snapshot = [tx[:] for tx in book]
    assert top_expenses(book, 3) == [book[1], book[2], book[0]]
    assert book == snapshot
    assert top_expenses([["A", "THU", 10]], 3) == []
    raises("Số giao dịch phải là số nguyên dương", lambda: top_expenses(book, 0))


def check_benchmark():
    rows = benchmark((100, 200), number=1)
    assert [row[0] for row in rows] == [100, 200]
    assert all(len(row) == 3 and row[1] > 0 and row[2] > 0 for row in rows)


def check_cli():
    keys = "\n".join(
        [
            "1", "1",
            "2", "chi", "99999999",
            "2", "CHI", "500000",
            "1", "2", "2",
            "3", "1",
            "4", "bad",
            "9",
            "5",
        ]
    ) + "\n"
    result = subprocess.run(
        [sys.executable, "main.py"],
        input=keys,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    output = result.stdout
    expected = [
        "GD001 | THU | 450.000đ | số dư 2.450.000đ",
        "Lỗi: Không đủ tiền trong quỹ: số dư 3.150.000đ",
        "Đã ghi GD007. Số dư: 2.650.000đ",
        "Tổng thu: 1.645.000đ",
        "Tổng chi: 995.000đ",
        "Số dư: 2.650.000đ",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Chốt ca với số dư 2.650.000đ. Tạm biệt!",
    ]
    position = 0
    for message in expected:
        found = output.find(message, position)
        assert found >= 0, f'Không thấy "{message}" hoặc sai thứ tự'
        position = found + len(message)


CHECKS = [
    ("số dư cuối và số dư sau từng giao dịch", check_balance_and_running_totals),
    ("ghi giao dịch, từ chối dữ liệu sai và chi vượt quỹ", check_add_and_validation),
    ("mã giao dịch, tổng thu chi và chi đúng bằng số dư", check_codes_totals_and_exact_balance),
    ("top chi ổn định và không đổi sổ", check_top_expenses_is_stable_and_non_mutating),
    ("benchmark trả đủ thời gian và kích thước list", check_benchmark),
    ("chạy CLI với dữ liệu hợp lệ và sai", check_cli),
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
