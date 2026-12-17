import sqlite3
from contextlib import closing
from pathlib import Path


def connect(database_path):
    connection = sqlite3.connect(database_path)
    # Так к колонкам можно обращаться по имени, например row["last_name"].
    connection.row_factory = sqlite3.Row
    return connection


def create_table(database_path):
    schema = Path(__file__).with_name("schema.sql")
    with closing(connect(database_path)) as connection:
        connection.executescript(schema.read_text(encoding="utf-8"))


def load_students(database_path):
    with closing(connect(database_path)) as connection:
        rows = connection.execute("SELECT * FROM students ORDER BY id").fetchall()

    students = []
    for row in rows:
        students.append(dict(row))
    return students


def save_student(database_path, student):
    # SQLite подставляет значения из словаря по именам после двоеточия.
    sql = """
        INSERT INTO students (
            last_name, first_name, patronymic, gender, nationality, height, weight,
            birth_date, phone, postal_code, country, region, district, city, street,
            house, apartment, university, course, student_group, average_grade, specialty
        ) VALUES (
            :last_name, :first_name, :patronymic, :gender, :nationality, :height, :weight,
            :birth_date, :phone, :postal_code, :country, :region, :district, :city, :street,
            :house, :apartment, :university, :course, :student_group, :average_grade, :specialty
        )
    """
    with closing(connect(database_path)) as connection:
        connection.execute(sql, student)
        connection.commit()


def delete_students(database_path, student_ids):
    deleted = 0
    with closing(connect(database_path)) as connection:
        for student_id in student_ids:
            result = connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
            deleted += result.rowcount
        connection.commit()
    return deleted
