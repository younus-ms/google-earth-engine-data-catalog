# كتالوج بيانات الأرض | Earth Engine Data Atlas

![لقطة من البرنامج / Screenshot](shots/01-overview-ar.png)

**أسئلة يجيبها:** أي المجموعات تغطي مصر؟ وكم منها بترخيص مفتوح؟
**Questions it answers:** Which collections cover Egypt, and how many carry an open licence?


## العربية

### التشغيل
1. نزّل `Earth-Engine-Atlas.html` من Google Drive. المعاينة داخل Drive ليست طريقة تشغيل التطبيق.
2. افتح الملف بنقرتين في متصفح حديث. لا يلزم اتصال أو حساب أو تثبيت. روابط المراجع فقط تفتح مواقع عند النقر عليها صراحة.
3. العربية هي لغة البداية. زر `English` يغيّر لغة الجلسة. لتغيير اللغة الافتراضية مستقبلًا، افتح **المصادر والمنهج ← اللغة الافتراضية على هذا الجهاز**؛ يتطلب الحفظ سماح المتصفح بالتخزين المحلي لملف HTML.

ابدأ بـ **استكشف مصر والجوار**. يعرض هذا المسار مقارنة نقاط تمثيلية ثم مجموعات مرشحة يمكنك البحث فيها بالاسم أو المعرّف. افتح سجلًا لتجد حالة المصدر، الفترات، أسماء الحزم، معرّف الترخيص ونصه الأصلي. بقية الشاشات: نظرة عامة، السلاسل، المحاكاة، التحليلات المرقمة، والمصادر والمنهج. لكل تحليل معادلة بمدخلاتها الفعلية وافتراض وخلاصة.

### ماذا تقيس الأرقام؟
- المصدر: [جذر Google Earth Engine STAC الرسمي](https://storage.googleapis.com/earthengine-stac/catalog/catalog.json)، الإصدار `1.0.0`، التقط في 26 ديسمبر 2026، 18:51 UTC. 135 فرعًا و1,209 سجلات مجموعة فريدة؛ لا تنزيلات فاشلة.
- 152 تحليلًا عن كتالوج البيانات: السجلات والموضوعات وحالات الإيقاف وبدايات التغطية والحزم وحقوق الاستخدام. **لا توجد قياسات وطنية**. مصر أولًا باستخدام نقطة القاهرة؛ تطابق صندوق البيانات الوصفية لا يؤكد تغطية مصر أو وجود مشاهد عند النقطة.
- لا تُقدّر القيم المفقودة. النهايات الست غير المدرجة تظل مفتوحة. استُبعدت فترة `COPERNICUS/MARINE/WAV/ANFC_0_083DEG_STATIC` المعكوسة من السلاسل الزمنية، مع الحفاظ على السجل الخام.
- المحاكاة أدوات تخطيط: وقت مراجعة القائمة، أو عدد البدائل المطلوبة لهدف الجاهزية. لا تقدّم توقعات عن الأرض أو تؤكد وجود بدائل.
- المصدر البرمجي للكتالوج من جوجل تحت `Apache License, Version 2.0`. لا يوجد ترخيص موحد للمجموعات. راجع شروط المزود في السجل؛ الاستخدام التجاري على المنصة لا يعفيك من قيود أي مجموعة. غياب إشارة آلية ليس إذنًا تجاريًا.

### الملفات والتحقق
`Earth-Engine-Source.zip` يحوي الشيفرة الكاملة، الملفات الخام وبيان التنزيل، واختبارات إعادة البناء والتحقق. يشرح `CODE-GUIDE.md` أجزاء الشيفرة وطريقة تعديلها. يسجل `LOG.md` التحقق وفجوات المصدر. يحتوي `screenshots` على لقطات حقيقية من Chrome.

## English

### Run the app
1. Download `Earth-Engine-Atlas.html` from Google Drive. Drive preview is not the application runtime.
2. Double-click it and open it in a modern browser. No internet connection, account or installation is required. Only reference links you explicitly follow open a website.
3. Arabic is the initial language. The header button changes the current session. To pick a default for future opens, go to **Sources and method → Default language on this device**. The browser must allow local storage for the HTML file.

Start at **Explore Egypt and neighbors**. Compare point-screening results and browse candidate collections by title or asset ID. Open a record for status, dates, band names, exact license identifier and original terms. The other screens are Overview, Series, Simulation, Numbered analyses, and Sources and method. Each analysis shows the actual inputs, the formula, the assumption and the conclusion.

### What the numbers mean
- Source: the [official Google Earth Engine STAC root](https://storage.googleapis.com/earthengine-stac/catalog/catalog.json), version `1.0.0`, captured December 26, 2026, 18:51 UTC. The crawl returned 135 branches and 1,209 unique collection records, with no failed downloads.
- The 152 analyses describe catalog records: topics, status, coverage dates, listed bands and rights. **These are not national measurements.** Egypt leads the point comparison using Cairo; a metadata-box match does not prove coverage of Egypt or the presence of imagery at the point.
- Missing data is not estimated. Six unlisted endpoints remain open. The reversed interval for `COPERNICUS/MARINE/WAV/ANFC_0_083DEG_STATIC` is excluded from temporal series while the raw record is retained.
- Simulations are planning tools: shortlist review time or the replacements needed for a readiness target. They are not Earth forecasts or claims that replacement datasets exist.
- Google’s catalog source repository uses `Apache License, Version 2.0`. There is no blanket license for the underlying collections. Read each provider’s exact terms. Access to the commercial platform does not remove dataset restrictions; no automated flag is not commercial permission.

### Package and validation
`Earth-Engine-Source.zip` contains the full source, raw downloads, download manifest, and rebuild and verification scripts. `CODE-GUIDE.md` explains the source. `LOG.md` records checks and gaps. The `screenshots` folder contains actual Chrome output.

## لينكس / Linux

```bash
bash run.sh
```

البيانات غير مضمّنة هنا، فالسكربت يتأكد من بايثون ويترجم سكربتات البناء ويطبع أمر البناء `python3 build.py` بعد تنزيل البيانات من المصدر.

```bash
bash run.sh
```

The data is not included, so the script checks python3, compiles the build scripts and prints the build command `python3 build.py` to run after fetching the data from the source.
