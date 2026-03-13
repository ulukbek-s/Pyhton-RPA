## Описание

Скрипт на Python для:
- парсинга отчётов `RpaBank_report.txt` и `Pindodo_report.txt` из папок `RPA` и `PINDODO`;
- сохранения данных в Excel;
- сверки транзакций между отчётами с разнесением по листам:
  - `Успешные`,
  - `RpaBank_неуспешные`,
  - `Pindodo_неуспешные`.

## Требования

- Python 3.10+;
- библиотеки из `requirements.txt`:
  - pandas;
  - openpyxl;
  - loguru;
  - pyinstaller (для сборки exe).

## Установка

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Запуск скрипта

1. Поместите файлы отчётов в директории:
   - `RPA/RpaBank_report.txt`
   - `PINDODO/Pindodo_report.txt`
2. Запустите:

```bash
python main.py
```

3. Результат сверки будет сохранён в файле:
   - `output/reconciliation_result.xlsx`

## Логирование

Логи пишутся:
- в консоль;
- в файл `logs/app.log` (ротация по 1 МБ, хранится несколько файлов).

## Сборка exe

```bash
pyinstaller --onefile --name data_matcher main.py
```

После сборки исполняемый файл будет находиться в папке `dist` под именем `data_matcher.exe`. Его можно запускать на другой Windows‑машине без установленного Python (нужно только скопировать вместе с папками `RPA` и `PINDODO`).
