## Цель работы

Освоить сортировки с гарантией O(n log n) и линейно-временные сортировки; научиться сопоставлять их свойства (время, память, стабильность, ограничения применимости) и выбирать алгоритм по характеру данных.

## Условия эксперимента

исходный файл `lab04-mergesort-linear-heapsort-starter.py`. MacBook Air, Apple M3, Python 3.13.0, macOS 26.6.2 (25G83). Вариант 11, seed 41. Замеры и графики из предоставленного локального запуска.

## Задание

1. Реализовать **MergeSort** со стабильным слиянием: при равных ключах элемент левой половины ставится раньше; стабильность подтвердить тестом на парах «ключ + порядковый номер».
2. Реализовать **CountingSort** (устойчивый вариант с префиксными суммами); в отчёте обсудить ограничение диапазона ключей: как объём вспомогательной памяти и время зависят от `k = max − min` и когда алгоритм теряет смысл.
3. Реализовать **RadixSort LSD** по десятичным разрядам поверх устойчивой поразрядной counting-сортировки; показать, почему устойчивость внутреннего прохода обязательна.
4. Реализовать **HeapSort** через просейку вниз (sift down): построение кучи за O(n) и сортировка in-place, без вспомогательного массива.
5. Выполнить бенчмарк всех четырёх алгоритмов против QuickSort из ЛР 3 и встроенного `sorted()` по методике бенчмаркинга (прогрев, ≥5 повторов, медиана) на данных своего варианта: случайные с широким и узким диапазоном ключей, отсортированные, обратно отсортированные, почти отсортированные.
6. Составить сводную таблицу свойств: время (лучший/средний/худший случай), дополнительная память, стабильность, ограничения применимости — для всех шести сортировок из бенчмарка.
7. Верифицировать реализации: инварианты (выход отсортирован и является перестановкой входа, стабильность там, где заявлена) + сверка результатов с `sorted()` на случайных и граничных входах (пустой массив, один элемент, все элементы равны).

## Решение

### Задание 1

**Условие:** Реализовать **MergeSort** со стабильным слиянием: при равных ключах элемент левой половины ставится раньше; стабильность подтвердить тестом на парах «ключ + порядковый номер».
MergeSort делит массив пополам и сливает, при равенстве выбирает левый элемент; устойчивость проверена на парах.

### Задание 2

**Условие:** Реализовать **CountingSort** (устойчивый вариант с префиксными суммами); в отчёте обсудить ограничение диапазона ключей: как объём вспомогательной памяти и время зависят от `k = max − min` и когда алгоритм теряет смысл.
CountingSort считает ключи и использует префиксные суммы, размещая элементы с конца. O(n+k), где k — размер диапазона; широкий диапазон расходует память. Реализация рассчитана на неотрицательные ключи.

### Задание 3

**Условие:** Реализовать **RadixSort LSD** по десятичным разрядам поверх устойчивой поразрядной counting-сортировки; показать, почему устойчивость внутреннего прохода обязательна.
RadixSort LSD сортирует от младшего разряда к старшему устойчивыми проходами; иначе порядок младших разрядов теряется. O(d(n+10)).

### Задание 4

**Условие:** Реализовать **HeapSort** через просейку вниз (sift down): построение кучи за O(n) и сортировка in-place, без вспомогательного массива.
HeapSort строит max-кучу снизу вверх за O(n), затем меняет корень с концом и восстанавливает кучу за O(log n).

### Задание 5

**Условие:** Выполнить бенчмарк всех четырёх алгоритмов против QuickSort из ЛР 3 и встроенного `sorted()` по методике бенчмаркинга (прогрев, ≥5 повторов, медиана) на данных своего варианта: случайные с широким и узким диапазоном ключей, отсортированные, обратно отсортированные, почти отсортированные.
Сравнение шести сортировок на пяти распределениях: узкий/широкий диапазон, прямой/обратный порядок, почти отсортированный.

### Задание 6

