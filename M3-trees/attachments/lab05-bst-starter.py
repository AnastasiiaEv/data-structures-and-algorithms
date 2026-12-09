#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 5. Бинарное дерево поиска: обходы, вставка и удаление — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-05 и правилами использования генеративного ИИ
(docs/ai-verification.md). Класс BST понадобится повторно в ДЗ 2
(Cases/kim-02-bst-height-experiment.md) — держите его чистым и переносимым.

Запуск: python lab05-bst-starter.py --variant N
"""
from __future__ import annotations

import argparse
import random
import statistics
import time
from collections import deque

# ---------------------------------------------------------------------------
# 1. Бинарное дерево поиска (реализуется вручную, без сторонних библиотек)
# ---------------------------------------------------------------------------


class Node:
    """Узел BST: ключ и ссылки на левое и правое поддеревья."""

    __slots__ = ("key", "left", "right")

    def __init__(self, key: int) -> None:
        self.key = key
        self.left: Node | None = None
        self.right: Node | None = None


class BST:
    """Бинарное дерево поиска без дубликатов ключей.

    Инвариант: для каждого узла все ключи левого поддерева меньше key,
    все ключи правого — больше. Ожидаемая сложность операций: TODO
    (выразить через высоту h и обосновать в отчёте).
     insert/search/delete — O(h): каждая операция проходит один путь от корня
    вниз. На случайных ключах h = O(log n), на упорядоченных h = n - 1,
    т.е. O(n). Обходы — O(n), высота и размер — O(n).
    """

    def __init__(self) -> None:
        self.root: Node | None = None

    def insert(self, key: int) -> None:
        """Вставка ключа; повторная вставка существующего ключа игнорируется."""
        # TODO: спуск от корня до свободной позиции с сохранением инварианта
        if self.root is None:
            self.root = Node(key)
            return
        node = self.root
        while True:
            if key < node.key:
                if node.left is None:
                    node.left = Node(key)
                    return
                node = node.left
            elif key > node.key:
                if node.right is None:
                    node.right = Node(key)
                    return
                node = node.right
            else:
                return

    def search(self, key: int) -> bool:
        """Возвращает True, если ключ есть в дереве."""
        # TODO: спуск от корня со сравнением ключей
        node = self.root
        while node is not None:
            if key < node.key:
                node = node.left
            elif key > node.key:
                node = node.right
            else:
                return True
        return False

    def delete(self, key: int) -> None:
        """Удаление ключа. Обработать три случая:

        1) лист — просто отцепить от родителя;
        2) один ребёнок — заменить узел его ребёнком;
        3) два ребёнка — заменить ключ преемником (минимум правого
           поддерева) и удалить преемника из правого поддерева.
        Отсутствующий ключ игнорируется.
        """
        # TODO: реализовать все три случая
        # Поиск удаляемого узла и его родителя
        parent: Node | None = None
        node = self.root
        while node is not None and node.key != key:
            parent = node
            node = node.left if key < node.key else node.right
        if node is None:
            return  # ключа нет — ничего не делаем

        # Случай 3: два ребёнка. Преемник — минимум правого поддерева: он больше
        # всех ключей левого поддерева и меньше всех остальных ключей правого,
        # поэтому на месте node инвариант сохраняется. Копируем его ключ в node,
        # а удалять дальше будем сам преемник — у него нет левого ребёнка.
        if node.left is not None and node.right is not None:
            succ_parent = node
            succ = node.right
            while succ.left is not None:
                succ_parent = succ
                succ = succ.left
            node.key = succ.key
            parent, node = succ_parent, succ

        # Случаи 1 и 2: у node не больше одного ребёнка (у листа child = None)
        child = node.left if node.left is not None else node.right
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child

    # -- Обходы --------------------------------------------------------------

    def in_order(self) -> list[int]:
        """Симметричный обход (лево — узел — право): рекурсивно."""
        # TODO: для корректного BST результат — возрастающая последовательность
        result: list[int] = []

        def walk(node: Node | None) -> None:
            if node is None:
                return
            walk(node.left)
            result.append(node.key)
            walk(node.right)

        walk(self.root)
        return result

    def pre_order(self) -> list[int]:
        """Прямой обход (узел — лево — право): рекурсивно."""
        # TODO
        result: list[int] = []

        def walk(node: Node | None) -> None:
            if node is None:
                return
            result.append(node.key)
            walk(node.left)
            walk(node.right)

        walk(self.root)
        return result

    def post_order(self) -> list[int]:
        """Обратный обход (лево — право — узел): рекурсивно."""
        # TODO
        result: list[int] = []

        def walk(node: Node | None) -> None:
            if node is None:
                return
            walk(node.left)
            walk(node.right)
            result.append(node.key)

        walk(self.root)
        return result

    def level_order(self) -> list[int]:
        """Обход в ширину по уровням: итеративно через очередь (deque)."""
        # TODO: использовать collections.deque, без рекурсии
        result: list[int] = []
        if self.root is None:
            return result
        queue: deque[Node] = deque([self.root])
        while queue:
            node = queue.popleft()
            result.append(node.key)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        return result

    # -- Характеристики дерева ----------------------------------------------

    def height(self) -> int:
        """Высота дерева: число рёбер на самом длинном пути от корня.

        Пустое дерево имеет высоту -1, дерево из одного узла — 0.
        """
        # TODO
        # Итеративно по уровням: рекурсия упёрлась бы в лимит глубины Python
        # на вырожденном дереве (цепочке) из тысяч узлов.
        h = -1
        level = [self.root] if self.root is not None else []
        while level:
            h += 1
            level = [c for n in level for c in (n.left, n.right) if c is not None]
        return h

    def size(self) -> int:
        """Число узлов в дереве."""
        # TODO
        count = 0
        stack = [self.root] if self.root is not None else []
        while stack:
            node = stack.pop()
            count += 1
            if node.left is not None:
                stack.append(node.left)
            if node.right is not None:
                stack.append(node.right)
        return count


# ---------------------------------------------------------------------------
# 2. Верификация: инвариант BST и сверка с эталоном (docs/ai-verification.md)
# ---------------------------------------------------------------------------


def self_check() -> None:
    """Граничные случаи + сверка операций с эталоном set/sorted."""
    # Пустое дерево
    t = BST()
    assert t.search(1) is False
    assert t.in_order() == []
    assert t.height() == -1 and t.size() == 0
    t.delete(1)  # удаление из пустого дерева не должно падать

    # Один узел
    t.insert(5)
    assert t.search(5) and not t.search(4)
    assert t.height() == 0 and t.size() == 1

    # Три случая удаления на маленьком дереве: 5, 2, 8, 1, 3
    for k in (2, 8, 1, 3):
        t.insert(k)
    t.delete(1)                       # лист
    assert t.in_order() == [2, 3, 5, 8]
    t.delete(2)                       # узел с одним ребёнком
    assert t.in_order() == [3, 5, 8]
    t.delete(5)                       # корень с двумя детьми (через преемника)
    assert t.in_order() == [3, 8]

    # Обходы на известном дереве 4-2-6-1-3-5-7 (вставка по уровням)
    t2 = BST()
    for k in (4, 2, 6, 1, 3, 5, 7):
        t2.insert(k)
    assert t2.in_order() == [1, 2, 3, 4, 5, 6, 7]
    assert t2.pre_order() == [4, 2, 1, 3, 6, 5, 7]
    assert t2.post_order() == [1, 3, 2, 5, 7, 6, 4]
    assert t2.level_order() == [4, 2, 6, 1, 3, 5, 7]
    assert t2.height() == 2 and t2.size() == 7

    # Случайные последовательности команд: сверка с эталоном из stdlib
    rng = random.Random(0)
    for _ in range(100):
        t3 = BST()
        etalon: set[int] = set()
        for _ in range(rng.randint(1, 80)):
            k = rng.randint(-30, 30)
            if rng.random() < 0.6:
                t3.insert(k)
                etalon.add(k)
            else:
                t3.delete(k)
                etalon.discard(k)
            # Инвариант BST: in-order даёт отсортированную последовательность
            assert t3.in_order() == sorted(etalon)
        for k in range(-30, 31):
            assert t3.search(k) == (k in etalon)
        assert t3.size() == len(etalon)
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 3. Бенчмарк: поиск в BST против поиска в списке (docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5
QUERIES = 1_000  # число поисков на один замер


def bench(fn) -> float:
    """Медиана времени выполнения fn() по REPEATS запускам, с прогревом."""
    fn()  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_benchmarks(seed: int) -> None:
    """Сравнение времени QUERIES поисков в BST и в списке (оператор in)."""
    rng = random.Random(seed)
    print(f"{'n':>8} {'h(BST)':>7} {'t_bst, c':>10} {'t_list, c':>10}")
    for n in SIZES:
        keys = rng.sample(range(10 * n), n)   # случайные ключи без повторов
        queries = [rng.randint(0, 10 * n) for _ in range(QUERIES)]
        tree = BST()
        for k in keys:
            tree.insert(k)

        def search_bst() -> None:
            for q in queries:
                tree.search(q)

        def search_list() -> None:
            for q in queries:
                q in keys  # линейный поиск для сравнения

        print(f"{n:>8} {tree.height():>7} "
              f"{bench(search_bst):>10.6f} {bench(search_list):>10.6f}")
    # TODO: оформить результаты таблицей/графиком в отчёте;
    # TODO: сопоставить рост t_bst с высотой дерева, а t_list — с n;
    # TODO: в отчёте объяснить деградацию BST на упорядоченных ключах
    #       и гарантию высоты AVL-дерева (не более 1,44*log2(n)) — мостик к ДЗ 2.
    import math  # нужен только для оценок и графиков ниже

    print()
    print("Высота на случайных ключах против оценок (те же деревья, тот же seed):")
    print(f"{'n':>8} {'h(BST)':>7} {'log2(n)':>8} {'h/log2n':>8} {'1.44log2n':>10}")
    rng = random.Random(seed)  # тот же seed — те же ключи и запросы, что в таблице выше
    plot_bst: list[float] = []
    plot_list: list[float] = []
    for n in SIZES:
        keys = rng.sample(range(10 * n), n)
        queries = [rng.randint(0, 10 * n) for _ in range(QUERIES)]
        tree = BST()
        for k in keys:
            tree.insert(k)
        lg = math.log2(n)
        print(f"{n:>8} {tree.height():>7} {lg:>8.2f} "
              f"{tree.height() / lg:>8.2f} {1.44 * lg:>10.2f}")

        # Повторный замер для графика: цикл выше время не сохраняет
        def search_bst_again(t=tree, qs=queries) -> None:
            for q in qs:
                t.search(q)

        def search_list_again(ks=keys, qs=queries) -> None:
            for q in qs:
                q in ks  # pylint: disable=pointless-statement

        plot_bst.append(bench(search_bst_again))
        plot_list.append(bench(search_list_again))

    print()
    print("Деградация: те же поиски в дереве из упорядоченных ключей (цепочка):")
    print(f"{'n':>8} {'h(BST)':>7} {'t_bst_rand, c':>14} {'t_bst_sorted, c':>16}")
    deg_sizes = (500, 1_000, 2_000, 4_000)
    plot_rand: list[float] = []
    plot_sorted: list[float] = []
    for n in deg_sizes:
        keys = rng.sample(range(10 * n), n)
        queries = [rng.randint(0, 10 * n) for _ in range(QUERIES)]
        rand_tree, sorted_tree = BST(), BST()
        for k in keys:
            rand_tree.insert(k)
        for k in sorted(keys):
            sorted_tree.insert(k)

        def search_rand(t=rand_tree, qs=queries) -> None:
            for q in qs:
                t.search(q)

        def search_sorted(t=sorted_tree, qs=queries) -> None:
            for q in qs:
                t.search(q)

        plot_rand.append(bench(search_rand))
        plot_sorted.append(bench(search_sorted))
        print(f"{n:>8} {sorted_tree.height():>7} "
              f"{plot_rand[-1]:>14.6f} {plot_sorted[-1]:>16.6f}")

    # Графики для отчёта (нужен matplotlib; без него просто пропускаются)
    try:
        import matplotlib  # pylint: disable=import-outside-toplevel
        matplotlib.use("Agg")  # рисовать в файл, без окна
        import matplotlib.pyplot as plt  # pylint: disable=import-outside-toplevel
    except ImportError:
        print("\nmatplotlib не установлен — графики не построены (pip install matplotlib)")
        return

    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=150)
    ax.loglog(SIZES, plot_list, "o-", label="список (in), O(n)")
    ax.loglog(SIZES, plot_bst, "s-", label="BST (search), O(h) ≈ O(log n)")
    ax.set_xlabel("n — число ключей")
    ax.set_ylabel(f"время {QUERIES} поисков, с (медиана из {REPEATS})")
    ax.set_title(f"Поиск в BST и в списке (seed {seed})")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig("graph1_bst_vs_list.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=150)
    ax.plot(deg_sizes, plot_sorted, "o-", label="упорядоченные ключи (цепочка, h = n−1)")
    ax.plot(deg_sizes, plot_rand, "s-", label="случайные ключи (h ≈ O(log n))")
    ax.set_xlabel("n — число ключей")
    ax.set_ylabel(f"время {QUERIES} поисков, с (медиана из {REPEATS})")
    ax.set_title(f"Деградация BST на упорядоченных ключах (seed {seed})")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig("graph2_degradation.png")
    plt.close(fig)
    print("\nГрафики сохранены: graph1_bst_vs_list.png, graph2_degradation.png")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant  # seed по варианту — см. docs/reproducibility.md
    random.seed(seed)
    self_check()
    run_benchmarks(seed)


if __name__ == "__main__":
    main()
