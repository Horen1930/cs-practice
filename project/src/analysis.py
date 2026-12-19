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


def group_totals(rows, field):
    totals = {}
    for row in rows:
        key = row[field]
        totals[key] = totals.get(key, 0) + row["revenue"]
    return totals


def describe(title, totals):
    lines = ["", title + " (ден. ед.)"]
    for key in sorted(totals):
        lines.append(f"{key}: {totals[key]:.2f}")
    best = max(totals, key=totals.get)
    lines.append(f"Максимум — {best}: {totals[best]:.2f}")
    return lines


def compare(cities):
    first, second = "Yangon", "Mandalay"
    if first not in cities or second not in cities:
        raise ValueError("Для сравнения нужны Yangon и Mandalay")
    difference = round(cities[first] - cities[second], 2)
    if difference == 0:
        return f"{first} и {second}: выручка одинакова, разница 0."
    leader = first if difference > 0 else second
    return (f"Из городов {first} и {second} лидирует {leader}. "
            f"Разница: {abs(difference):.2f} ден. ед.")


def city_share(rows, cities):
    # Знаменатель — вся выручка города этой записи за период.
    shares = []
    for row in rows:
        share = 100 * row["revenue"] / cities[row["City"]]
        shares.append(share)
    return ["", "Доля продажи в выручке своего города",
            f"Средняя доля по всем строкам: {sum(shares) / len(shares):.3f} %",
            f"Максимальная доля: {max(shares):.3f} %"]


def numpy_analysis(rows):
    values = np.array([row["Unit price"] for row in rows])
    # Маска оставляет только цены строго выше среднего.
    above_average = values[values > values.mean()]
    table = np.array([[row["Unit price"], row["Quantity"]] for row in rows])
    # shape показывает длину вектора или число строк и столбцов.
    return ["", "РЕЗУЛЬТАТЫ NUMPY",
            f"Форма массива цен: {values.shape}",
            f"Средняя цена: {values.mean():.5f} ден. ед.",
            f"Максимальная цена: {values.max():.2f} ден. ед.",
            f"Цен выше среднего: {len(above_average)}",
            f"Форма таблицы: {table.shape}",
            "Первые три строки (цена в ден. ед., количество в шт.):",
            str(table[:3, :2])]