**Условие:** Составить сводную таблицу свойств: время (лучший/средний/худший случай), дополнительная память, стабильность, ограничения применимости — для всех шести сортировок из бенчмарка.
| Алгоритм | Лучшее | Среднее | Худшее | Память | Устойчивость |
|---|---|---|---|---|---|
| Merge | n log n | n log n | n log n | n | да |
| Counting | n+k | n+k | n+k | n+k | да |
| Radix | dn | dn | dn | n+10 | да |
| Heap | n | n log n | n log n | 1 | нет |
| Quick | n log n | n log n | n² | стек, зависит от реализации | нет |
| sorted (Timsort) | n | n log n | n log n | n | да |

### Задание 7

**Условие:** Верифицировать реализации: инварианты (выход отсортирован и является перестановкой входа, стабильность там, где заявлена) + сверка результатов с `sorted()` на случайных и граничных входах (пустой массив, один элемент, все элементы равны).
Проверены sorted, граничные входы, устойчивость merge и radix-прохода, свойство max-кучи.

### Фрагменты реализации

**Метод `merge_sort`**

```python
def merge_sort(a: list, key=lambda x: x) -> list:
    """MergeSort: возвращает новый отсортированный список. Ожидаемая сложность: O(n log n)"""
    # TODO: рекурсивное деление пополам + merge()
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    return merge(merge_sort(a[:mid], key), merge_sort(a[mid:], key), key)
```

**Метод `counting_sort`**

```python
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
```

**Метод `radix_sort_lsd`**

```python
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
```

**Метод `heap_sort`**

```python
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
```

## Результаты эксперимента и верификации

