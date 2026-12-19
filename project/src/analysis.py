import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from load_data import ROOT, load_data


def revenue(rows):
    for row in rows:
        # Стоимость без налога. Округляем произведение до сотых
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


# доп показатель
def city_share(rows, cities):
    shares = []
    for row in rows:
        share = 100 * row["revenue"] / cities[row["City"]]
        shares.append(share)
    return ["", "Доля продажи в выручке своего города",
            f"Средняя доля по всем строкам: {sum(shares) / len(shares):.3f} %",
            f"Максимальная доля: {max(shares):.3f} %"]


def numpy_analysis(rows):
    values = np.array([row["Unit price"] for row in rows])
    # Булева маска отбирает цены выше среднего
    above_average = values[values > values.mean()]
    table = np.array([[row["Unit price"], row["Quantity"]] for row in rows])
    # shape показывает размеры массива: количество элементов
    # для одномерного массива, количество строк и столбцов для двумерного
    return ["", "РЕЗУЛЬТАТЫ NUMPY",
            f"Форма массива цен: {values.shape}",
            f"Средняя цена: {values.mean():.5f} ден. ед.",
            f"Максимальная цена: {values.max():.2f} ден. ед.",
            f"Цен выше среднего: {len(above_average)}",
            f"Форма таблицы: {table.shape}",
            "Первые три строки (цена в ден. ед., количество в шт.):",
            str(table[:3, :2])]


def save_chart(fig, ax, name, title, xlabel, ylabel):
    ax.set_title(title, loc="left", pad=18, fontsize=16, weight="bold", color="#163449")
    ax.set_xlabel(xlabel, labelpad=10)
    ax.set_ylabel(ylabel, labelpad=10)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dce6ea")
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(ROOT / "charts" / name, dpi=160, bbox_inches="tight")
    plt.close(fig)


def charts(rows, categories, months):
    (ROOT / "charts").mkdir(exist_ok=True)
    plt.rcParams.update({"figure.figsize": (10, 5), "font.size": 11})
    prices = [row["Unit price"] for row in rows]
    quantities = [row["Quantity"] for row in rows]
    money = "Выручка до налога, ден. ед."
    price_label = "Цена за единицу, ден. ед."

    fig, ax = plt.subplots()
    dates = sorted(months)
    ax.plot(dates, [months[d] for d in dates], marker="o", lw=3, color="#087f78")
    ax.margins(x=0.1, y=0.18)
    for date in dates:
        ax.annotate(f"{months[date]:.2f}", (date, months[date]),
                    xytext=(0, 10), textcoords="offset points", ha="center")
    save_chart(fig, ax, "line.png", "Динамика выручки по месяцам", "Месяц", money)

    labels = {"Food and beverages": "Еда и\nнапитки",
              "Sports and travel": "Спорт и\nтуризм",
              "Electronic accessories": "Электронные\nаксессуары",
              "Fashion accessories": "Модные\nаксессуары",
              "Home and lifestyle": "Дом и\nбыт",
              "Health and beauty": "Здоровье и\nкрасота"}
    fig, ax = plt.subplots()
    keys = sorted(categories, key=categories.get, reverse=True)
    bars = ax.bar([labels.get(k, k) for k in keys], [categories[k] for k in keys],
                  color="#285978", width=0.7)
    bars[0].set_color("#087f78")
    ax.bar_label(bars, fmt="%.2f", padding=4, fontsize=10)
    ax.set_ylim(bottom=0, top=max(categories.values()) * 1.15)
    save_chart(fig, ax, "bar.png", "Выручка по категориям товаров", "Категория", money)

    fig, ax = plt.subplots()
    ax.hist(prices, bins=12, color="#087f78", edgecolor="white")
    save_chart(fig, ax, "histogram.png", "Распределение цен товаров",
               price_label, "Количество наблюдений")

    fig, ax = plt.subplots()
    ax.scatter(prices, quantities, alpha=0.5, color="#285978", s=25, linewidths=0)
    ax.set_yticks(sorted(set(quantities)))
    save_chart(fig, ax, "scatter.png", "Связь цены и количества товаров",
               price_label, "Количество в записи, шт.")


def main():
    try:
        rows = load_data()
        revenue(rows)
        categories = group_totals(rows, "Product line")
        months = group_totals(rows, "month")
        cities = group_totals(rows, "City")
        lines = summary(rows)
        lines.extend(describe("Выручка по категориям", categories))
        lines.extend(describe("Выручка по месяцам", months))
        lines.extend(describe("Выручка по городам", cities))
        lines.append(compare(cities))
        lines.extend(city_share(rows, cities))
        lines.extend(numpy_analysis(rows))
        charts(rows, categories, months)
        result = "\n".join(lines)
        (ROOT / "results").mkdir(exist_ok=True)
        (ROOT / "results" / "answers.txt").write_text(result + "\n", encoding="utf-8")
        print(result)
    except FileNotFoundError:
        raise SystemExit("Файл не найден. Проверьте data/source.csv.")
    except ValueError as error:
        raise SystemExit(f"Ошибка данных: {error}")
    except OSError:
        raise SystemExit("Проверьте доступ к файлам проекта.")


if __name__ == "__main__":
    main()
