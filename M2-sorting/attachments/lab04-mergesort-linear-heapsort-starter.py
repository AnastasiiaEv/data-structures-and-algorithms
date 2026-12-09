#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 4. MergeSort, Counting, Radix и HeapSort: оценка производительности — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-04 и правилами использования генеративного ИИ
(docs/ai-verification.md). QuickSort перенесите из собственной ЛР 3.

Запуск: python lab04-mergesort-linear-heapsort-starter.py --variant N
"""
from __future__ import annotations

import argparse
import random
import statistics
import sys
import time
import traceback

# ---------------------------------------------------------------------------
# 1. Сортировки (реализуются вручную; sorted() используется только как эталон)
# ---------------------------------------------------------------------------


def merge(left: list, right: list, key) -> list:
    """Стабильное слияние двух отсортированных списков в новый список.

    Стабильность: при равенстве ключей элемент из left идёт раньше.
    Ожидаемая сложность: O(len(left) + len(right)) по времени и памяти.
    """

    # TODO: два индекса, сравнение key(left[i]) <= key(right[j])
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):  # "<=": при равных ключах — из left
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def merge_sort(a: list, key=lambda x: x) -> list:
    """MergeSort: возвращает новый отсортированный список. Ожидаемая сложность: O(n log n)"""
    # TODO: рекурсивное деление пополам + merge()
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    return merge(merge_sort(a[:mid], key), merge_sort(a[mid:], key), key)


def counting_sort(a: list[int], key_max: int) -> list[int]:
    """Устойчивая сортировка подсчётом: ключи — целые из диапазона [0, key_max].

    Схема: массив счётчиков -> префиксные суммы -> расстановка с конца.
    Ожидаемые время и память: Время O(n + k), память O(n + k), где k = key_max + 1.
    ограничение диапазона ключей обсудить в отчёте.
    """
    # TODO: реализовать; проход расстановки — с конца массива (иначе теряется устойчивость)
    k = key_max + 1
    count = [0] * k
    for x in a:
        if not 0 <= x <= key_max:
            raise ValueError(f"ключ {x} вне диапазона [0, {key_max}]")
        count[x] += 1
    for v in range(1, k):  # префиксные суммы: count[v] = число ключей <= v
        count[v] += count[v - 1]
    out = [0] * len(a)
    for x in reversed(a):
        count[x] -= 1
        out[count[x]] = x
    return out


def radix_sort_lsd(a: list[int]) -> list[int]:
    """RadixSort LSD по десятичным разрядам, неотрицательные целые.

    Поверх устойчивой поразрядной counting-сортировки: от младшего разряда
    к старшему. Ожидаемая сложность: O(d · (n + 10)), d — число разрядов.
    """
    # TODO: цикл по разрядам (exp = 1, 10, 100, ...) с устойчивой сортировкой
    if not a:
        return []
    result = list(a)
    exp = 1
    while max(a) // exp > 0:
        count = [0] * 10
        for x in result:
            count[(x // exp) % 10] += 1
        for d in range(1, 10):
            count[d] += count[d - 1]
        out = [0] * len(result)
        for x in reversed(result):  # с конца — устойчивость прохода
            d = (x // exp) % 10
            count[d] -= 1
            out[count[d]] = x
        result = out
        exp *= 10
    return result


def sift_down(a: list[int], i: int, n: int) -> None:
    """Просейка вниз элемента i в куче a[0:n] (max-heap), на месте."""
    # TODO: спуск с обменом с большим из потомков, пока нарушено свойство кучи
    while True:
        largest = i
        left, right = 2 * i + 1, 2 * i + 2
        if left < n and a[left] > a[largest]:
            largest = left
        if right < n and a[right] > a[largest]:
            largest = right
        if largest == i:
            return
        a[i], a[largest] = a[largest], a[i]
        i = largest


def heap_sort(a: list[int]) -> None:
    """HeapSort in-place: сортирует список a на месте, без вспомогательного массива.

    Схема: построение max-кучи просейками вниз (снизу вверх, O(n)),
    затем обмен вершины с последним элементом и просейка. Сложность: O(n log n).
    """
    # TODO: построение кучи + фаза извлечения максимумов
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):
        sift_down(a, i, n)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        sift_down(a, 0, end)


def quick_sort(a: list[int]) -> list[int]:
    """QuickSort с рандомизацией опорного элемента — перенести из своей ЛР 3."""
    # TODO: скопировать собственную реализацию из ЛР 3 (КИМ-03)
    if len(a) <= 1:
        return list(a)
    pivot = a[random.randrange(len(a))]
    less = [x for x in a if x < pivot]
    equal = [x for x in a if x == pivot]
    greater = [x for x in a if x > pivot]
    return quick_sort(less) + equal + quick_sort(greater)


# ---------------------------------------------------------------------------
# 2. Верификация: инварианты + сверка с эталоном sorted()
#    (шаги 1–3 методики docs/ai-verification.md)
# ---------------------------------------------------------------------------


class SelfCheckError(Exception):
    """Нарушен контракт или инвариант реализации."""


def expect(condition: bool, message: str) -> None:
    """Явная проверка вместо assert: assert-ы исчезают при запуске python -O."""
    if not condition:
        raise SelfCheckError(message)


def heap_sorted(a: list[int]) -> list[int]:
    """heap_sort сортирует на месте: проверяется тот список, который ему передали."""
    buf = list(a)
    heap_sort(buf)
    return buf


# Каждая функция возвращает отсортированный список; ключи — целые из [0, 999].
SORTS = {
    "merge_sort": lambda a: merge_sort(a),
    "counting_sort": lambda a: counting_sort(a, key_max=999),
    "radix_sort_lsd": lambda a: radix_sort_lsd(a),
    "heap_sort": lambda a: heap_sorted(a),
    "quick_sort": lambda a: quick_sort(a),
}


def check_sort(fn) -> None:
    """Граничные случаи, инварианты сортировки и сверка с эталоном sorted()."""
    boundary = [
        [],                    # пустой массив
        [7],                   # один элемент
        [0],                   # нулевой ключ
        [5, 5, 5],             # все элементы равны
        [1, 2, 3, 4, 5],       # уже отсортирован
        [5, 4, 3, 2, 1],       # обратный порядок
    ]
    for a in boundary:
        res = fn(list(a))
        expect(isinstance(res, list), f"на {a} возвращён {type(res).__name__}, а не список")
        expect(res == sorted(a), f"на {a} получено {res}, ожидалось {sorted(a)}")

    # Случайные тесты: инвариант перестановки + сверка с эталоном
    rng = random.Random(0)
    for _ in range(200):
        a = [rng.randint(0, 999) for _ in range(rng.randint(0, 60))]
        res = fn(list(a))
        expect(sorted(res) == sorted(a), f"не перестановка входа {a}: получено {res}")
        expect(res == sorted(a), f"расходится с sorted() на {a}: получено {res}")


def check_merge_stability() -> None:
    """Стабильность слияния на парах (ключ, порядковый номер): эталон sorted() стабилен,
    поэтому при равных ключах порядок номеров обязан совпасть."""
    rng = random.Random(0)
    pairs = [(rng.randint(0, 5), i) for i in range(100)]
    got = merge_sort(pairs, key=lambda p: p[0])
    expect(got == sorted(pairs, key=lambda p: p[0]),
           "merge_sort нестабилен: при равных ключах нарушен исходный порядок номеров")


def self_check() -> None:
    """Все проверки по разделам; при любой ошибке замеры не выполняются."""
    # fn=fn фиксирует функцию текущего шага цикла (иначе все лямбды увидят последнюю)
    checks = [(name, lambda fn=fn: check_sort(fn)) for name, fn in SORTS.items()]
    checks.append(("стабильность merge_sort", check_merge_stability))
    failed = 0
    print("self_check:")
    for name, check in checks:
        try:
            check()
        except NotImplementedError as err:
            where = traceback.extract_tb(err.__traceback__)[-1].name
            print(f"  {name}: не реализовано — {where} (TODO)")
            failed += 1
        except SelfCheckError as err:
            print(f"  {name}: ОШИБКА — {err}")
            failed += 1
        except Exception:  # noqa: BLE001 — падение реализации тоже результат проверки
            print(f"  {name}: ИСКЛЮЧЕНИЕ")
            traceback.print_exc(file=sys.stdout)
            failed += 1
        else:
            print(f"  {name}: OK")
    # TODO: добавить собственные проверки (свойство кучи после построения,
    #       устойчивость поразрядного прохода radix) и описать их в отчёте.
    rng = random.Random(0)

    def check_heap_property() -> None:
        for _ in range(200):
            a = [rng.randint(0, 999) for _ in range(rng.randint(0, 60))]
            h = list(a)
            for i in range(len(h) // 2 - 1, -1, -1):
                sift_down(h, i, len(h))
            for i in range(len(h)):
                for c in (2 * i + 1, 2 * i + 2):
                    expect(c >= len(h) or h[i] >= h[c],
                           f"свойство кучи нарушено: {a} -> {h}")
            expect(sorted(h) == sorted(a), f"построение кучи потеряло элементы: {a}")

    def check_radix_pass_stability() -> None:
        # числа с одинаковой старшей цифрой и разными младшими: если проход
        # по старшему разряду неустойчив, порядок по младшим разрядам ломается
        for _ in range(200):
            hi = rng.randint(1, 9)
            a = [hi * 100 + rng.randint(0, 99) for _ in range(rng.randint(2, 40))]
            rng.shuffle(a)
            expect(radix_sort_lsd(a) == sorted(a),
                   f"radix: неустойчивый проход сломал порядок младших разрядов на {a}")

    for name, check in [("свойство кучи", check_heap_property),
                        ("устойчивость прохода radix", check_radix_pass_stability)]:
        try:
            check()
        except SelfCheckError as err:
            print(f"  {name}: ОШИБКА — {err}")
            failed += 1
        except Exception:  # noqa: BLE001
            print(f"  {name}: ИСКЛЮЧЕНИЕ")
            traceback.print_exc(file=sys.stdout)
            failed += 1
        else:
            print(f"  {name}: OK")
    if failed:
        raise SystemExit(f"self_check: не пройдено разделов — {failed}; "
                         f"замеры выполняются только после всех проверок.")
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 3. Бенчмарк (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5
SMALL_KEY_MAX = 100        # узкий диапазон: counting уместен
WIDE_KEY_MAX = 10**9       # широкий диапазон: counting теряет смысл (обсудить в отчёте)


def make_datasets(rng: random.Random, n: int) -> dict[str, list[int]]:
    """Массивы разных распределений и диапазонов ключей для размера n."""
    almost = list(range(n))
    for _ in range(max(1, n // 100)):  # ~1 % случайных обменов
        i, j = rng.randrange(n), rng.randrange(n)
        almost[i], almost[j] = almost[j], almost[i]
    return {
        "random_wide": [rng.randint(0, WIDE_KEY_MAX) for _ in range(n)],
        "random_small": [rng.randint(0, SMALL_KEY_MAX) for _ in range(n)],
        "sorted": list(range(n)),
        "reversed": list(range(n, 0, -1)),
        "almost_sorted": almost,
    }


def bench(fn, data: list[int]) -> float:
    """Медиана времени fn на копии data по REPEATS запускам, с прогревом.

    Каждый запуск получает свежую копию: сортировка на месте не должна
    превращать последующие запуски в сортировку уже отсортированного массива.
    """
    fn(list(data))  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        buf = list(data)
        t0 = time.perf_counter()
        fn(buf)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_benchmarks(seed: int) -> None:
    rng = random.Random(seed)
    algorithms = [
        ("merge_sort", merge_sort),
        ("counting_sort", lambda a: counting_sort(a, key_max=max(a, default=0))),
        ("radix_sort_lsd", radix_sort_lsd),
        ("heap_sort", heap_sort),
        ("quick_sort (ЛР 3)", quick_sort),
        ("sorted() (эталон)", sorted),
    ]
    results = {}
    for n in SIZES:
        datasets = make_datasets(rng, n)
        print(f"\nn = {n}:")
        for dist_name, data in datasets.items():
            print(f"  распределение {dist_name}:")
            for algo_name, fn in algorithms:
                if algo_name == "counting_sort" and dist_name == "random_wide":
                    # счётчики размера ~10^9 не помещаются в память — граница
                    # применимости counting; зафиксировать в таблице свойств
                    print(f"    {algo_name:>18}: пропуск (диапазон ключей)")
                    continue
                t = bench(fn, data)
                results.setdefault((algo_name, dist_name), []).append((n, t))
                print(f"    {algo_name:>18}: t = {bench(fn, data):.6f} c")
    # TODO: построить log-log графики (matplotlib) по каждому распределению;
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\nmatplotlib не установлен — графики не построены")
    else:
        plot_rng = random.Random(seed)
        results = {}
        for n in SIZES:
            for dist_name, data in make_datasets(plot_rng, n).items():
                for algo_name, fn in algorithms:
                    if algo_name == "counting_sort" and dist_name == "random_wide":
                        continue
                    results.setdefault(dist_name, {}).setdefault(algo_name, []).append(
                        (n, bench(fn, data)))
        for dist_name, by_algo in results.items():
            fig, ax = plt.subplots(figsize=(7, 5))
            for algo_name, points in by_algo.items():
                ns, ts = zip(*points)
                ax.loglog(ns, ts, marker="o", label=algo_name)
            ax.set_xlabel("n")
            ax.set_ylabel("время, с (медиана)")
            ax.set_title(f"{dist_name} (seed = {seed})")
            ax.grid(True, which="both", alpha=0.3)
            ax.legend()
            fig.tight_layout()
            fig.savefig(f"bench_{dist_name}.png", dpi=150)
            plt.close(fig)
            print(f"график сохранён: bench_{dist_name}.png")
    # TODO: заполнить таблицу свойств: время (лучший/средний/худший),
    #       память, стабильность, ограничения — для всех шести сортировок;
    properties = [
        ("merge_sort", "n log n", "n log n", "n log n", "O(n)", "да",
         "нужна доп. память"),
        ("counting_sort", "n + k", "n + k", "n + k", "O(n + k)", "да",
         "целые ключи; при k >> n теряет смысл"),
        ("radix_sort_lsd", "d·n", "d·n", "d·n", "O(n + 10)", "да",
         "неотрицательные целые; d растёт с max"),
        ("heap_sort", "n log n", "n log n", "n log n", "O(1)", "нет",
         "плохая локальность кэша"),
        ("quick_sort (ЛР 3)", "n log n", "n log n", "n^2", "O(n)", "нет",
         "худший случай маловероятен"),
        ("sorted() (эталон)", "n", "n log n", "n log n", "O(n)", "да", "—"),
    ]
    print("\nТаблица свойств:")
    print(" | ".join(("алгоритм", "лучший", "средний", "худший", "память",
                      "стабильна", "ограничения")))
    for row in properties:
        print(" | ".join(row))
    # TODO: объяснить расхождения замеров с асимптотикой в отчёте.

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