# Студенты

Курсовая работа на Flask. Предметная область - студент. Анкеты хранятся в файле SQLite `students.db`, который создаётся рядом с `app.py` при первом запуске. Интерфейс использует HTML-формы, CSS и JavaScript для показа ошибок при вводе.

## Запуск в Windows

Если папка `.venv` уже настроена, запустите приложение из PowerShell командой `.\.venv\Scripts\python.exe app.py`.

Для первой настройки из папки проекта выполните команды ниже. Нужен Python 3.9 или новее.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Откройте http://127.0.0.1:5000
