# دفتر پژوهش RadixGraph Extension

[خانه](../../README.fa.md) · [مدل و داده‌ها](../../research/README.md) · [مرجع پیاده‌سازی](../cpp-baseline.md)

[طرح و نقشهٔ راه](repeat-aware.fa.md) مرجع وضعیت مرحله‌هاست. نسخهٔ مرجع برای مقایسهٔ کد C++ همان [9ceb76f](https://github.com/SMMH1999/RadixGraph_Extension/commit/9ceb76f) است. در این نسخه فقط بازپخش مدل پایتون تأیید شده است.

| سابقه | نتیجه | مستندات |
|---|---|---|
| [PR 1](https://github.com/SMMH1999/RadixGraph_Extension/pull/1) · 30354c4 | غربالگری ده اثر و ساخت گراف کد | [مرور اولیه](snapshot-log-l1.fa.md) و [راهنمای گراف](../../RESEARCH.fa.md) |
| [ورود مقاله‌ها](https://github.com/SMMH1999/RadixGraph_Extension/commit/6e53205) | تکمیل مجموعهٔ شش PDF | [منابع](../../articles) |
| [PR 2](https://github.com/SMMH1999/RadixGraph_Extension/pull/2) · 84c063f | مرور متن کامل و مقایسهٔ سیاست‌های ثابت | [گزارش](snapshot-log-l2.fa.md)، [نقشهٔ روابط](paper-map.md) و [داده‌ها](../../research/replay.csv) |
| [PR 3](https://github.com/SMMH1999/RadixGraph_Extension/pull/3) · 9ceb76f | تعریف پرسش، فرضیهٔ رقیب و معیارهای پذیرش | [طرح](repeat-aware.fa.md) و [آزمون بازپخش](../../research/check_baseline.py) |
| [PR 4](https://github.com/SMMH1999/RadixGraph_Extension/pull/4) · b42136a | آماده‌سازی شاخهٔ آزمایش و ثبت معیارهای گزارش | [قالب PR](../../.github/pull_request_template.md) |

## شروع مرحلهٔ اول در experiment/baseline

پیش از تغییر سیاست ذخیره‌سازی، روی دو جریان با درجه و نرخ یکسان، توزیع مقصدها را تغییر دهید. نمونهٔ پرتکرار و پراکنده را با بذرهای مشترک اجرا کنید. دستورهای زیر از ریشهٔ مخزن، مدل قبلی و مسیرهای کد را بررسی می‌کنند.

```bash
python3 research/check_baseline.py
python3 lookup.py LogCompaction
python3 lookup.py GetNeighbours
```

- [ ] نسخهٔ کامپایلر، تنظیمات ساخت، سخت‌افزار، تعداد نخ، بذرها و شناسهٔ کامیت ثبت شوند.
- [ ] خروجی همسایه‌ها و وزن‌ها با مرجع ترتیبی، از جمله پس از حذف و درج مجدد، مقایسه شود.
- [ ] صدک ۹۹ تأخیر، توان نوشتن، اوج RSS، تعداد ادغام و بایت کپی با شمارنده‌های روشن و خاموش گزارش شوند.
- [ ] دادهٔ خام و دستور بازتولید در PR ثبت و وضعیت نقشهٔ راه بر اساس نتیجه به‌روز شود.

## نمونهٔ آزمایشی پس از نخستین اجرا

[پیاده‌سازی](implementation.fa.md) · [اجرای سبک و Colab](../../benchmarks/light/README.md) · [مقایسه با شش مرجع](pilot-comparison.fa.md)

دو شاخه به ترتیب feature/repeat-aware-log و experiment/repeat-aware-light هستند. شاخهٔ دوم تغییرات اولی را هم دارد. [نتیجهٔ Colab](colab-pilot.fa.md) معیار پذیرش را برآورده نکرد. گراف دانش با لایه‌های [پیاده‌سازی، ارزیابی و مقایسه](../../research/graph) هنگام فراخوانی lookup.py تکمیل می‌شود.

[نتایج تشخیص هزینهٔ نوشتن و اولویت‌های نسخهٔ دوم](diagnosis.fa.md)

[گزارش نهایی ارزیابی نسخهٔ دوم (PDF)](RadixGraph-V2-fa.pdf) · [داده‌های پشتیبان](../../research/v2-colab)
