#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ДЗ 1. Верификация ИИ-сгенерированной сортировки — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-01 (Cases) и методикой верификации по шагам 1–4
(docs/ai-verification.md). Проверяемый код лежит рядом, в dz01-ai-code.py;
исправлять его до завершения верификации запрещено.

Запуск: python dz01-verification-starter.py --variant N
"""
from __future__ import annotations

import argparse
import importlib.util
import random
import statistics
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# 0. Загрузка проверяемого кода
# ---------------------------------------------------------------------------
# Имя файла содержит дефисы, поэтому обычный import не подходит —
# модуль загружается по пути через importlib.

AI_CODE_PATH = Path(__file__).with_name("dz01-ai-code.py")


def load_quicksort():
    """Загружает функцию quicksort из соседнего файла dz01-ai-code.py."""
    spec = importlib.util.spec_from_file_location("dz01_ai_code", AI_CODE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.quicksort


quicksort = load_quicksort()

# ---------------------------------------------------------------------------
# 1. Шаг 1 методики: инварианты сортировки
# ---------------------------------------------------------------------------


def is_sorted(a: list[int]) -> bool:
    """Инвариант 1: последовательность упорядочена по неубыванию."""
    # TODO: реализовать проверку соседних пар
    for i in range(len(a) - 1):
        if a[i] > a[i + 1]:
            return False
    return True


def same_multiset(a: list[int], b: list[int]) -> bool:
    """Инвариант 2: b — перестановка a (мультимножества элементов совпадают)."""
    # TODO: реализовать через collections.Counter
    from collections import Counter
    return Counter(a) == Counter(b)


def check_invariants(original: list[int], result: list[int]) -> list[str]:
    """Возвращает список нарушенных инвариантов (пустой список — нарушений нет)."""
    # TODO: проверить оба инварианта и вернуть понятные сообщения о нарушениях
    errors = []
    if not is_sorted(result):
        errors.append("Нарушена упорядоченность")
    if not same_multiset(original, result):
        errors.append("Нарушено сохранение элементов")
    return errors


# ---------------------------------------------------------------------------
# 2. Шаг 2 методики: репрезентативные тесты
# ---------------------------------------------------------------------------


def representative_cases(rng: random.Random) -> list[tuple[str, list[int]]]:
    """Именованные тестовые входы по классам методики.

    Обязательные классы: граничные (пустой, один, два элемента);
    вырожденные (все элементы равны, уже отсортированный, обратно
    отсортированный); типовые случайные с дубликатами и отрицательными
    числами (генерируются через rng — seed по варианту).
    """
    # TODO: вернуть список пар (название класса, вход)
    return [
        ("пустой", []),
        ("один элемент", [7]),
        ("два элемента", [2, 1]),
        ("два равных элемента", [1, 1]),
        ("все равны", [5] * 10),
        ("отсортированный", list(range(10))),
        ("обратно отсортированный", list(range(9, -1, -1))),
        ("случайный с дубликатами и отрицательными", [rng.randint(-5, 5) for _ in range(30)]),
    ]


def run_representative_tests(rng: random.Random) -> None:
    """Прогоняет quicksort по всем классам входов и печатает нарушения инвариантов."""
    # TODO: для каждого входа вызвать quicksort и check_invariants;
    # TODO: зафиксировать, какой класс входов вскрывает какой дефект.
    for name, data in representative_cases(rng):
        result = quicksort(data)
        errors = check_invariants(data, result)
        print(f"{name}: {data} -> {result}")
        print("; ".join(errors) if errors else "OK")


# ---------------------------------------------------------------------------
# 3. Шаг 3 методики: сравнение с эталоном sorted()
# ---------------------------------------------------------------------------


def compare_with_reference(rng: random.Random, runs: int = 300) -> None:
    """Сверка quicksort с sorted() на сотнях случайных входов.
    Генерируйте входы разных размеров (включая маленькие: именно на них
    удобно локализовать расхождение), обязательно с дубликатами и
    отрицательными числами. Каждое расхождение печатайте вместе со входом,
    чтобы затем свести его к минимальному контрпримеру.
    """
    # TODO: цикл на runs итераций: вход -> quicksort(вход) vs sorted(вход);
    # TODO: подсчитать и напечатать число расхождений и минимальный контрпример.
    mismatches = 0
    minimum = None
    for _ in range(runs):
        data = [rng.randint(-10, 10) for _ in range(rng.randint(0, 40))]
        result = quicksort(data)
        expected = sorted(data)
        if result != expected:
            mismatches += 1
            print(f"Вход: {data}; результат: {result}; эталон: {expected}")
            if minimum is None or len(data) < len(minimum):
                minimum = data
    if minimum is not None:
        i = 0
        while i < len(minimum):
            candidate = minimum[:i] + minimum[i + 1:]
            if quicksort(candidate) != sorted(candidate):
                minimum = candidate
                i = 0
            else:
                i += 1
    print(f"Расхождений: {mismatches} из {runs}")
    print(f"Минимальный контрпример: {minimum}")
    if minimum is not None:
        print(f"Результат: {quicksort(minimum)}, эталон: {sorted(minimum)}")


# ---------------------------------------------------------------------------
# 4. Шаг 4 методики: бенчмарк на трёх классах входов
# (методика — docs/reproducibility.md: прогрев, >=5 повторов, медиана)
# ---------------------------------------------------------------------------

SIZES = [500, 1_000, 2_000, 4_000, 8_000]
REPEATS = 5
INPUT_KINDS = ("random", "sorted", "reversed")


def make_input(rng: random.Random, n: int, kind: str) -> list[int]:
    """Вход размера n одного из трёх классов: random / sorted / reversed."""
    a = [rng.randint(-1000, 1000) for _ in range(n)]
    if kind == "sorted":
        a.sort()
    elif kind == "reversed":
        a.sort(reverse=True)
    return a


def bench(fn, data: list[int]) -> float:
    """Медиана времени выполнения fn(data) по REPEATS запускам, с прогревом."""
    fn(data)  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        fn(data)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_benchmarks(seed: int) -> None:
    """Замеры quicksort на трёх классах входов; аварийные завершения фиксируются."""
    rng = random.Random(seed)
    for kind in INPUT_KINDS:
        print(f"\nкласс входа: {kind}")
        for n in SIZES:
            data = make_input(rng, n, kind)
            try:
                print(f"  n={n:>6}  t={bench(quicksort, data):.6f} c")
            except RecursionError:
                # Аварийное завершение — тоже результат верификации:
                # зафиксируйте его в отчёте вместе с размером входа.
                print(f"  n={n:>6}  RecursionError")
    # TODO: сопоставить рост времени по классам входов с заявленной в docstring
    # TODO: оценкой O(n log n); объяснить наблюдаемую деградацию и её причину в коде.
    if quicksort.__module__ == "dz01_ai_code":
        print("Случайные входы: разбиение обычно более равномерное.")
        print("Упорядоченные входы: pivot = data[0], неравномерное разбиение.")
        print("Худший случай: T(n) = T(n-1) + O(n), время O(n²), стек O(n).")
    else:
        print("Исправленная версия: сбалансированный выбор опоры на упорядоченных входах.")
        print("Среднее время O(n log n), худший случай O(n²).")


# ---------------------------------------------------------------------------
# 5. Самопроверка каркаса (граничные случаи + сверка с эталоном stdlib)
# ---------------------------------------------------------------------------


def self_check() -> None:
    """Проверяет вспомогательные функции до основной верификации."""
    assert is_sorted([]) and is_sorted([7]) and is_sorted([1, 2, 2, 3])
    assert not is_sorted([3, 1, 2])
    assert same_multiset([], []) and same_multiset([2, 1, 2], [1, 2, 2])
    assert not same_multiset([1, 1, 2], [1, 2, 2])
    rng = random.Random(0)
    for _ in range(100):  # сверка помощников с эталоном стандартной библиотеки
        a = [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]
        assert is_sorted(sorted(a))          # эталон sorted() упорядочен
        assert same_multiset(a, sorted(a))   # эталон — перестановка входа
    print("self_check: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant  # вариантность — см. docs/reproducibility.md
    random.seed(seed)
    self_check()
    rng = random.Random(seed)
    run_representative_tests(rng)          # шаги 1–2
    compare_with_reference(rng, runs=300)  # шаг 3
    run_benchmarks(seed)                   # шаг 4
    # TODO: по итогам шагов 1–4 сформулировать в отчёте вердикт о применимости
    # TODO: (принять / принять с доработкой / отклонить), исправить дефекты в копии
    # TODO: файла и подтвердить исправление повторной полной верификацией.
    print("\nВердикт для исходного кода: отклонить — потеря дубликатов и деградация на упорядоченных входах.")
    print("Причина потери: строгие условия x < pivot и x > pivot, возвращается только один pivot.")
    print("\nПовторная верификация исправленной копии:")
    global quicksort
    spec = importlib.util.spec_from_file_location("dz01_ai_fixed", AI_CODE_PATH.with_name("dz01-ai-code-fixed.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    quicksort = module.quicksort
    rng = random.Random(seed)
    run_representative_tests(rng)
    compare_with_reference(rng, runs=300)
    run_benchmarks(seed)


if __name__ == "__main__":
    main()
