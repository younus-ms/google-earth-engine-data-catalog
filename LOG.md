# سجل البناء والتحقق | Build and verification log

## 2026-12-26 · Source capture

- Read the [official catalog](https://developers.google.com/earth-engine/datasets/catalog) and [Google’s STAC repository](https://github.com/google/earthengine-catalog). Retrieved the [canonical STAC root](https://storage.googleapis.com/earthengine-stac/catalog/catalog.json) and its child catalogs and collections. Capture completed 2026-12-26T18:51:25.315467Z: STAC 1.0.0; 1 root, 135 linked branch catalogs, 1,209 collections, 4 additional official repository files, 0 failures. The manifest retains every URL and HTTP ETag, last-modified or generation where sent.
- Compared canonical filenames, collection IDs and box formats. All 1,209 collection IDs are unique. The single published temporal interval per collection and the single four-number box per record were processed; no aggregated country rows or asset measurements were used.
- Matched the raw `license`, license links and `gee:terms_of_use` per record. Reviewed the Google repository [license](https://raw.githubusercontent.com/google/earthengine-catalog/main/LICENSE), [non-commercial list](https://raw.githubusercontent.com/google/earthengine-catalog/main/non_commercial_datasets.jsonnet), [share-alike list](https://raw.githubusercontent.com/google/earthengine-catalog/main/share_alike_datasets.jsonnet) and [commercial access documentation](https://developers.google.com/earth-engine/guides/access). The 49 flagged records are the union of explicit identifiers and the Google list, not a count of every legally restricted collection. No individual legal advice or provider-by-provider clearance is claimed.
- حُمِّل جذر STAC الرسمي والفروع والمجموعات في 26 ديسمبر 2026، 18:51 UTC. عدد المجموعات 1,209، بلا معرفات مكررة أو تنزيلات فاشلة. محفوظة قواعد الحقوق والنسخة الحرفية من شروط المجموعة ومراجعها حيث نُشرت. الإشارة الآلية ليست مراجعة قانونية لكل مزود.

## Source error and corrections | خطأ المصدر وطريقة معالجته

| Issue | Published evidence | Handling |
| --- | --- | --- |
| Reversed temporal interval | [COPERNICUS/MARINE/WAV/ANFC_0_083DEG_STATIC](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_MARINE_WAV_ANFC_0_083DEG_STATIC) explicitly displays 2022-06-01 to 2001-09-01. The [original STAC object](https://storage.googleapis.com/earthengine-stac/catalog/COPERNICUS/COPERNICUS_MARINE_WAV_ANFC_0_083DEG_STATIC.json) agrees. | Retained both raw dates; left the normalized time interval invalid for both time indicators. The record remains in inventory and other valid metadata counts. Did not guess which date is correct. |
| Six null ends | `extent.temporal.interval[0][1]` is null in six records. | Preserve unknown endpoints; do not substitute the capture date. The known start can enter the start count. Omit from closed-overlap counts. |
| Future endpoints | Some descriptions include forecasts, projections or administrative endpoints. | Preserve supplied end dates as metadata; plot only through the snapshot year. No environmental observation is inferred. |
| Overlapping topics and broad geography | Tags can be attached to more than one topic. A global box or regional envelope is broader than observed pixels. | Unique IDs per indicator; keep topic denominators explicit. Compare test points without assuming national coverage. |

الفترة المعكوسة من 2022-06-01 إلى 2001-09-01 مثبتة في صفحة جوجل وملف STAC. السجل محفوظ دون تعديل، لكن لا يدخل في حساب السلاسل. لم تُملأ النهايات غير المدرجة، ولم تُستخدم توقعات واردة في بيانات وصفية بوصفها قياسات.

## Independent audit | التحقق المستقل

`verify_numbers.py` reads the saved raw STAC documents, uses SQLite JSON queries and recomputes the figures independently of the application. `browser_test.py` opens the actual local HTML in Chrome in offline mode and captures displayed text. Reconciliation compared all **152 analysis values in each language**, plus four overview counts, 15 point-table counts, 54 annual series counts and both default simulations. All matched. Percentage display tolerance: 0.005 units for rounding to two decimals; integer figures match exactly.

| Example | Browser result in both languages |
| --- | ---: |
| 2026 snapshot, unique collection IDs | 1,209 |
| 2026 snapshot, Cairo matches including exact world boxes | 985 |
| 2026 snapshot, Cairo non-world matches | 208 |
| 2026 snapshot, Cairo ready non-world matches | 173 |
| 2026 snapshot, Cairo non-world share of all hits | 21.12% |
| 2026 snapshot, exact world rectangles | 777 |
| 2026 snapshot, ready status | 907 |
| 2026 snapshot, known non-commercial signals | 49 |
| Coverage starts in year 2000 | 202 |
| Weather and climate coverage starts, later decade less earlier decade (2010–2019 minus 2000–2009) | 10 − 46 = −36 |
| Example projection, Cairo 2026 baseline, 12 minutes each | 41.6 hours |
| Reverse review budget at eight hours | 40 complete reviews |
| Minimum one-for-one replacements for 90% readiness from the 2026 snapshot | 182 |

Chrome 159: all six screens and all 152 analysis disclosures in Arabic and English; all implemented filter options, paging, search results and no-match state, both simulation modes and invalid inputs, default-language persistence across reload, and the 320 px and 390 px viewports for all six screens in both languages. Browser observed zero JavaScript errors and zero HTTP(S) or WebSocket requests from the app itself. External reference links were not clicked in the offline run; the key official sources were opened separately. Physical Android, Windows browsers other than Chromium, and Safari were not tested.

The visual review used actual captures in both languages, including narrow layouts, RTL navigation, charts, formulas and license output. It led to a shorter two-row mobile navigation, labeled overview disclosures, a series chart with more room for axes, and fixed number direction for Arabic year ranges. The browser checks were rerun after changes.

أُعيد حساب القيم الـ152 في كل لغة من الملفات الخام ببرنامج مستقل. تطابقت أيضًا 54 قيمة سنوية ونتائج جدول النقاط والمحاكاتين. اختُبرت الشاشات الست وأدوات التحكم واللغة الافتراضية بعد إعادة الفتح، مع 24 حالة عرض ضيق، ودون أخطاء JavaScript أو اتصال من التطبيق. اللقطات حقيقية. لم يُختبر Safari أو جهاز Android فعلي.
