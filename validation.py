import math
import re
from datetime import date
from unicodedata import category


MIN_AGE = 16
MAX_SQLITE_INTEGER = 2**63 - 1
OPTIONAL_FIELDS = ("patronymic", "district", "apartment")
NAME_FIELDS = ("last_name", "first_name", "patronymic")
NUMBER_FIELDS = ("height", "weight", "average_grade")
NAME_SEPARATORS = " .'’‐‑-"

# Эти шаблоны проверяет браузер через атрибут pattern.
NAME_PATTERN = r"(?=.*\p{L})[\p{L}\p{M} .'’‐‑\-]+"
POSTAL_PATTERN = r" *[\p{L}\p{N}]+(?:[ \-]+[\p{L}\p{N}]+)* *"

# Телефон содержит 7–15 цифр. Можно использовать +, скобки и разделители.
PHONE_SPACE = r"[ \u00a0\u202f]*"
PHONE_PART = r"(?:[0-9]|\([0-9]+\))"
PHONE_PATTERN = (
    r"(?=(?:[^0-9]*[0-9]){7,15}[^0-9]*$)"
    rf"{PHONE_SPACE}\+?{PHONE_PART}"
    rf"(?:{PHONE_SPACE}(?:-{PHONE_SPACE})?{PHONE_PART})*{PHONE_SPACE}"
)


def latest_birth_date(today):
    year = today.year - MIN_AGE
    try:
        return today.replace(year=year)
    except ValueError:
        # 29 февраля может отсутствовать в нужном году.
        return date(year, 2, 28)


def parse_value(field, text):
    # Преобразуем строки из формы в числа и даты. Это нужно и при поиске.
    text = text.strip()
    if not text:
        if field in OPTIONAL_FIELDS:
            return ""
        raise ValueError("заполните поле")

    if field == "gender":
        for option in ("Мужской", "Женский"):
            if text.casefold() == option.casefold():
                return option
        raise ValueError("укажите «Мужской» или «Женский»")

    if field == "birth_date":
        try:
            birthday = date.fromisoformat(text)
        except ValueError:
            raise ValueError("укажите дату в формате ГГГГ-ММ-ДД") from None
        if birthday > date.today():
            raise ValueError("дата рождения не может быть в будущем")
        return birthday.isoformat()

    if field == "course":
        try:
            course = int(text)
        except ValueError:
            raise ValueError("введите целое число") from None
        if not 1 <= course <= MAX_SQLITE_INTEGER:
            raise ValueError("введите допустимый номер курса (от 1)")
        return course

    if field in NUMBER_FIELDS:
        try:
            number = float(text.replace(",", "."))
        except ValueError:
            raise ValueError("введите число") from None
        if not math.isfinite(number):
            raise ValueError("введите конечное число")
        if field == "average_grade" and number < 0:
            raise ValueError("средний балл должен быть не меньше нуля")
        if field in ("height", "weight") and number <= 0:
            raise ValueError("введите число больше нуля")
        return number

    return text


def valid_name(text):
    has_letter = False
    for letter in text:
        if letter.isalpha():
            has_letter = True
        elif letter not in NAME_SEPARATORS and not category(letter).startswith("M"):
            return False
    return has_letter


def check_new_value(field, value, birth_date_limit):
    # Эти требования относятся к новым анкетам. Поиск работает и по старым данным.
    if value == "":
        return
    if field == "birth_date" and value > birth_date_limit:
        raise ValueError(f"студенту должно быть не менее {MIN_AGE} лет")
    if field == "phone" and not re.fullmatch(PHONE_PATTERN, value):
        raise ValueError("укажите от 7 до 15 цифр, например +7 (900) 123-45-67")
    if field == "postal_code" and not re.fullmatch(r"[^\W_]+(?:[ -]+[^\W_]+)*", value):
        raise ValueError("укажите почтовый индекс буквами и цифрами. Можно использовать пробел и дефис")
    if field in NAME_FIELDS and not valid_name(value):
        raise ValueError("введите имя буквами. Можно использовать пробел, дефис, точку и апостроф")


def validate_student(values, birth_date_limit):
    student = {}
    errors = {}
    for field in values:
        try:
            value = parse_value(field, values[field])
            check_new_value(field, value, birth_date_limit)
            student[field] = value
        except ValueError as error:
            errors[field] = f"{error}."
    return student, errors