```text
self_check:
  merge_sort: OK
  counting_sort: OK
  radix_sort_lsd: OK
  heap_sort: OK
  quick_sort: OK
  стабильность merge_sort: OK
  свойство кучи: OK
  устойчивость прохода radix: OK
self_check: OK
n = 1000:
  распределение random_wide:
            merge_sort: t = 0.001865 c
         counting_sort: пропуск (диапазон ключей)
        radix_sort_lsd: t = 0.001395 c
             heap_sort: t = 0.001858 c
     quick_sort (ЛР 3): t = 0.001474 c
     sorted() (эталон): t = 0.000045 c
  распределение random_small:
            merge_sort: t = 0.001828 c
         counting_sort: t = 0.000132 c
        radix_sort_lsd: t = 0.000465 c
             heap_sort: t = 0.001818 c
     quick_sort (ЛР 3): t = 0.000633 c
     sorted() (эталон): t = 0.000048 c
  распределение sorted:
            merge_sort: t = 0.001309 c
         counting_sort: t = 0.000180 c
        radix_sort_lsd: t = 0.000463 c
             heap_sort: t = 0.001895 c
     quick_sort (ЛР 3): t = 0.001275 c
     sorted() (эталон): t = 0.000004 c
  распределение reversed:
            merge_sort: t = 0.001320 c
         counting_sort: t = 0.000178 c
        radix_sort_lsd: t = 0.000592 c
             heap_sort: t = 0.001664 c
     quick_sort (ЛР 3): t = 0.001284 c
     sorted() (эталон): t = 0.000005 c
  распределение almost_sorted:
            merge_sort: t = 0.001526 c
         counting_sort: t = 0.000173 c
        radix_sort_lsd: t = 0.000453 c
             heap_sort: t = 0.001917 c
     quick_sort (ЛР 3): t = 0.001388 c
     sorted() (эталон): t = 0.000013 c
n = 3000:
  распределение random_wide:
            merge_sort: t = 0.006625 c
         counting_sort: пропуск (диапазон ключей)
        radix_sort_lsd: t = 0.004267 c
             heap_sort: t = 0.006660 c
     quick_sort (ЛР 3): t = 0.004848 c
     sorted() (эталон): t = 0.000173 c
  распределение random_small:
            merge_sort: t = 0.006476 c
         counting_sort: t = 0.000369 c
        radix_sort_lsd: t = 0.001309 c
             heap_sort: t = 0.006476 c
     quick_sort (ЛР 3): t = 0.001671 c
     sorted() (эталон): t = 0.000149 c
  распределение sorted:
            merge_sort: t = 0.004236 c
         counting_sort: t = 0.000548 c
        radix_sort_lsd: t = 0.001804 c
             heap_sort: t = 0.006890 c
     quick_sort (ЛР 3): t = 0.004095 c
     sorted() (эталон): t = 0.000015 c
  распределение reversed:
            merge_sort: t = 0.004437 c
         counting_sort: t = 0.000550 c
        radix_sort_lsd: t = 0.001857 c
             heap_sort: t = 0.006053 c
     quick_sort (ЛР 3): t = 0.004110 c
     sorted() (эталон): t = 0.000016 c
  распределение almost_sorted:
            merge_sort: t = 0.005261 c
         counting_sort: t = 0.000545 c
        radix_sort_lsd: t = 0.001821 c
             heap_sort: t = 0.006993 c
     quick_sort (ЛР 3): t = 0.004113 c
     sorted() (эталон): t = 0.000041 c
n = 10000:
  распределение random_wide:
            merge_sort: t = 0.025024 c
         counting_sort: пропуск (диапазон ключей)
        radix_sort_lsd: t = 0.014341 c
             heap_sort: t = 0.025537 c
     quick_sort (ЛР 3): t = 0.017529 c
     sorted() (эталон): t = 0.001067 c
  распределение random_small:
            merge_sort: t = 0.023769 c
         counting_sort: t = 0.001160 c
        radix_sort_lsd: t = 0.004406 c
             heap_sort: t = 0.024966 c
     quick_sort (ЛР 3): t = 0.005024 c
     sorted() (эталон): t = 0.000891 c
  распределение sorted:
            merge_sort: t = 0.015883 c
         counting_sort: t = 0.001866 c
        radix_sort_lsd: t = 0.006283 c
             heap_sort: t = 0.026409 c
     quick_sort (ЛР 3): t = 0.014892 c
     sorted() (эталон): t = 0.000044 c
  распределение reversed:
            merge_sort: t = 0.016486 c
         counting_sort: t = 0.001893 c
        radix_sort_lsd: t = 0.007721 c
             heap_sort: t = 0.023951 c
     quick_sort (ЛР 3): t = 0.015013 c
     sorted() (эталон): t = 0.000068 c
  распределение almost_sorted:
            merge_sort: t = 0.020145 c
         counting_sort: t = 0.001820 c
        radix_sort_lsd: t = 0.006210 c
             heap_sort: t = 0.026253 c
     quick_sort (ЛР 3): t = 0.015269 c
     sorted() (эталон): t = 0.000154 c
n = 30000:
  распределение random_wide:
            merge_sort: t = 0.081197 c
         counting_sort: пропуск (диапазон ключей)
        radix_sort_lsd: t = 0.043212 c
             heap_sort: t = 0.088452 c
     quick_sort (ЛР 3): t = 0.057229 c
     sorted() (эталон): t = 0.004033 c
  распределение random_small:
            merge_sort: t = 0.077979 c
         counting_sort: t = 0.003662 c
        radix_sort_lsd: t = 0.013930 c
             heap_sort: t = 0.084092 c
     quick_sort (ЛР 3): t = 0.014523 c
     sorted() (эталон): t = 0.002737 c
  распределение sorted:
            merge_sort: t = 0.050861 c
         counting_sort: t = 0.005489 c
        radix_sort_lsd: t = 0.023610 c
             heap_sort: t = 0.088848 c
     quick_sort (ЛР 3): t = 0.048058 c
     sorted() (эталон): t = 0.000189 c
  распределение reversed:
            merge_sort: t = 0.052510 c
         counting_sort: t = 0.005368 c
        radix_sort_lsd: t = 0.023274 c
             heap_sort: t = 0.080836 c
     quick_sort (ЛР 3): t = 0.047459 c
     sorted() (эталон): t = 0.000195 c
  распределение almost_sorted:
            merge_sort: t = 0.068916 c
         counting_sort: t = 0.005612 c
        radix_sort_lsd: t = 0.023447 c
             heap_sort: t = 0.089542 c
     quick_sort (ЛР 3): t = 0.048011 c
     sorted() (эталон): t = 0.000600 c
n = 100000:
  распределение random_wide:
            merge_sort: t = 0.302872 c
         counting_sort: пропуск (диапазон ключей)
        radix_sort_lsd: t = 0.147087 c
             heap_sort: t = 0.338071 c
     quick_sort (ЛР 3): t = 0.216474 c
     sorted() (эталон): t = 0.015155 c
  распределение random_small:
            merge_sort: t = 0.295080 c
         counting_sort: t = 0.012704 c
        radix_sort_lsd: t = 0.044581 c
             heap_sort: t = 0.317965 c
     quick_sort (ЛР 3): t = 0.047473 c
     sorted() (эталон): t = 0.009669 c
  распределение sorted:
            merge_sort: t = 0.184747 c
         counting_sort: t = 0.018492 c
        radix_sort_lsd: t = 0.080338 c
             heap_sort: t = 0.343382 c
     quick_sort (ЛР 3): t = 0.170206 c
     sorted() (эталон): t = 0.000699 c
  распределение reversed:
            merge_sort: t = 0.190848 c
         counting_sort: t = 0.017364 c
        radix_sort_lsd: t = 0.094051 c
             heap_sort: t = 0.320597 c
     quick_sort (ЛР 3): t = 0.168683 c
     sorted() (эталон): t = 0.000674 c
  распределение almost_sorted:
            merge_sort: t = 0.257514 c
         counting_sort: t = 0.018306 c
        radix_sort_lsd: t = 0.079440 c
             heap_sort: t = 0.335678 c
     quick_sort (ЛР 3): t = 0.176338 c
     sorted() (эталон): t = 0.002043 c
график сохранён: bench_random_wide.png
график сохранён: bench_random_small.png
график сохранён: bench_sorted.png
график сохранён: bench_reversed.png
график сохранён: bench_almost_sorted.png
Таблица свойств:
алгоритм | лучший | средний | худший | память | стабильна | ограничения
merge_sort | n log n | n log n | n log n | O(n) | да | нужна доп. память
counting_sort | n + k | n + k | n + k | O(n + k) | да | целые ключи; при k >> n теряет смысл
radix_sort_lsd | d·n | d·n | d·n | O(n + 10) | да | неотрицательные целые; d растёт с max
heap_sort | n log n | n log n | n log n | O(1) | нет | плохая локальность кэша
quick_sort (ЛР 3) | n log n | n log n | n^2 | O(n) | нет | худший случай маловероятен
sorted() (эталон) | n | n log n | n log n | O(n) | да | —
```

### Анализ результатов

При n=100000 на узком диапазоне counting_sort занимает 0,012704 с, radix — 0,044581 с, merge — 0,295080 с. На широком диапазоне counting пропущен из-за размера диапазона; radix (0,147087 с) быстрее остальных учебных сортировок. sorted() быстрее учебных реализаций на всех измеренных распределениях. На почти упорядоченных данных особенно заметна адаптивность sorted().

### Графическое представление результатов

![bench_random_wide.png](bench_random_wide.png)

*Рисунок 1 — Результаты эксперимента: bench random wide.*

![bench_random_small.png](bench_random_small.png)

*Рисунок 2 — Результаты эксперимента: bench random small.*

![bench_sorted.png](bench_sorted.png)

*Рисунок 3 — Результаты эксперимента: bench sorted.*

![bench_reversed.png](bench_reversed.png)

*Рисунок 4 — Результаты эксперимента: bench reversed.*

![bench_almost_sorted.png](bench_almost_sorted.png)

*Рисунок 5 — Результаты эксперимента: bench almost sorted.*

## Вывод

Результаты и их интерпретация приведены в разделе эксперимента.

Вердикт: принять для проверенных классов входов; теоретические ограничения сохраняются.
