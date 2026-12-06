import mmap
import os
import time

PAGE_SIZE = mmap.PAGESIZE
BLOCK_SIZE = 256 * 1024 * 1024  # 256 МиБ

def read_proc_status():
    with open('/proc/self/status') as f:
        lines = f.readlines()
    vmsize = 0
    vmrss = 0
    for line in lines:
        if line.startswith('VmSize:'):
            vmsize = int(line.split()[1]) // 1024  # в МиБ
        elif line.startswith('VmRSS:'):
            vmrss = int(line.split()[1]) // 1024
    return vmsize, vmrss

def read_minor_faults():
    with open('/proc/self/stat') as f:
        data = f.read()
    tail = data.rsplit(')', 1)[1].split()
    return int(tail[7])  # minor faults

def print_mem(label, prev_faults=None):
    vmsize, vmrss = read_proc_status()
    faults = read_minor_faults()
    delta = faults - prev_faults if prev_faults is not None else 0
    print(f"{label:25} | VmSize: {vmsize:5} MiB | RSS: {vmrss:5} MiB | MinorFaults: {faults} (Δ {delta})")
    return faults

print(" Опыт 1: Выделение vs Получение ")
f0 = print_mem("Начало")

mem = mmap.mmap(-1, BLOCK_SIZE, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
f1 = print_mem("После выделения", f0)

checksum = 0
t0 = time.perf_counter()
for i in range(0, BLOCK_SIZE, PAGE_SIZE):
    checksum += mem[i]
t_read = time.perf_counter() - t0
f2 = print_mem("После первого чтения", f1)
print(f"  (чексумма: {checksum}, время чтения: {t_read*1000:.3f} мс)")


t0 = time.perf_counter()
for i in range(0, BLOCK_SIZE, PAGE_SIZE):
    mem[i] = 1
t_write1 = time.perf_counter() - t0
f3 = print_mem("После первой записи", f2)
print(f"  (время записи 1: {t_write1*1000:.3f} мс)")

t0 = time.perf_counter()
for i in range(0, BLOCK_SIZE, PAGE_SIZE):
    mem[i] = 2
t_write2 = time.perf_counter() - t0
f4 = print_mem("После повторной записи", f3)
print(f"  (время записи 2: {t_write2*1000:.3f} мс)")

check_offsets = [0, PAGE_SIZE, 2*PAGE_SIZE, BLOCK_SIZE - PAGE_SIZE]
for off in check_offsets:
    assert mem[off] == 2, f"Ошибка: mem[{off}] = {mem[off]}"
print(f"  Проверка значений: OK")

mem.close()
f5 = print_mem("После освобождения", f4)
print(" Конец опыта 1 ")
