def clean_isbn(raw: str) -> str:

    return raw.replace("-", "").replace(" ", "").upper()


def is_valid_isbn10(raw: str) -> bool:

    s = clean_isbn(raw)
    if len(s) != 10:
        return False

    total = 0
    for i in range(9):
        if not s[i].isdigit():
            return False
        total += int(s[i]) * (10 - i)

    last_char = s[9]
    if last_char == "X":
        total += 10
    elif last_char.isdigit():
        total += int(last_char)
    else:
        return False

    return total % 11 == 0


def is_valid_isbn13(raw: str) -> bool:

    s = clean_isbn(raw)
    if len(s) != 13 or not s.isdigit():
        return False

    total = 0
    for i in range(12):
        weight = 1 if i % 2 == 0 else 3
        total += int(s[i]) * weight

    check_digit = (10 - (total % 10)) % 10
    return check_digit == int(s[12])
