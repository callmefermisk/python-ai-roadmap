"""
Day 1: Benchmark Sequential vs. asyncio.gather
Compare 5 simulated I/O-bound tasks (using asyncio.sleep) sequentially vs concurrently.
"""

# TODO 1: Import required standard library modules (asyncio, time)
import asyncio
import time

# TODO 2: Define an async function `fetch_service` with Type Hints
#   - Parameters: name (str), delay (float)
#   - Return type: str
#   - Print start/finish info and simulate I/O wait with asyncio.sleep


async def fetch_service(name: str, delay: float) -> str:
    start_time = time.perf_counter()
    print(f"[{name}] start")
    await asyncio.sleep(delay)
    end_time = time.perf_counter()
    duration = end_time - start_time
    print(f"[{name}] end ({duration:.2f}s)")
    return f"service '{name}' completed in {duration:.2f}s"

# TODO 3: Define an async function `run_sequential` with Type Hints
#   - Accept a list of services (name, delay)
#   - Measure execution time using a monotonic high-precision timer
#   - Await each service one by one in a loop
#   - Return (results, elapsed_time)


async def run_sequential(
    services: list[tuple[str, float]],
) -> tuple[list[str], float]:
    results: list[str] = []
    start_time = time.perf_counter()
    for name, delay in services:
        temp = await fetch_service(name, delay)
        results.append(temp)
    elapsed = time.perf_counter() - start_time
    return results, elapsed



# TODO 4: Define an async function `run_concurrent` with Type Hints
#   - Accept the same list of services
#   - Measure execution time accurately
#   - Run all services concurrently with asyncio.gather (remember unpacking!)
#   - Return (results, elapsed_time)
async def run_concurrent(
    services: list[tuple[str, float]],
) -> tuple[list[str], float]:
    tasks = [fetch_service(name, delay) for name, delay in services]
    start_time = time.perf_counter()
    results = await asyncio.gather(*tasks)
    elapsed = time.perf_counter() - start_time
    return list(results), elapsed


# TODO 5: Define `async def main() -> None`
#   - Create 5 simulated services (e.g., 1.0s each)
#   - Run both sequential and concurrent benchmarks
#   - Print timing results and Speedup ratio (seq_time / conc_time)


async def main() -> None:
    services: list[tuple[str, float]] = [
        ("auth", 1.0),
        ("profile", 1.0),
        ("payments", 1.0),
        ("notifications", 1.0),
        ("orders", 1.0),
    ]

    print("=== Sequential ===")
    seq_results, seq_time = await run_sequential(services)
    print(f"Sequential time: {seq_time:.2f}s")
    print(f"Sequential results: {seq_results}\n")

    print("=== Concurrent (asyncio.gather) ===")
    conc_results, conc_time = await run_concurrent(services)
    print(f"Concurrent time: {conc_time:.2f}s")
    print(f"Concurrent results: {conc_results}\n")

    speedup = seq_time / conc_time if conc_time > 0 else 0.0
    print(f"Speedup: {speedup:.2f}x")


# TODO 6: Add the standard Python entry point (`if __name__ == "__main__":`) to run main()
if __name__ == "__main__":
    asyncio.run(main())
