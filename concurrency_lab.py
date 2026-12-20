import asyncio
import random
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from time import perf_counter


def pool_sums(pool_type, arrays):
    with pool_type(max_workers=4) as pool:
        return list(pool.map(sum, arrays))


async def sum_chunks(numbers):
    total = 0
    for start in range(0, len(numbers), 10000):
        total += sum(numbers[start:start + 10000])
        await asyncio.sleep(0)
    return total


async def async_sums(arrays):
    return await asyncio.gather(*(sum_chunks(a) for a in arrays))


def benchmark(arrays):
    methods = {
        "Последовательно": lambda: list(map(sum, arrays)),
        "Потоки": lambda: pool_sums(ThreadPoolExecutor, arrays),
        "Asyncio": lambda: asyncio.run(async_sums(arrays)),
        "Процессы": lambda: pool_sums(ProcessPoolExecutor, arrays),
    }
    results, times = {}, {}
    for name, run in methods.items():
        start = perf_counter()
        results[name] = run()
        times[name] = perf_counter() - start
    sums = results["Последовательно"]
    if not all(values == sums for values in results.values()):
        raise ValueError("Суммы не совпали")
    return sums, times


def main():
    rng = random.Random(42)
    lines = []
    summary = []
    for size in (1000, 10000, 100000):
        arrays = [[rng.randint(1, 1000) for _ in range(size)] for _ in range(20)]
        sums, times = benchmark(arrays)
        lines.append(f"\n20 массивов по {size} чисел")
        lines.extend(f"Массив {i:2}: {s}" for i, s in enumerate(sums, 1))
        lines.append("Суммы совпали у всех четырёх способов.")
        summary.append((size, times))
    lines.append("\nВремя обработки 20 массивов, с")
    lines.append(f"{'Размер':>8}" + "".join(f"{name:>18}" for name in times))
    for size, times in summary:
        lines.append(f"{size:8}" + "".join(f"{t:18.6f}" for t in times.values()))
    report = "\n".join(lines).strip() + "\n"
    print(report, end="")
    Path(__file__).with_name("results.txt").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
