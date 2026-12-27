# دليل الشيفرة | Code guide

## البنية | Architecture

| File | الوظيفة | Role |
| --- | --- | --- |
| `raw/root.json`, `raw/*/catalog.json`, `raw/*/*.json` | شجرة جوجل الأصلية دون تعديل. | Unmodified STAC root, child catalogs and collection files. |
| `raw/non_commercial`, `raw/share_alike`, `raw/repository-license`, `raw/repository-readme` | ملفات الحقوق الرسمية عند اللقطة. | Exact supplemental Google repository files fetched at capture. |
| `manifest.json` | تاريخ الالتقاط ومسار كل تنزيل وإشارات نسخة HTTP. | Capture timestamp, URLs and HTTP revision metadata for every download. |
| `fetch_catalog.py` | يتتبع روابط `child` الرسمية ويفصل الحقائق عن تعذر التنزيل. | Walks official STAC child links, downloads complete files, retries transient failures and records any final errors. |
| `build.py` | ينظف حقول التحليل، يحدد الفجوات ويحسب النتائج ويجمع إصدار HTML. | Normalizes dates, status, topics, bands, flags and license fields. Computes stable numbered analysis values and paired conclusions; embeds the data and code in one HTML. |
| `frame.html` | الهيكل وسياسة المحتوى. | Entry shell; the content policy blocks runtime connections, third-party assets and form submissions. |
| `style.css` | التباين والشبكات المرنة واتجاه العرض. | Responsive layout, right-to-left and left-to-right typography, panels, data tables and focus styles. |
| `app.js` | العرض والترجمة والتحكم والمحاكاة ورسوم SVG. | Locale helper, selectors, views, vanilla event handlers, charts, record details, and scenario calculations. Catalog text is escaped before rendering. |
| `browser_test.py` | يفتح التطبيق في Chrome ويختبر الأزرار وعدد النتائج ويصور الشاشات. | Runs the real HTML in offline headless Chrome, exercises the controls, captures the actual displayed values and saves PNG screenshots. |
| `verify_numbers.py` | حاسبة مستقلة مبنية على JSON الخام وSQLite. | Independently reads raw JSON into SQLite and checks all 152 displayed analysis values in each language plus key values on other screens. |
| `browser-output.json`, `browser-test-results.json`, `verification-results.json` | المخرجات وسجل التحقق القابل للقراءة الآلية. | Browser display captures, interaction test summary, and independent numerical audit result. |

## Build and run | إعادة البناء والتشغيل

```sh
python build.py
```

The command uses only the Python standard library (Python 3.10 or newer) and saved source files. It produces `Earth-Engine-Atlas.html` and an inspectable `model.json`. Open the HTML directly. The app itself has no package installation, dependencies, API keys or server. It optionally stores only the selected default locale in browser local storage.

الأمر يعمل من الملفات المحفوظة بدون اتصال وباستخدام المكتبة القياسية لـPython 3.10 أو أحدث. افتح HTML مباشرة. التطبيق نفسه لا يحتاج إلى تثبيت أو مفاتيح أو خادم. التخزين المحلي إذا توفر مخصص للغة الافتراضية فقط.

## Verify | التحقق

```sh
python -m pip install requests websocket-client
python browser_test.py
python verify_numbers.py
```

`browser_test.py` needs a `google-chrome` executable and uses Chrome DevTools only to drive the local page, observe requests/errors and save pixels. It launches its own temporary Chrome profile. The two Python dependencies are test-only; the output HTML never imports them. `verify_numbers.py` only needs the Python standard library and SQLite with JSON functions. To verify the included captured data without rerunning Chrome, run the last command alone. Source snapshot comparisons use unrounded calculations; the printed percentage values are rounded only for display.

يتطلب اختبار Chrome وجود الأمر `google-chrome` وتبعيتين للاختبار فقط، ولا يعتمد عليهما ملف HTML. يُطلق الاختبار ملف تعريف مؤقتًا. برنامج التحقق العددي يستخدم JSON الخام وSQLite ويقرأ النص الذي عرضه المتصفح. يمكن تشغيل الأمر الأخير وحده للتحقق من مخرجات المتصفح المرفقة.

## Change the data and logic | تعديل البيانات والمنطق

- **New capture:** Work in a separate copy, run `python fetch_catalog.py`, inspect the manifest for missing files or schema changes, rebuild, rerun the audit and review fresh screenshots. The delivered snapshot should stay immutable. `fetch_catalog.py` follows the canonical source, so it is the only build command that needs source internet access.
- **New indicator:** Add its label, denominator, window, formula, assumption and conclusion in `build.py`; add a separately implemented raw-data query in `verify_numbers.py`. Rows use `key` for numeric audits and `n` for reader-facing order.
- **Presentation:** `app.js` keeps original terms, titles, identifiers and band names verbatim; translated interface copy uses `t(en, ar)` for literals and `l([en, ar])` for catalog-independent pairs. `render()` activates one of six views. `svgRank()` scales bars against one maximum; `chartLine()` renders annual counts and breaks its SVG path on a null. A published collection gap is never represented as an invented observation.
- **Time:** For series, `measureSeries()` counts valid starts by calendar year or counts closed intervals intersecting a year. Open ends are omitted from the latter. A zero is a count of no qualifying published metadata rows, not a zero in a scientific observation series.
- **Geography:** Selected `[lon, lat]` values are deliberate rounded example points. The screen is inclusive and uses source boxes. An exact world box is excluded where labeled, and comparisons never assume actual country-level data.
- **Simulation:** `sim()` labels the counted baseline and hypothetical values separately. The review model divides `N × minutes` by 60, and reverses with a floor capped at `N`. The one-for-one readiness model caps replacements at non-ready records, and uses a ceiling for the minimum whole replacements required by a target.

لتحديث اللقطة استخدم نسخة منفصلة، وشغّل سكربت التنزيل الذي يتصل بالمصدر الرسمي، وافحص بيان الملفات ثم أعد البناء والاختبار. لإضافة مؤشر اكتب تعريفه ومعادلته وافتراضه وخلاصته باللغتين وأضف حسابًا مستقلًا في برنامج التحقق. الأصل الإنجليزي لحقول الناشر يبقى كما هو. في المحاكاة، القيم المُحصاة من الكتالوج تختلف بوضوح عن النتائج المفترضة، والحساب العكسي لا يتجاوز عدد السجلات المتاحة.
