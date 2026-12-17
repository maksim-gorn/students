from datetime import date
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

from database import create_table, delete_students, load_students, save_student
from validation import (
    MAX_SQLITE_INTEGER,
    MIN_AGE,
    NAME_PATTERN,
    PHONE_PATTERN,
    POSTAL_PATTERN,
    latest_birth_date,
    parse_value,
    validate_student,
)


app = Flask(__name__)
app.config["DATABASE"] = Path(__file__).with_name("students.db")
create_table(app.config["DATABASE"])

FIELD_LABELS = {
    "last_name": "Фамилия",
    "first_name": "Имя",
    "patronymic": "Отчество",
    "gender": "Пол",
    "nationality": "Национальность",
    "height": "Рост, см",
    "weight": "Вес, кг",
    "birth_date": "Дата рождения",
    "phone": "Номер телефона",
    "postal_code": "Почтовый индекс",
    "country": "Страна",
    "region": "Область",
    "district": "Район",
    "city": "Город",
    "street": "Улица",
    "house": "Дом",
    "apartment": "Квартира",
    "university": "ВУЗ",
    "course": "Курс",
    "student_group": "Группа",
    "average_grade": "Средний балл",
    "specialty": "Специальность",
}


def ignore_case(value):
    if isinstance(value, str):
        return value.casefold()
    return value


def find_students(students, field, value):
    value = ignore_case(value)
    found = []
    for student in students:
        if ignore_case(student[field]) == value:
            found.append(student)
    return found


def sort_students(students, field, descending):
    # Ключ сортировки — значение выбранного поля каждой анкеты.
    return sorted(students, key=lambda student: ignore_case(student[field]), reverse=descending)


@app.get("/")
def index():
    search_field = request.args.get("search_field", "")
    query = request.args.get("query", "")
    sort_field = request.args.get("sort_field", "")
    direction = request.args.get("direction", "asc")

    students = load_students(app.config["DATABASE"])
    search_error = ""

    if search_field in FIELD_LABELS:
        try:
            search_value = parse_value(search_field, query)
            students = find_students(students, search_field, search_value)
        except ValueError as error:
            search_error = f"{FIELD_LABELS[search_field]}: {error}."
            students = []

    if sort_field in FIELD_LABELS:
        students = sort_students(students, sort_field, direction == "desc")

    for student in students:
        student["full_name"] = student["last_name"] + " " + student["first_name"]
        if student["patronymic"]:
            student["full_name"] += " " + student["patronymic"]

    sort_order = "ascending"
    if direction == "desc":
        sort_order = "descending"

    return render_template(
        "index.html",
        students=students,
        fields=FIELD_LABELS,
        search_field=search_field,
        query=query,
        sort_field=sort_field,
        direction=direction,
        sort_order=sort_order,
        search_error=search_error,
        saved=request.args.get("saved") == "1",
        deleted=request.args.get("deleted", type=int),
    )


@app.route("/students/add", methods=["GET", "POST"])
def add():
    values = {}
    errors = {}
    status = 200
    birth_date_limit = latest_birth_date(date.today()).isoformat()
    saved = request.method == "GET" and request.args.get("saved") == "1"

    if request.method == "POST":
        for field in FIELD_LABELS:
            values[field] = request.form.get(field, "")

        student, errors = validate_student(values, birth_date_limit)
        if not errors:
            save_student(app.config["DATABASE"], student)
            if request.form.get("action") == "continue":
                return redirect(url_for("add", saved=1))
            return redirect(url_for("index", saved=1))

        status = 422

    return render_template(
        "add.html",
        fields=FIELD_LABELS,
        values=values,
        errors=errors,
        saved=saved,
        birth_date_limit=birth_date_limit,
        min_age=MIN_AGE,
        max_course=MAX_SQLITE_INTEGER,
        name_pattern=NAME_PATTERN,
        phone_pattern=PHONE_PATTERN,
        postal_pattern=POSTAL_PATTERN,
    ), status


@app.post("/students/delete")
def delete():
    student_ids = []
    for student_id in request.form.getlist("student_id", type=int):
        if 1 <= student_id <= MAX_SQLITE_INTEGER:
            student_ids.append(student_id)

    count = delete_students(app.config["DATABASE"], student_ids)
    return redirect(url_for("index", deleted=count))


if __name__ == "__main__":
    app.run()
