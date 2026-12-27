# دفترچه یادداشت دوره ۲۱۶ روزه Python Backend & AI

---

## روز ۱ — مرور Event Loop و مقایسه عملی `sync` در برابر `asyncio.gather`

- **فایل تمرین:** [`month01/week01/day01_benchmark_gather.py`](month01/week01/day01_benchmark_gather.py)
- **نتیجه بنچمارک (۵ سرویس `1.0s`):**
  - Sequential: `5.04s`
  - Concurrent (`asyncio.gather`): `1.01s`
  - **Speedup:** `5.00x`

![مقایسه Sequential و asyncio.gather روی ۱ Thread و ۱ Event Loop](month01/week01/day01_sequential_vs_gather.jpg)

### 📝 نکات ثبت‌شده در طول جلسه

1. داخل تابع معمولی (`def`) نمی‌توان `await` نوشت (پایتون `SyntaxError` می‌دهد)، چون تابع معمولی قابلیت متوقف شدن وسط اجرا و از سر گرفته شدن توسط `Event Loop` را ندارد.
2. **نکته پرتکرار مصاحبه بک‌اند پایتون:** اگر پرسیدند «آیا `asyncio` کد را موازی (`Parallel`) روی چند هسته اجرا می‌کند؟» جواب قاطعانه **نه** است! `asyncio` روی **یک Thread و یک Event Loop** اجرا می‌شود و از طریق جابه‌جایی سریع هنگام انتظارهای I/O، **`Concurrency`** ایجاد می‌کند.
3. **`Cooperative Multitasking` (چندوظیفگی تعاونی/همکاری‌محور):**
   - `Event Loop` هیچ‌وقت به زور کار را از دست یک تابع نمی‌گیرد.
   - جابه‌جایی به درخواست بعدی فقط وقتی رخ می‌دهد که تابع جاری خودش به یک `await` (مثل انتظار شبکه یا دیتابیس) برسد و بگوید: «من فعلاً منتظرم، برو بعدی.»
   - در محاسبه سنگین CPU (یا حتی وقتی داخل `async def` به اشتباه بنویسی `time.sleep(3)` یا `requests.get(...)`)، هیچ نقطه‌ای برای تحویل دادن کنترل به `Event Loop` نیست. پس آن تنها Thread به مدت ۳ ثانیه کامل قفل (`block`) می‌شود و هیچ درخواست دیگری جواب نمی‌گیرد!
   - **قاعده طلایی:** فقط نوشتن `async def` بالای یک تابع، آن را جادویی و غیرمسدودکننده (`non-blocking`) نمی‌کند.

### 🔍 نکات تکمیلی از Code Review و دیباگ امروز

- **ساختن Coroutine ≠ اجرا کردن آن:** صدا زدن `fetch_service(...)` بدون `await` یک `Coroutine object` برمی‌گرداند و بدنه تابع اجرا نمی‌شود (`RuntimeWarning: coroutine '...' was never awaited`).
- **`time.perf_counter()` در برابر `time.time()`:** برای بنچمارک و اندازه‌گیری مدت‌زمان (`duration`) همیشه از `time.perf_counter()` استفاده کن (دقیق و مقاوم در برابر تغییر ساعت سیستم).
- **یک `Event Loop` در کل برنامه:** الگوی استاندارد، نوشتن یک `async def main() -> None:` و فراخوانی **`asyncio.run(main())` فقط یک بار** است.
- **`asyncio.gather(*tasks)`:**
  - آرگومان‌های جداگانه می‌گیرد، پس لیست coroutineها باید با `*` باز (`unpack`) شود.
  - خروجی همیشه **به همان ترتیب ورودی‌ها** برگردانده می‌شود (حتی اگر تسک کوتاه‌تر زودتر تمام شود).
- **نکته Typing (Pylance):** چون `list` قابل تغییر (`mutable`) است، در تایپینگ پایتون **Invariant** محسوب می‌شود؛ پس `list[tuple[str, int]]` به `list[tuple[str, float]]` قابل انتساب نیست (راه‌حل: نوشتن `1.0` یا استفاده از `Sequence[tuple[str, float]]`).
- **تفاوت `await asyncio.sleep(1)` و `time.sleep(1)`:**
  - با `await asyncio.sleep(1)`، تسک متوقف (`suspend`) می‌شود و کنترل به `Event Loop` برمی‌گردد تا تسک‌های بعدی شروع شوند → کل زمان **~۱ ثانیه**.
  - با `time.sleep(1)`، خودِ Threadِ اجراکننده `Event Loop` قفل می‌شود و کنترل به کسی برنمی‌گردد → کل زمان **~۵ ثانیه**.

### ✅ شرط قبولی (Done Check)

