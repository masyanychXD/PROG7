import math
import timeit
import threading


def integrate(f, a, b, *, n_iter=1000):
    """Вычисляет интеграл функции f на отрезке [a, b] методом средних прямоугольников."""
    dx = (b - a) / n_iter
    total = 0.0
    for i in range(n_iter):
        x = a + (i + 0.5) * dx
        total += f(x)
    return total * dx


# Пример использования и замера времени
if __name__ == "__main__":
    result = integrate(math.sin, 0, math.pi / 2, n_iter=100000)
    print(f"∫sin(x)dx от 0 до π/2 ≈ {result}")

    # Замер времени для разных n_iter
    for n in [10**4, 10**5, 10**6]:
        time = timeit.timeit(
            "integrate(math.sin, 0, math.pi/2, n_iter=n)",
            setup=f"import math; from __main__ import integrate; n={n}",
            number=10,  # повторы
        )
        print(f"n_iter={n}: {time:.4f} секунд (10 запусков)")


def integrate_threaded(f, a, b, n_iter=1000, n_threads=4):
    """Многопоточное вычисление интеграла."""
    dx = (b - a) / n_iter
    step = n_iter // n_threads
    total = 0.0
    lock = threading.Lock()

    def worker(start, end):
        nonlocal total
        local_sum = 0.0
        for i in range(start, end):
            x = a + (i + 0.5) * dx
            local_sum += f(x)
        with lock:
            total += local_sum

    threads = []
    for i in range(n_threads):
        start = i * step
        end = (i + 1) * step if i != n_threads - 1 else n_iter
        t = threading.Thread(target=worker, args=(start, end))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    return total * dx


if __name__ == "__main__":
    for n in [10**6]:
        # Однопоточная версия
        t1 = timeit.timeit(
            "integrate(math.sin, 0, math.pi/2, n_iter=n)",
            setup=f"import math; from __main__ import integrate; n={n}",
            number=5,
        )

        # Многопоточная версия
        t2 = timeit.timeit(
            "integrate_threaded(math.sin, 0, math.pi/2, n_iter=n, n_threads=4)",
            setup=f"import math; from __main__ import integrate_threaded; n={n}",
            number=5,
        )

        print(f"n_iter={n}:")
        print(f"  Однопоточная: {t1:.3f} сек")
        print(f"  4 потока:     {t2:.3f} сек")
        print(f"  Ускорение:    {t1/t2:.2f}x")
