import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from load_data import ROOT, load_data


def prepare(rows):
    for row in rows:
        # Стоимость без налога. Округляем произведение до сотых.
        row["revenue"] = round(row["Unit price"] * row["Quantity"], 2)
        row["month"] = row["Date"].strftime("%Y-%m")


def summary(rows):
    prices = [row["Unit price"] for row in rows]
    quantity = sum(row["Quantity"] for row in rows)
    total = sum(row["revenue"] for row in rows)
    return [
        "АНАЛИЗ ПРОДАЖ МАГАЗИНА",
        f"Прочитано строк без заголовка: {len(rows)}",
        f"Использовано строк: {len(rows)}",
        f"Средняя цена: {sum(prices) / len(rows):.2f} ден. ед.",
        f"Диапазон цен: {min(prices):.2f}–{max(prices):.2f} ден. ед.",
        f"Продано: {quantity} шт.",
        f"Выручка до налога: {total:.2f} ден. ед."
    ]
