import time
import numpy as np
from multiprocessing import Pool, cpu_count

# --- Функция, которую нужно ускорить ---
def check_condition(x):
    # Имитация некоторой вычислительно сложной проверки
    # (например, поиск в большом массиве, сложная математика)
    # Допустим, мы ищем число, которое при возведении в степень 2010
    # оканчивается на 7 (просто пример, не реальная задача)
    if (x**2010) % 10 == 7:
        return True
    return False

# --- Сравнение производительности ---

def classical_loop(start, end):
    """Обычный цикл Python."""
    found = []
    for i in range(start, end):
        if check_condition(i):
            found.append(i)
    return found

def numpy_loop(start, end):
    """Использование NumPy для генерации диапазона и векторизованной проверки (если check_condition векторизована)."""
    # Для этой конкретной check_condition, векторизация затруднительна,
    # так как она работает поэлементно. Но для других задач NumPy может дать огромный прирост.
    # Здесь мы просто имитируем, что NumPy может сделать проверку быстрее,
    # если бы она была векторизована.
    # Для реальной векторизации, check_condition должна принимать np.array.
    print("NumPy: Векторизация для этой check_condition затруднительна, используем итерацию.")
    return classical_loop(start, end) # В данном случае, без векторизации, будет как классический цикл

def parallel_loop(start, end, num_processes=cpu_count()):
    """Использование multiprocessing для параллельного перебора."""
    def worker(args):
        s, e = args
        results = []
        for i in range(s, e):
            if check_condition(i):
                results.append(i)
        return results

    # Разделяем диапазон на части для каждого процесса
    step = (end - start) // num_processes
    ranges = []
    for i in range(num_processes):
        s = start + i * step
        e = start + (i + 1) * step if i < num_processes - 1 else end
        ranges.append((s, e))

    with Pool(processes=num_processes) as pool:
        # pool.map выполняет worker для каждого элемента в ranges параллельно
        all_results = pool.map(worker, ranges)

    # Объединяем результаты из всех процессов
    final_results = [item for sublist in all_results for item in sublist]
    return final_results

# --- Запуск тестов ---
if __name__ == "__main__":
    # Осторожно: большой диапазон может занять много времени!
    # Попробуйте с меньшими числами для начала.
    search_start = 100000000000000000000 # Большое число, чтобы сделать проверку медленнее
    search_end = search_start + 1000000 # Перебираем 1 миллион чисел

    print(f"Начало поиска в диапазоне: [{search_start}, {search_end})")

    # Классический цикл
    start_time = time.time()
    results_classical = classical_loop(search_start, search_end)
    end_time = time.time()
    print(f"Классический цикл: Найдено {len(results_classical)} чисел за {end_time - start_time:.4f} сек.")
    # print(f"Найденные числа (классический): {results_classical}")

    # NumPy (без векторизации здесь, но для других задач может быть быстрее)
    start_time = time.time()
    results_numpy = numpy_loop(search_start, search_end)
    end_time = time.time()
    print(f"NumPy (итеративно): Найдено {len(results_numpy)} чисел за {end_time - start_time:.4f} сек.")
    # print(f"Найденные числа (NumPy): {results_numpy}")

    # Параллельный цикл
    start_time = time.time()
    results_parallel = parallel_loop(search_start, search_end)
    end_time = time.time()
    print(f"Параллельный цикл: Найдено {len(results_parallel)} чисел за {end_time - start_time:.4f} сек.")
    # print(f"Найденные числа (параллельный): {results_parallel}")

    # Проверка, что результаты совпадают
    assert sorted(results_classical) == sorted(results_numpy) == sorted(results_parallel)
