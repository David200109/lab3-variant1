import math
import random
import subprocess

import matplotlib.pyplot as plt


def measure(arrays, repeats):
    sizes = list(arrays)
    order = []
    lines = []
    for i in range(repeats + 1):
        # Чередуем размеры очередей, чтобы нагрузка на ПК меньше влияла на замеры.
        random.shuffle(sizes)
        for n in sizes:
            numbers = arrays[n]
            random.shuffle(numbers)
            line = " ".join(map(str, numbers)) + "\n"
            lines.append(line * 2)  # Одинаковые данные для обеих сортировок.
            order.append(n)

    result = subprocess.run(
        ["./lab3.exe", "--benchmark"],
        input="".join(lines), text=True, capture_output=True, check=True
    )
    selection = {n: 0.0 for n in arrays}
    quick = {n: 0.0 for n in arrays}
    rows = result.stdout.splitlines()
    # Первый круг по всем размерам пропускаем: это прогрев.
    for i in range(len(sizes), len(order)):
        n = order[i]
        first, second = rows[i].split()
        selection[n] += float(first)
        quick[n] += float(second)

    times = []
    for n in arrays:
        times.append((selection[n] / repeats, quick[n] / repeats))
    return times


def selection_model(n):
    return n * n


def quick_model(n):
    return n * math.log2(n)


def approximation(sizes, times, model):
    # Для кривой t = k * f(n) подбираем k методом наименьших квадратов.
    numerator = 0
    denominator = 0
    for n, t in zip(sizes, times):
        x = model(n)
        numerator += x * t
        denominator += x * x
    return numerator / denominator


def draw_curve(ax, sizes, times, model, color, marker, label):
    k = approximation(sizes, times, model)
    x = range(sizes[0], sizes[-1] + 1)
    y = [k * model(n) for n in x]
    ax.plot(x, y, color=color, label=label)
    ax.plot(sizes, times, marker, color=color, markersize=3)


def plot(ax, sizes, times, title):
    selection, quick = zip(*times)
    draw_curve(ax, sizes, selection, selection_model, "tab:blue", "o", "Прямой выбор · a·n²")
    draw_curve(ax, sizes, quick, quick_model, "tab:orange", "s", "Хоар · b·n·log₂ n")
    ax.set_title(title)
    ax.set_xlabel("Количество чисел")
    ax.set_ylabel("Время, мс")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=9)


random.seed(42)
big_sizes = [500, 1000, 2000, 3000, 4000, 5000]
small_sizes = [5, 10, 15, 20, 30, 40, 50, 70, 100, 150, 200]
big_arrays = {}
for n in big_sizes:
    with open(f"array_{n}.txt", encoding="utf-8") as file:
        big_arrays[n] = list(map(int, file.read().split()))
big_times = measure(big_arrays, 9)

small_arrays = {}
for n in small_sizes:
    small_arrays[n] = [random.randint(-1000, 1000) for i in range(n)]
small_times = measure(small_arrays, 151)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
plot(ax1, big_sizes, big_times, "Большие очереди (500–5000)")
plot(ax2, small_sizes, small_times, "Малые очереди (5–200)")
ax1.set_xticks(big_sizes)
ax2.set_xticks([5, 25, 50, 75, 100, 125, 150, 175, 200])

# На общей шкале время быстрой сортировки почти не видно.
detail = ax1.inset_axes([0.11, 0.43, 0.41, 0.30])
draw_curve(detail, big_sizes, [b for a, b in big_times], quick_model, "tab:orange", "s", "Хоар")
detail.set_title("Быстрая сортировка · мс", fontsize=10)
detail.set_xticks([500, 2000, 3500, 5000])
detail.tick_params(labelsize=9)
detail.grid(alpha=0.3)

# Увеличиваем первые четыре точки и переводим миллисекунды в микросекунды.
zoom = ax2.inset_axes([0.09, 0.41, 0.42, 0.32])
zoom.plot(small_sizes[:4], [a * 1000 for a, b in small_times[:4]], "o-", markersize=3)
zoom.plot(small_sizes[:4], [b * 1000 for a, b in small_times[:4]], "s-", markersize=3)
zoom.set_xticks(small_sizes[:4])
zoom.set_title("5–20 чисел · среднее, мкс", fontsize=10)
zoom.tick_params(labelsize=9)
zoom.grid(alpha=0.3)

fig.text(0.5, 0.02, "На основных графиках точки показывают среднее время, а линии — аппроксимацию методом наименьших квадратов.",
         ha="center", fontsize=10)
plt.tight_layout(rect=[0, 0.06, 1, 1])
plt.savefig("graph.png", dpi=150)
plt.show()
