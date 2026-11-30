from main import clean_isbn, is_valid_isbn10, is_valid_isbn13


def test_clean_isbn():
    assert clean_isbn(" 0-306-40615-2 ") == "0306406152"
    assert clean_isbn("0 8044 2957 X") == "080442957X"


def test_isbn10_valid():
    assert is_valid_isbn10("0-306-40615-2") is True
    assert is_valid_isbn10("0306406152") is True
    assert is_valid_isbn10("0-8044-2957-X") is True


def test_isbn10_invalid():
    assert is_valid_isbn10("0-306-40615-3") is False  # неверная сумма
    assert is_valid_isbn10("0-306-4061") is False  # короткая
    assert is_valid_isbn10("0-306-40615-2-1") is False  # длинная
    assert is_valid_isbn10("A306406152") is False  # буква в начале


def test_isbn13_valid():
    assert is_valid_isbn13("978-0-306-40615-7") is True
    assert is_valid_isbn13("9780306406157") is True


def test_isbn13_invalid():
    assert is_valid_isbn13("978-0-306-40615-8") is False  # неверная сумма
    assert is_valid_isbn13("978030640615") is False  # короткий
