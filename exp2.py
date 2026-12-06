import numpy as np
import time

N = 8192  # 8192 * 8192 * 4 байта = 256 МиБ
print(f" Опыт 2: Матрица {N}x{N} ({N*N*4 / (1024*1024):.0f} МиБ) ")

a = np.arange(N*N, dtype=np.int32).reshape(N, N)

times_row = []
for run in range(3):
    s = 0
    t0 = time.perf_counter()
    for i in range(N):
        s += a[i, :].sum()
    t1 = time.perf_counter()
    times_row.append(t1 - t0)
    print(f"  Строки, прогон {run+1}: {times_row[-1]*1000:.2f} мс, сумма={s}")

times_col = []
for run in range(3):
    s = 0
    t0 = time.perf_counter()
    for j in range(N):
        s += a[:, j].sum()
    t1 = time.perf_counter()
    times_col.append(t1 - t0)
    print(f"  Столбцы, прогон {run+1}: {times_col[-1]*1000:.2f} мс, сумма={s}")

avg_row = sum(times_row) / 3
avg_col = sum(times_col) / 3
print(f"\nСреднее по строкам: {avg_row*1000:.2f} мс")
print(f"Среднее по столбцам: {avg_col*1000:.2f} мс")
print(f"Отношение (столбцы / строки): {avg_col / avg_row:.2f}x")
