import csv
from datetime import datetime
from pathlib import Path
from math import isfinite

ROOT = Path(__file__).resolve().parents[1]


def load_data(path=ROOT / "data" / "source.csv"):
    rows = []
    required = ["City", "Product line", "Unit price", "Quantity", "Date"]
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for key in required:
            if key not in (reader.fieldnames or []):
                raise ValueError(f"Нет столбца {key}")
        for row in reader:
            for key in required:
                if not row[key] or not row[key].strip():
                    raise ValueError(f"Строка {reader.line_num}: пустое поле {key}")
            try:
                row["Unit price"] = float(row["Unit price"])
                row["Quantity"] = int(row["Quantity"])
                if not isfinite(row["Unit price"]) or row["Unit price"] <= 0 or row["Quantity"] <= 0:
                    raise ValueError
            except ValueError:
                raise ValueError(f"Строка {reader.line_num}: проверьте цену и количество") from None
            try:
                row["Date"] = datetime.strptime(row["Date"], "%m/%d/%Y").date()
            except ValueError:
                raise ValueError(f"Строка {reader.line_num}: нужна дата месяц/день/год") from None
            rows.append(row)
    if not rows:
        raise ValueError("Нет записей о продажах")
    return rows