> چرا ۵ `asyncio.sleep(1.0)` با `asyncio.gather` در حدود ۱ ثانیه تمام می‌شود نه ۵ ثانیه؟
>
> **پاسخ:** `asyncio.gather` همه ۵ تسک را روی یک `Event Loop` زمان‌بندی می‌کند. هر تسک به‌محض رسیدن به `await asyncio.sleep(1.0)`، متوقف (`suspend`) می‌شود و کنترل را به `Event Loop` پس می‌دهد تا تسک بعدی فوراً شروع شود. بنابراین هر ۵ انتظار به‌صورت هم‌زمان با هم هم‌پوشانی (`overlap`) می‌کنند و کل کار تقریباً برابر با طولانی‌ترین انتظار (`~1s`) طول می‌کشد — نه مجموع آن‌ها (`5s`). این **Concurrency روی یک Thread** است، نه Parallelism روی ۵ هسته CPU.

### 🍕 مقایسه `Async IO`، `Threading` و `Multiprocessing` (از ساده تا فنی)

#### نسخه ساده (مثال رستوران)
- **`Async IO` (۱ سرآشپز زرنگ):** پیتزا را می‌گذارد توی فر تایمردار و تا پخته شود می‌رود سراغ سالاد. شرطش: همه‌ی وسایل باید تایمردار (`async`) باشند.
- **`Threading` (کارمند کمکی در ۱ آشپزخانه):** اگر دستگاه قدیمی زنگ ندارد (`requests`) و کسی باید کنارش بایستد، یک کارمند کمکی (`Thread`) می‌گذاریم کنارش تا سرآشپز اصلی آزاد بماند.
- **`Multiprocessing` (چند آشپزخانه جدا):** برای کارِ سنگین و بی‌وقفه (مثل رنده کردن ۱۰ تن سیب‌زمینی)، ۱۰ کارمند توی یک آشپزخانه با **۱ رنده (`GIL`)** به هم می‌ریزند و سریع‌تر نمی‌شوند. باید چند آشپزخانه جدا (`چند هسته CPU`) داشت تا واقعاً هم‌زمان کار کنند.

#### نسخه فنی و مصاحبه‌ای
| سناریو | انتخاب درست | دلیل فنی | چرا بقیه اشتباه‌اند؟ |
|---|---|---|---|
| **I/O-bound با کتابخانه async** (`httpx`, `asyncpg`) | **`Async IO`** (`asyncio.gather`) | یک Thread و یک Event Loop با جابه‌جایی تعاونی سر `await`، هزاران انتظار شبکه را هم‌پوشانی می‌کند. | Threading/Multiprocessing سربار حافظه و context-switch بیشتری دارند. |
| **I/O-bound با کتابخانه blocking قدیمی** (`requests`, SDK قدیمی) | **`Threading`** (`await asyncio.to_thread(...)` یا مسیر `def` در FastAPI) | هنگام انتظار شبکه/I/O، پایتون **GIL را آزاد می‌کند** و Thread دیگری بدون قفل شدن Event Loop اجرا می‌شود. | استفاده مستقیم از `requests.get` در `async def` کل Event Loop را فریز می‌کند؛ Multiprocessing هم برای صرفاً انتظار شبکه اسراف منابع است. |
| **CPU-bound سنگین** (پردازش ویدیو، تصویر، ریاضی/ML) | **`Multiprocessing`** (`ProcessPoolExecutor` یا workerهایی مثل Celery) | هر Process یک مفسر پایتون و **GIL جداگانه** روی یک هسته CPU مستقل دارد → **Parallelism واقعی**. | در `asyncio` نقطه `await` نیست و Event Loop فریز می‌شود؛ در `Threading` هم به‌خاطر GIL روی کد خالص پایتون سرعتی اضافه نمی‌شود. |

**قاعده ۱۰ ثانیه‌ای:**
- منتظریم + ابزار async داریم ⟶ `Async IO`
- منتظریم + ابزار blocking داریم ⟶ `Threading` (`asyncio.to_thread`)
- کار سنگین CPU داریم ⟶ `Multiprocessing`

### 🎯 Engineering Summary (EN — High-Signal Takeaways)

- **Coroutine creation ≠ execution:** Calling `async def` without `await` returns a coroutine object; it only runs when scheduled on the event loop (`await`, `asyncio.run`, `asyncio.gather`, `create_task`).
- **Cooperative multitasking:** `asyncio` runs on **1 thread / 1 event loop**. Control switches **only** at `await` points (I/O suspension). Writing `async def` alone does not make code non-blocking — `time.sleep()`, `requests.get()`, or heavy CPU loops block the entire event loop.
- **Why `gather` is ~1s, not 5s:** `asyncio.gather(*tasks)` schedules all coroutines together so their I/O waits **overlap**. Total time ≈ longest wait (`1.01s` vs `5.04s`, **5.00x speedup**), and results preserve **input order**.
- **Concurrency vs Parallelism (GIL rule):**
  - Async I/O library (`httpx`, `asyncpg`) → **`asyncio`** (single-threaded concurrency).
  - Blocking I/O library (`requests`) → **`threading`** / `asyncio.to_thread()` (GIL is released during I/O wait).
  - Heavy CPU work (video, ML, math) → **`multiprocessing`** (separate processes/GILs across CPU cores = true parallelism).
- **Production essentials:** Use `time.perf_counter()` for benchmarks, call `asyncio.run(main())` **once** per program, and unpack iterables with `*` for `asyncio.gather(*tasks)`.

