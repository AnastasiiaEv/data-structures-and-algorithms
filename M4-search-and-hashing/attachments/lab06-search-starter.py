#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 6. Линейный, бинарный и интерполяционный поиск — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-06 и правилами использования генеративного ИИ
(docs/ai-verification.md).

Каждая функция поиска работает с отсортированным по неубыванию массивом
и возвращает пару (индекс найденного элемента или -1, число сравнений ключей).

Запуск: python lab06-search-starter.py --variant N
"""
from __future__ import annotations

import argparse
import bisect
import random
import statistics
import time

# ---------------------------------------------------------------------------
# 1. Алгоритмы поиска (реализуются вручную, без in/index/bisect в основной части)
# ---------------------------------------------------------------------------


def linear_search(a: list[int], key: int) -> tuple[int, int]:
    """Линейный поиск первого вхождения key.

    Возвращает (индекс первого вхождения или -1, число сравнений ключей).
    Ожидаемая сложность: O(n)
    """
    # TODO: реализовать проход слева направо со счётчиком сравнений
    comparisons = 0
    for i, x in enumerate(a):
        comparisons += 1
        if x == key:
            return i, comparisons
    return -1, comparisons


def binary_search(a: list[int], key: int) -> tuple[int, int]:
    """Бинарный поиск key в отсортированном массиве.

    Возвращает (индекс любого вхождения или -1, число сравнений ключей).
    Аккуратно поддерживайте инвариант обеих границ lo и hi: искомый элемент,
    если он есть, всегда лежит в текущем отрезке; цикл обязан завершаться.
    Ожидаемая сложность: O(log n)
    """
    # TODO: реализовать через инвариант границ lo <= hi (или lo < hi — но
    # TODO: тогда согласовать вычисление mid и сужение отрезка!)
    comparisons = 0
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        comparisons += 1
        if a[mid] == key:
            return mid, comparisons
        comparisons += 1
        if a[mid] < key:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, comparisons


def interpolation_search(a: list[int], key: int) -> tuple[int, int]:
    """Интерполяционный поиск key в отсортированном массиве.

    Возвращает (индекс любого вхождения или -1, число сравнений ключей).
    Позиция зонда: mid = lo + (key - a[lo]) * (hi - lo) // (a[hi] - a[lo]).
    Обязательно защититься от деления на ноль при a[hi] == a[lo] и от выхода
    key за пределы [a[lo], a[hi]]. Средняя сложность на равномерных данных:
     O(log log n) в среднем на равномерных данных; худший случай — O(n).
    """
    # TODO: реализовать с зондом по формуле интерполяции и счётчиком сравнений
    comparisons = 0
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        comparisons += 1
        if key < a[lo]:
            break
        comparisons += 1
        if key > a[hi]:
            break
        if a[hi] == a[lo]:
            return lo, comparisons
        mid = lo + (key - a[lo]) * (hi - lo) // (a[hi] - a[lo])
        comparisons += 1
        if a[mid] == key:
            return mid, comparisons
        comparisons += 1
        if a[mid] < key:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, comparisons


# ---------------------------------------------------------------------------
# 2. Данные по варианту: два распределения, присутствующие/отсутствующие ключи
# ---------------------------------------------------------------------------


def make_dataset(n: int, distribution: str, rng: random.Random) -> list[int]:
    """Отсортированный массив n ключей: 'uniform' — равномерное распределение,
    'exponential' — неравномерное (экспоненциальное, значения сгущаются у нуля)."""
    if distribution == "uniform":
        return sorted(rng.randint(0, 10 * n) for _ in range(n))
    if distribution == "exponential":
        return sorted(int(rng.expovariate(1.0 / 1000.0)) for _ in range(n))
    raise ValueError(f"неизвестное распределение: {distribution!r}")


def pick_keys(a: list[int], rng: random.Random, count: int,
              present: bool) -> list[int]:
    """count ключей для серии поисков: присутствующие берутся из массива,
    отсутствующие подбираются вне множества его значений."""
    if present:
        return [a[rng.randrange(len(a))] for _ in range(count)]
    have = set(a)
    hi = (a[-1] if a else 0) + 2
    keys: list[int] = []
    while len(keys) < count:
        k = rng.randint(-hi, hi)
        if k not in have:
            keys.append(k)
    return keys


# ---------------------------------------------------------------------------
# 3. Репрезентативные тесты и инварианты (шаги 1–3 методики верификации)
# ---------------------------------------------------------------------------

ALGORITHMS = [
    ("linear", linear_search),
    ("binary", binary_search),
    ("interpolation", interpolation_search),
]


def self_check() -> None:
    """Граничные случаи + сверка с эталоном (оператор in, list.index, bisect)."""
    for name, fn in ALGORITHMS:
        # Пустой массив: элемент не найден, сравнений нет.
        assert fn([], 1) == (-1, 0), f"{name}: пустой массив"
        # Один элемент: найден / не найден.
        assert fn([7], 7)[0] == 0, f"{name}: один элемент, ключ найден"
        assert fn([7], 3)[0] == -1, f"{name}: один элемент, ключ отсутствует"
        # Первый, последний и отсутствующие ключи (внутри и вне диапазона).
        a = [1, 3, 3, 5, 8, 13, 21]
        assert fn(a, 1)[0] == 0, f"{name}: первый элемент"
        assert fn(a, 21)[0] == len(a) - 1, f"{name}: последний элемент"
        assert fn(a, 4)[0] == -1, f"{name}: отсутствующий ключ внутри диапазона"
        assert fn(a, 100)[0] == -1, f"{name}: ключ вне диапазона"

    # Сверка с эталоном стандартной библиотеки на случайных массивах.
    rng = random.Random(0)
    for _ in range(300):
        a = sorted(rng.randint(0, 60) for _ in range(rng.randint(1, 40)))
        key = rng.randint(-5, 65)
        # Эталон присутствия ключа — bisect_left (и, эквивалентно, оператор in).
        j = bisect.bisect_left(a, key)
        present = j < len(a) and a[j] == key
        assert present == (key in a)
        for name, fn in ALGORITHMS:
            idx, cmp_count = fn(a, key)
            assert cmp_count >= 1, f"{name}: счётчик сравнений не ведётся"
            if present:
                # При дубликатах бинарный/интерполяционный могут вернуть
                # любое вхождение — проверяем значение по индексу.
                assert idx != -1 and a[idx] == key, f"{name}: ключ не найден"
            else:
                assert idx == -1, f"{name}: найден отсутствующий ключ"
        # Линейный поиск обязан возвращать первое вхождение — эталон list.index.
        if present:
            assert linear_search(a, key)[0] == a.index(key)
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 4. Бенчмарк: сравнения и время от n (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5      # число повторов серии замеров (берётся медиана)
N_KEYS = 200     # число ключей в одной серии поисков


def bench(fn, a: list[int], keys: list[int]) -> float:
    """Медиана времени одной серии поисков по REPEATS запускам, с прогревом."""
    for k in keys:  # прогрев — не учитывается
        fn(a, k)
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        for k in keys:
            fn(a, k)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def mean_comparisons(fn, a: list[int], keys: list[int]) -> float:
    """Среднее число сравнений ключей на один поиск."""
    return statistics.mean(fn(a, k)[1] for k in keys)


def run_benchmarks(seed: int) -> None:
    rng = random.Random(seed)
    for distribution in ("uniform", "exponential"):
        print(f"\nРаспределение: {distribution}")
        for n in SIZES:
            a = make_dataset(n, distribution, rng)
            for present in (True, False):
                keys = pick_keys(a, rng, N_KEYS, present)
                label = "есть" if present else "нет"
                for name, fn in ALGORITHMS:
                    if name == "linear" and n > 30_000:
                        continue  # линейный поиск: большие n занимают минуты
                    print(f"  n={n:>7}  ключ {label:<4}  {name:<13}"
                          f"  сравнений={mean_comparisons(fn, a, keys):>10.1f}"
                          f"  t={bench(fn, a, keys):.6f} c")
    # TODO: построить графики «среднее число сравнений от n» и «время от n»
    # TODO: (matplotlib, отдельно для каждого распределения) и включить в отчёт;
    # TODO: объяснить, когда интерполяционный поиск превосходит бинарный
    # TODO: и на каких данных он деградирует к O(n).
    import math

    rng = random.Random(seed)
    results: dict[str, dict[tuple[str, bool], tuple[list, list, list]]] = {}
    for distribution in ("uniform", "exponential"):
        results[distribution] = {}
        for n in SIZES:
            a = make_dataset(n, distribution, rng)
            for present in (True, False):
                keys = pick_keys(a, rng, N_KEYS, present)
                for name, fn in ALGORITHMS:
                    if name == "linear" and n > 30_000:
                        continue
                    xs, cs, ts = results[distribution].setdefault(
                        (name, present), ([], [], []))
                    xs.append(n)
                    cs.append(mean_comparisons(fn, a, keys))
                    ts.append(bench(fn, a, keys))

    print("\nТеоретические оценки для сравнения:")
    print(f"{'n':>8} {'log2(n)':>8} {'log2(log2(n))':>14}")
    for n in SIZES:
        print(f"{n:>8} {math.log2(n):>8.2f} {math.log2(math.log2(n)):>14.2f}")

    print("\nИнтерполяционный против бинарного (среднее число сравнений, ключ есть):")
    print(f"{'n':>8} {'uniform: bin':>13} {'interp':>8} {'exp: bin':>10} {'interp':>8}")
    for i, n in enumerate(SIZES):
        u_b = results["uniform"][("binary", True)][1][i]
        u_i = results["uniform"][("interpolation", True)][1][i]
        e_b = results["exponential"][("binary", True)][1][i]
        e_i = results["exponential"][("interpolation", True)][1][i]
        print(f"{n:>8} {u_b:>13.1f} {u_i:>8.1f} {e_b:>10.1f} {e_i:>8.1f}")

    try:
        import matplotlib  # pylint: disable=import-outside-toplevel
        matplotlib.use("Agg")  # рисовать в файл, без окна
        import matplotlib.pyplot as plt  # pylint: disable=import-outside-toplevel
    except ImportError:
        print("\nmatplotlib не установлен — графики не построены (pip install matplotlib)")
        return

    titles = {"uniform": "равномерное", "exponential": "экспоненциальное"}
    for distribution, data in results.items():
        fig, (ax_c, ax_t) = plt.subplots(1, 2, figsize=(13, 5), dpi=130)
        for (name, present), (xs, cs, ts) in data.items():
            style = "-" if present else "--"
            label = f"{name} (ключ {'есть' if present else 'нет'})"
            ax_c.plot(xs, cs, style, marker="o", label=label)
            ax_t.plot(xs, ts, style, marker="o", label=label)
        ax_c.set_title(f"Среднее число сравнений от n ({titles[distribution]})")
        ax_c.set_ylabel("сравнений на один поиск")
        ax_t.set_title(f"Время от n ({titles[distribution]})")
        ax_t.set_ylabel(f"время {N_KEYS} поисков, с (медиана из {REPEATS})")
        for ax in (ax_c, ax_t):
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_xlabel("n — размер массива")
            ax.grid(True, which="both", alpha=0.3)
            ax.legend(fontsize=8)
        fig.suptitle(f"Поиск в отсортированном массиве, seed {seed}")
        fig.tight_layout()
        fig.savefig(f"graph_{distribution}.png")
        plt.close(fig)
    print("\nГрафики сохранены: graph_uniform.png, graph_exponential.png")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    run_benchmarks(seed)


if __name__ == "__main__":
    main()
