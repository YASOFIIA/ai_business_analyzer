from typing import Dict
from textwrap import dedent
from api.schemas import AnalyzeRequest
from pathlib import Path

#BASE PROMPTS
_keywords_prompt = dedent("""\
Завдання: На основі поданого нижче детального опису тематики сформуй структурований перелік ключових слів та фраз англійською мовою. Перелік має бути логічно згрупованим за категоріями (наприклад, технології, методи, інструменти, застосування, переваги тощо).
Інструкції:
Вибери лише релевантні, вузькоспеціалізовані та специфічні ключові слова англійською мовою.
Уникай загальних і абстрактних термінів.
Використовуй фахову термінологію, відповідну тематиці.
Дай від 20 до 40 ключових слів.
Організуй ключові слова в чіткі категорії.
Формат відповіді:
Категорія 1 (назва категорії):
keyword 1,
keyword 2,
keyword 3.
Категорія 2 (назва категорії):
keyword 1,
keyword 2,
keyword 3.
...
Опис тематики: [Тут вставте свій детальний опис тематики]""")
_competitor_classification_prompt = dedent("""\
URL конкурента (ввести тут): [ВСТАВТЕ СЮДИ ПОСИЛАННЯ НА САЙТ КОНКУРЕНТА]
Опис майбутнього сайту (опціонально, якщо є): [Опишіть коротко сферу діяльності, продукт або ціль сайту, якщо хочете дати більше контексту]

Проаналізуй наведений сайт (URL) і класифікуй його за типом конкурента у загальному бізнес-контексті, навіть якщо сайт, для якого проводиться аналіз, ще не існує.
Заповни такі три поля таблиці:
1. Тип конкурента:
Обери один із варіантів:
Прямий — сайт пропонує конкретні товари або послуги для тієї ж цільової аудиторії.
Непрямий — вирішує ту саму потребу, але іншим способом або частково.
Інформаційний — сайт не продає напряму, а надає інформацію (блоги, ЗМІ, статті, огляди).
Агрегатор — платформа або сервіс, який збирає пропозиції з різних джерел (доставка, маркетплейс, каталог).
Мультипродуктовий сайт — сайт з широким асортиментом, де потрібна тема — лише невелика частина.
2. Короткий опис:
Стисле резюме (1–2 речення), що описує, що пропонує сайт: його тип, формат, і основну функцію.
3. Коментар:
Дай коротку оцінку з точки зору корисності для подальшого конкурентного аналізу.
Вкажи сильні сторони (наприклад: UX, контент, навігація, бренд), слабкі місця або потенційну загрозу.
""")
_analyze_menu_prompt = dedent("""\
Проаналізуй структуру головного (верхнього) меню навігації на сайті за таким посиланням:
[ВСТАВ URL САЙТУ]
Виконай наступне:
1. Зібрій усі основні розділи головного меню (верхній рівень)
– Це пункти, які користувач бачить одразу на панелі меню (без кліків).
– Наприклад: "Про нас", "Послуги", "Магазин", "Контакти", "Блог".
2. Для кожного розділу визнач наявність підменю (другий і третій рівень)
– Якщо розділ має випадаюче меню — вкажи всі підрозділи, які відкриваються при наведенні.
– Якщо підрозділи мають ще нижчий рівень (вкладені категорії) — вкажи їх також.
– Якщо розділ не має підменю — просто відзнач “без підменю”.
3. Оціни логіку структури меню:
– На основі назви та змісту пунктів — як згруповані розділи?
– Це групування за типом контенту, послугами, тематиками, аудиторією чи ще якось інакше?
– Чи всі ключові напрямки сайту представлені в меню, чи є щось “заховане” або надлишкове?
4. Оціни зручність меню:
– Чи логічне розташування пунктів?
– Чи легко зрозуміти, куди натискати для доступу до певної інформації?
– Чи не надто довгий список пунктів? Чи немає дублювання?
Формат виводу:
Вивід подай як вкладений список, що показує структуру меню:
– [Назва розділу 1]
  – [Назва підрозділу 1.1]
  – [Назва підрозділу 1.2]
    – [Третій рівень, якщо є]
– [Назва розділу 2]
  – [Підрозділ 2.1]
Наприкінці додай короткий аналітичний коментар (1–2 речення), де оціни:
– Чи меню логічно побудоване
– Чи зручне для користувача
– Чи повністю відображає зміст сайту (чи щось відсутнє або зайве)
""")
_analyze_page_templates_prompt = dedent("""\
	Перейди за посиланням:
[ВСТАВ URL САЙТУ]
Проаналізуй, які основні типи сторінок використані на сайті.
Визнач їх наявність, призначення, та коротко опиши особливості реалізації кожного типу.

 Завдання:
1. Визнач наявність наступних типових сторінок:
Перевір, чи є на сайті такі розділи та шаблони:
Каталог — сторінки з переліком товарів або послуг, з фільтрами, сортуванням тощо
Сторінки окремих товарів / послуг — з детальним описом, цінами, характеристиками
Блог / новини / статті — інформаційні матеріали
Landing pages — односторінкові промо-рішення з яскравими CTA
Про компанію / Про нас
Контакти / форма зворотного зв’язку / Google-карта
FAQ / Часті питання
Відгуки / кейси / портфоліо
404 / Технічні сторінки (за бажанням)
2. Для кожного шаблону вкажи:
Чи він присутній на сайті
Де приблизно він знаходиться (у якому меню/розділі)
Основні функції та особливості реалізації (наприклад: фільтри, CTA, форма, інтерактивність)

🧾 Формат виводу:
Виведи у вигляді списку з коротким описом кожного шаблону:
– Каталог: є — представлений категоріями товарів з фільтрами за ціною та брендом  
– Сторінки послуг: є — окрема сторінка на кожну послугу з детальним описом і CTA  
– Блог: відсутній  
– Landing pages: є — використовується для акцій, із великими банерами і кнопками  
– Контакти: є — форма, телефон, мапа Google, соцмережі  
– FAQ: є — блок з розкривними питаннями під описом послуги

📌 Коментар (1–2 речення):
Узагальни: чи повний набір шаблонів для користувача, чи щось критично відсутнє (наприклад, немає блогу, хоча сайт інформаційний), чи добре структуровані ці сторінки, чи зрозуміло, як до них дістатися з головного меню.

🧠 Мета для ШІ:
Визначити, з яких шаблонів фактично складається сайт, що він реально показує користувачу, і як це організовано — для подальшого проектування власного сайту з найкращими практиками.

""")
_analyze_cta_prompt = dedent("""\
Перейди за сайтом:
[ВСТАВ URL САЙТУ]
Проаналізуй, як реалізовані елементи заклику до дії (CTA) — кнопки, блоки, форми, банери, які спонукають користувача до певної дії (купити, зв’язатися, підписатися тощо).

🔍 Завдання:
1. Визнач основні CTA, які використовуються на сайті
Які саме дії пропонуються користувачу (наприклад: “Купити зараз”, “Залишити заявку”, “Записатися”, “Скачати”, “Підписатися”)?
Які фрази використані як текст CTA? Чи вони мотивують до дії?
2. Опиши розташування CTA на сторінках
Чи є CTA у верхній частині сторінки (Hero)?
Чи повторюються CTA всередині контенту, внизу сторінки, у бокових панелях (sidebar) або у спливаючих вікнах?
Чи є фіксовані кнопки (sticky CTA, що завжди видно при прокрутці)?
Чи CTA видимі на мобільній версії сайту?
3. Оціни візуальне оформлення CTA
Чи помітні кнопки CTA? Який у них колір, розмір, контрастність?
Чи використовуються іконки, анімація, підсвічування або hover-ефекти?
Чи виглядають вони інтерактивними та сучасними?
4. Визнач ефективність CTA
Чи легко зрозуміти, що відбудеться після натискання?
Чи CTA відповідає контексту сторінки (наприклад, “Отримати консультацію” на сторінці послуги)?
Чи не занадто їх багато? Чи не конфліктують між собою?

🧾 Формат виводу:
Подай відповідь у вигляді структурованого списку:

– Основні CTA: “Замовити зараз”, “Залишити заявку”, “Зв’язатися з нами”
– Розташування: в hero-блоці, в середині сторінки, внизу, у спливаючому вікні
– Дизайн: великі помітні кнопки, яскраві кольори, hover-ефекти
– Мобільна версія: кнопки зручні для натискання, CTA дублюються у верхній частині
– Коментар: CTA логічно вписані, видно одразу, закликають до дії без перевантаження

 Коментар (1–2 речення):
Зроби висновок: CTA на цьому сайті ефективні чи потребують покращення? Які елементи варті наслідування, а що варто уникати?

Мета для ШІ:
Допомогти виявити найкращі (або неефективні) практики розміщення й оформлення закликів до дії, які впливають на конверсії, і згодом — адаптувати їх у власному дизайні.
""")
_analyze_unique_ux_prompt = dedent("""\
Перейди за сайтом:[ВСТАВ URL САЙТУ]
Проаналізуй сайт і виявив 2–5 унікальних або корисних UX-фіч, які виділяють сайт серед інших або покращують досвід користувача. Зверни увагу на інтерактивні елементи, динамічні компоненти, зручні функції, поведінкові патерни, які не є базовими (тобто, не просто меню чи форма зворотного зв’язку).

Що шукати:
 Потенційні UX-фічі, на які варто звернути увагу:
Sticky header (меню залишається зверху при прокрутці)
Швидкі фільтри чи живе сортування (без перезавантаження)
Sticky-кнопки CTA на мобільному (завжди видимі)
Інтерактивні калькулятори / конфігуратори
Чат-бот / онлайн-помічник (залежно від поведінки користувача)
Інтелектуальний пошук (autocomplete, фільтрація)
Підказки / хінти / гейміфікація (наприклад: “Ви ще не завершили замовлення!”)
Анімація під час скролу / плавна навігація до якорів
Сторінки з логічним прогресом (wizard-сторінки, форма крок за кроком)
Блок “ви дивилися раніше” або рекомендації на основі поведінки
Кнопка “вгору”, що з’являється при скролі
Вбудовані відео / демо у контент

Формат відповіді
Подай список виявлених UX-фіч у форматі:
css
CopyEdit
– Sticky header: головне меню залишається видимим при прокрутці — зручно для навігації  
– Калькулятор вартості: на сторінці послуг є форма, яка миттєво рахує ціну залежно від введених параметрів  
– Онлайн-чат: з’являється після 15 сек на сайті, з автовітанням  
– Анімація блоків при скролі: плавне завантаження елементів підвищує привабливість
 Коментар (1–2 речення):
Зроби висновок: які з цих фіч можуть бути корисними для майбутнього сайту? Чи вони справляють позитивне враження? Які варто запозичити?

Мета для ШІ:
Виявити UX-елементи, які покращують взаємодію з сайтом, утримують користувача, спрощують навігацію або підвищують естетичне / функціональне сприйняття. Ці інсайти мають бути використані при проектуванні інтерфейсу власного сайту.
""")
_analyze_competitor_text = dedent("""\
Проаналізуй текстовий контент сайту конкурента за посиланням:
[ВСТАВ URL САЙТУ]
Виконай наступні дії:
 1. Зчитування та аналіз
– Пройди всі основні публічні сторінки сайту (головна, меню, про компанію, послуги, контактна, FAQ, акції тощо)
– Збери ключові текстові блоки: заголовки, підзаголовки, опис товарів, секції “про нас”, “вигоди”, “як працює”, тощо
– Визнач, у якому стилі написаний контент (формальний, рекламний, дружній, інформативний)
2. Структуризація контенту
– Які розділи найчастіше зустрічаються?
– Які блоки створюють цінність для користувача (наприклад: “переваги”, “як ми працюємо”, “гарантії”)?
– Чи є часто вживані шаблонні фрази?
3. Сформуй рекомендації:
– Який стиль тексту буде найкращим для майбутнього сайту?
– Які блоки варто обов’язково реалізувати?
– Які приклади можна взяти за основу?
Оформи відповідь у цьому форматі:
=== Аналіз текстового контенту: [site.com] ===

Стиль:
– Дружній, з фокусом на користь, звернення на “ви”
– Емоційний акцент: “Справжній смак Італії”

Блоки, що повторюються:
– Hero з коротким УТП
– Про нас / цінності
– Як замовити (3–4 кроки)
– Часті питання

Приклади сильних текстів:
– “Наша піца готується в дров’яній печі — так, як в Неаполі”
– “Замовлення — це просто: обери, натисни, насолоджуйся!”

Рекомендується:
– Створити короткі, чіткі блоки з вигодами
– Використовувати звернення на “ви”
– Додати блок FAQ і “Як ми працюємо”
""")
_analyze_competitor_visual = dedent("""\
Перейди на сайт конкурента:
[ВСТАВ URL САЙТУ]
І проаналізуй візуальний контент (зображення, банери, медіа, стилі подачі).

1. Що проаналізувати:
Типи візуального контенту (фото страв, інтер’єру, людей, процесу, відео тощо)
Розміщення зображень на сторінках (геро-блок, картки, підвал)
Чи використано банери з CTA
Чи є відео? Анімації? Галереї?
Стиль: світлий / темний, мінімалістичний / емоційний

2. Що виділити:
Що найбільше привертає увагу?
Чи професійні фото?
Чи зображення підкреслюють бренд / атмосферу?
Приклади, які можна адаптувати

Оформи результат так:

=== Аналіз візуального контенту: [site.com] ===

Типи медіа:
– Фото продуктів на світлому фоні
– Банери з CTA (“Замов зараз”)
– Галерея інтер’єру

Стиль:
– Мінімалістичний, фокус на піцу
– Основні кольори: білий, червоний, темно-сірий
– Lifestyle-фото: піца в руках, на тлі вулиці

 Приклади якісних рішень:
– Великий банер з кнопкою “Order now”
– Галерея з hover-ефектами

Рекомендується:
– Серія уніфікованих фото страв
– Банери з сильними CTA
– Галерея “за лаштунками”: як ми готуємо
""")
#залежний промпт 4.1
_recommendation_menu_prompt = dedent("""\
У тебе є текстовий файл, що містить аналіз структури головного меню з декількох сайтів конкурентів.
Формат: секції по кожному сайту з переліком розділів, рівнів меню, логікою згрупованості та коротким коментарем.
Завдання:
Прочитай увесь файл
Визнач найбільш поширену структуру меню
Вияви найзручніші та найкраще реалізовані приклади
Сформуй перелік рекомендацій щодо структури головного меню для майбутнього сайту:
– Скільки пунктів
– Чи потрібні підменю
– Як логічно згрупувати розділи
– Чи варто використовувати sticky-меню
📄 Оформи результат у вигляді списку з підзаголовками:
=== Рекомендована структура головного меню ===  
Кількість розділів  
Підменю: так / ні  
Приклади зручних реалізацій  
Що запозичити на власний сайт  
""")
#залежний промпт 4.2
_recommendation_page_templates_prompt = dedent("""\
Ти маєш текстовий файл, у якому зібрано інформацію про типові сторінки, які використовуються на сайтах конкурентів: каталог, сторінки товарів, блог, FAQ, контакти тощо.
Завдання:
Прочитай усі дані з файла
Визнач, які типи сторінок присутні в більшості сайтів
Виявляй унікальні шаблони, які використовуються лише окремими сайтами, але дають користь
Сформуй рекомендований набір сторінок для нового сайту:
– Мінімальний базовий набір
– Додаткові сторінки для покращення UX / SEO
– Приклади сторінок, які справляють враження
📄 Оформи результат у такому форматі:
=== Рекомендовані типи сторінок ===  
 Обов’язково: ...  
Додатково бажано: ...  
Варто додати, якщо є ресурс: ..
""")
#залежний промпт 4.3
_recommendation_cta_prompt = dedent("""\
Ти маєш текстовий файл, де зібрані дані по закликах до дії (CTA) на сайтах конкурентів:
фрази, розташування, дизайн, мобільна версія, приклади.
Завдання:
Прочитай усі записи
Знайди найпоширеніші формулювання CTA
Визнач, де найчастіше розташовані CTA на сторінках
Виявляй найкраще реалізовані приклади (що зроблено особливо вдало)
Сформуй рекомендації для розміщення та стилістики CTA на майбутньому сайті

 Оформи результат у вигляді списку:
=== Рекомендації щодо CTA ===  
Найкращі фрази  
Оптимальні місця розміщення  
Стиль і контраст  
Приклади сайтів  
Що реалізувати на власному сайті  
""")
#залежний промпт 4.4
_recommendation_unique_ux_prompt = dedent("""\
У тебе є текстовий файл, що містить зібрані унікальні або корисні UX-функції з сайтів конкурентів: sticky-меню, онлайн-чат, калькулятори, фільтри, інтерактиви тощо.
Завдання:
Проаналізуй усі UX-фічі, згадані у файлі
Розділи їх на:
– Найпоширеніші (тренд або must-have)
– Унікальні (зустрічаються рідко, але дуже ефективні)
Поясни, як вони покращують взаємодію з сайтом
Сформулюй рекомендації щодо того, які UX-фічі реалізувати на власному сайті, і чому
📄 Оформи відповідь у форматі:
=== Рекомендовані UX-функції ===  
Мінімум для зручності: ...  
Унікальні фішки, які варто запозичити: ...  
Приклади з конкурентів: ...  
Що впровадити у себе: ...  
""")
#залежний промпт 4.5
_recommendation_competitor_text_prompt = dedent("""\
У тебе є текстовий файл з результатами аналізу текстового контенту на сайтах конкурентів. Кожна секція містить назву сайту, стиль тексту, ключові блоки, приклади вдалих фраз і висновки.
Твоє завдання:
Проаналізуй усі записи у файлі
Визнач:
– Який стиль переважає (тональність, звернення, акценти)
– Які текстові блоки зустрічаються найчастіше
– Які формати заголовків / підзаголовків використовуються
Виділи 2–3 приклади найкращого текстового оформлення
Сформуй рекомендації для текстового наповнення сайту:
– Стиль і тон
– Структура контенту
– Формат подачі (вигоди, етапи, блоки, FAQ тощо)
– Приклади сильних фраз, які можна адаптувати
Оформи результат так:
=== Агреговані рекомендації: Текстовий контент ===

Стиль:
– Дружній, з орієнтацією на користувача
– Активні заклики, звернення на “ви”
– Часте використання емоцій і обіцянок (“справжній смак”, “тільки сьогодні”)

Найпоширеніші блоки:
– Hero з унікальною пропозицією
– “Чому ми” (3–5 переваг)
– “Як ми працюємо” (етапи)
– Відгуки, FAQ, CTA

Найкращі приклади:
– site3.com: “Справжня піца — з дров’яної печі, а не з мікрохвильовки”
– site7.com: “Ми не продаємо піцу — ми готуємо історії зі смаком”

Рекомендується:
– Ввести блок “Наші переваги” в форматі іконок + короткий опис
– Написати тексти в тоні “люди для людей”
– Додати секцію FAQ з найбільш частими запитаннями
""")
#залежний промпт 4.6
_recommendation_competitor_visual_prompt = dedent("""\
У тебе є текстовий файл з результатами аналізу візуального контенту конкурентів.
Кожна секція містить типи медіа, стиль, приклади рішень, що працюють, та поради.
Твоє завдання:
Проаналізуй усі записи
Визнач:
– Які типи візуального контенту використовуються найчастіше (фото, банери, відео...)
– Який візуальний стиль переважає (світлий / темний, атмосферний / мінімалістичний...)
– Які рішення справляють найкраще враження
Сформуй рекомендації для візуального оформлення сайту:
– Які типи візуалу використовувати
– Який стиль витримати
– Що додати (банери, галереї, відео, фото процесу тощо)
Оформи результат так:
objectivec
CopyEdit
=== Агреговані рекомендації: Візуальний контент ===

Найпоширеніші типи медіа:
– Фото страв на нейтральному фоні
– Банери з CTA (“Order now”)
– Фото процесу (за лаштунками)
– Галереї або слайдери

 Стиль:
– Мінімалізм + акцент на продукт
– Світлі фони або контрастні банери
– Lifestyle-фото в дії (руки, столи, атмосфера)

Найкращі приклади:
– site5.com: банер “Замов зараз” на темному фоні з крупним планом піци
– site8.com: галерея “як ми готуємо” + відео 30 сек

Рекомендується:
– Зробити фотосесію з однаковим освітленням і стилем
– Додати банер у hero-блок з кнопкою CTA
– Реалізувати галерею процесу (піч, тісто, начинка)
""")

#ANSWERS TXT
def save_analyze_menu_result(results: Dict[str,str]) -> None:

    analysis_text = results.get("analyze_menu", "")

    if analysis_text:
        Path("answer_analyze_menu.txt").write_text(
            results["analyze_menu"],
            encoding='utf-8')
def save_analyze_page_templates_result(results: Dict[str,str]) -> None:

    analysis_text = results.get("analyze_page_templates", "")

    if analysis_text:
        Path("answer_analyze_page_templates.txt").write_text(
            results["analyze_page_templates"],
            encoding='utf-8')
def save_analyze_cta_result(results: Dict[str,str]) -> None:

    analysis_text = results.get("analyze_cta", "")

    if analysis_text:
        Path("answer_analyze_cta.txt").write_text(
            results["analyze_cta"],
            encoding='utf-8'
        )
def save_analyze_unique_ux_result(results: Dict[str, str]) -> None:

    analysis_text = results.get("analyze_unique_ux", "")

    if analysis_text:
        Path("answer_analyze_unique_ux.txt").write_text(
            results["analyze_unique_ux"],
            encoding='utf-8'
        )
def save_analyze_competitor_text_result(results: Dict[str, str]) -> None:

    analysis_text = results.get("analyze_competitor_text", "")

    if analysis_text:
        Path("answer_analyze_competitor_text.txt").write_text(
            results["analyze_competitor_text"],
            encoding='utf-8'
        )
def save_analyze_competitor_visual_result(results: Dict[str, str]) -> None:
    analysis_text = results.get("analyze_competitor_visual", "")

    if analysis_text:
        Path("answer_analyze_competitor_visual.txt").write_text(
            results["analyze_competitor_visual"],
            encoding='utf-8'
        )



#SEND PROMPTS TO GPT
def prompt_keywords(req: AnalyzeRequest, previous_results: dict = None) -> str:
    d = req.domain
    topic_description = dedent(f"""\
business_name: {d.business_name}
product: {d.product}
audience: {d.audience}
keywords: {", ".join(d.keywords or [])}
style: {d.style}
""").strip()
    return _keywords_prompt.replace(
        "[Тут вставте свій детальний опис тематики]",
        topic_description
    )

def prompt_competitor_classification(req: AnalyzeRequest, previous_results: dict = None) -> str:
    url = req.competitor_urls or []
    url_text = ("\n- " + "\n- ".join(str(u) for u in url)) if url else ""
    optional_site_context = (req.site_context_optional or "").strip()

    text = _competitor_classification_prompt.replace(
        "[ВСТАВТЕ СЮДИ ПОСИЛАННЯ НА САЙТ КОНКУРЕНТА]", url_text
    )
    text = text.replace(
        "[Опишіть коротко сферу діяльності, продукт або ціль сайту, якщо хочете дати більше контексту]",
        optional_site_context
    )
    return text

def prompt_analyze_menu(req: AnalyzeRequest, previous_results: dict = None) -> str:
    url = req.competitor_urls or []
    url_text = ("\n- " + "\n- ".join(str(u) for u in url)) if url else ""

    text = _analyze_menu_prompt.replace(
        "[ВСТАВ URL САЙТУ]", url_text
    )
    return text

def prompt_analyze_page_templates(req: AnalyzeRequest, previous_results: dict = None) -> str:
    url = req.competitor_urls or []
    url_text = ("\n- " + "\n- ".join(str(u) for u in url)) if url else ""

    text = _analyze_page_templates_prompt.replace(
        "[ВСТАВ URL САЙТУ]", url_text
    )
    return text

def prompt_analyze_cta(req: AnalyzeRequest, previous_results: dict = None) -> str:
    url = req.competitor_urls or []
    url_text = ("\n- " + "\n- ".join(str(u) for u in url)) if url else ""

    text = _analyze_cta_prompt.replace(
        "[ВСТАВ URL САЙТУ]", url_text
    )
    return text

def prompt_analyze_unique_ux(req: AnalyzeRequest, previous_results: dict = None) -> str:
    url = req.competitor_urls or []
    url_text = ("\n- " + "\n- ".join(str(u) for u in url)) if url else ""

    text = _analyze_unique_ux_prompt.replace(
        "[ВСТАВ URL САЙТУ]", url_text
    )
    return text

def prompt_analyze_competitor_text(req: AnalyzeRequest, previous_results: dict = None) -> str:
    url = req.competitor_urls or []
    url_text = ("\n- " + "\n- ".join(str(u) for u in url)) if url else ""

    text = _analyze_competitor_text.replace(
        "[ВСТАВ URL САЙТУ]", url_text
    )
    return text

def prompt_competitor_visual(req: AnalyzeRequest, previous_results: dict = None) -> str:
    url = req.competitor_urls or []
    url_text = ("\n- " + "\n- ".join(str(u) for u in url)) if url else ""

    text = _analyze_competitor_visual.replace(
        "[ВСТАВ URL САЙТУ]", url_text
    )
    return text

#залежний промпт 4.1
def prompt_recommendation_menu(req: AnalyzeRequest,
                               previous_results: Dict[str, str] = None
                               ) -> str:
    '''
    analysis_text = (previous_results or {}).get("analyze_menu", "")

    if analysis_text:
        Path("answer_analyze_menu.txt").write_text(
            analysis_text,
            encoding='utf-8'
        )
    return _recommendation_menu_prompt
    '''
    analysis_text = (previous_results or {}).get("analyze_menu", "")

    print("\n=== DEBUG recommendation_menu ===")
    print("Отримано analyze_menu:", analysis_text[:200], "..." if len(analysis_text) > 200 else "")

    if analysis_text:
        Path("answer_analyze_menu.txt").write_text(analysis_text, encoding="utf-8")
        print("Збережено у answer_analyze_menu.txt")

    prompt = f"Recommendation based on menu analysis:\n{analysis_text}"
    print("Фінальний PROMPT:\n", prompt[:300], "..." if len(prompt) > 300 else "")
    return prompt
#залежний промпт 4.2
def prompt_recommendation_page_templates(req: AnalyzeRequest,
                                         previous_results: Dict[str,str] = None
                                         ) -> str:
    '''
    analysis_text = (previous_results or {}).get("analyze_page_templates", "")

    if analysis_text:
        Path("answer_analyze_page_templates.txt").write_text(
            analysis_text,
            encoding='utf-8'
        )
    return _recommendation_page_templates_prompt
    '''
    analysis_text = (previous_results or {}).get("analyze_page_templates", "")

    print("\n=== DEBUG recommendation_page_templates ===")
    print("Отримано analyze_page_templates:", analysis_text[:200], "..." if len(analysis_text) > 200 else "")

    if analysis_text:
        Path("answer_analyze_page_templates.txt").write_text(analysis_text, encoding="utf-8")
        print("Збережено у answer_analyze_page_templates.txt")

    prompt = f"Recommendation based on page template analysis:\n{analysis_text}"
    print("Фінальний PROMPT:\n", prompt[:300], "..." if len(prompt) > 300 else "")
    return prompt
#залежний промпт 4.3
def prompt_recommendation_cta(req: AnalyzeRequest,
                                      previous_results: Dict[str, str] = None
                                      ) -> str:
    '''
    analysis_text = (previous_results or {}).get("analyze_cta", "")

    if analysis_text:
        Path("answer_analyze_cta.txt").write_text(
            analysis_text,
            encoding='utf-8'
        )
    return _recommendation_cta_prompt
    '''
    analysis_text = (previous_results or {}).get("analyze_cta", "")

    print("\n=== DEBUG recommendation_cta ===")
    print("Отримано analyze_cta:", analysis_text[:200], "..." if len(analysis_text) > 200 else "")

    if analysis_text:
        Path("answer_analyze_cta.txt").write_text(analysis_text, encoding="utf-8")
        print("Збережено у answer_analyze_cta.txt")

    prompt = f"Recommendation based on CTA analysis:\n{analysis_text}"
    print("Фінальний PROMPT:\n", prompt[:300], "..." if len(prompt) > 300 else "")
    return prompt
#залежний промпт 4.4
def prompt_recommendation_unique_ux(req: AnalyzeRequest,
                                    previous_results: Dict[str, str] = None
                                    ) -> str:
    '''
    analysis_text = (previous_results or {}).get("analyze_unique_ux", "")

    if analysis_text:
        Path("answer_analyze_unique_ux.txt").write_text(
            analysis_text,
            encoding='utf-8'
        )
    return _recommendation_unique_ux_prompt

    '''
    analysis_text = (previous_results or {}).get("analyze_unique_ux", "")

    print("\n=== DEBUG recommendation_unique_ux ===")
    print("Отримано analyze_unique_ux:", analysis_text[:200], "..." if len(analysis_text) > 200 else "")

    if analysis_text:
        Path("answer_analyze_unique_ux.txt").write_text(analysis_text, encoding="utf-8")
        print("Збережено у answer_analyze_unique_ux.txt")

    prompt = f"Recommendation based on UX analysis:\n{analysis_text}"
    print("Фінальний PROMPT:\n", prompt[:300], "..." if len(prompt) > 300 else "")
    return prompt
#залежний промпт 4.5
def prompt_recommendation_competitor_text(req: AnalyzeRequest,
                                          previous_results: Dict[str, str] = None
                                          ) -> str:
    '''
    analysis_text = (previous_results or {}).get("competitor_text", "")

    if analysis_text:
        Path("answer_analyze_competitor_text.txt").write_text(
            analysis_text,
            encoding='utf-8'
        )
    return _recommendation_competitor_text_prompt
    '''
    analysis_text = (previous_results or {}).get("competitor_text", "")

    print("\n=== DEBUG recommendation_competitor_text ===")
    print("Отримано competitor_text:", analysis_text[:200], "..." if len(analysis_text) > 200 else "")

    if analysis_text:
        Path("answer_competitor_text.txt").write_text(analysis_text, encoding="utf-8")
        print("Збережено у answer_competitor_text.txt")

    prompt = f"Recommendation based on competitor text:\n{analysis_text}"
    print("Фінальний PROMPT:\n", prompt[:300], "..." if len(prompt) > 300 else "")
    return prompt
#залежний промпт 4.6
def prompt_recommendation_competitor_visual(req: AnalyzeRequest,
                                            previous_results: Dict[str, str] = None
                                            ) -> str:
    '''
    analysis_text = (previous_results or {}).get("competitor_visual", "")

    if analysis_text:
        Path("answer_analyze_competitor_visual.txt").write_text(
            analysis_text,
            encoding='utf-8'
        )
    return _recommendation_competitor_visual_prompt
    '''
    analysis_text = (previous_results or {}).get("competitor_visual", "")

    print("\n=== DEBUG recommendation_competitor_visual ===")
    print("Отримано competitor_visual:", analysis_text[:200], "..." if len(analysis_text) > 200 else "")

    if analysis_text:
        Path("answer_competitor_visual.txt").write_text(analysis_text, encoding="utf-8")
        print("Збережено у answer_competitor_visual.txt")

    prompt = f"Recommendation based on competitor visuals:\n{analysis_text}"
    print("Фінальний PROMPT:\n", prompt[:300], "..." if len(prompt) > 300 else "")
    return prompt

#SENDING PROMPTS
PROMPT_BUILDERS: Dict[str, Dict] = {
    "keywords": {"format": "text", "exact": True, "builder": prompt_keywords},
    "competitor_classification": {"format": "text", "exact": True, "builder": prompt_competitor_classification},
    "analyze_menu": {"format": "text", "exact": True, "builder": prompt_analyze_menu, "save_as_txt": "answer_analyze_menu.txt" },
    "analyze_page_templates": {"format": "text", "exact": True, "builder": prompt_analyze_page_templates, "save_as_txt": "answer_analyze_page_templates.txt"},
    "analyze_cta": {"format": "text", "exact": True, "builder": prompt_analyze_cta, "save_as_txt": "answer_analyze_cta.txt"},
    "analyze_unique_ux": {"format": "text", "exact":True, "builder": prompt_analyze_unique_ux, "save_as_txt": "answer_analyze_unique_ux.txt"},
    "competitor_text": {"format": "text", "exact": True, "builder": prompt_analyze_competitor_text, "save_as_txt": "answer_analyze_competitor_text.txt"},
    "competitor_visual": {"format": "text", "exact": True, "builder": prompt_competitor_visual, "save_as_txt": "answer_analyze_competitor_visual.txt"},
    "recommendation_menu": {"format":"text", "exact": True, "builder": prompt_recommendation_menu, "depends_on": ["analyze_menu"], "attach_from": ["analyze_menu"]},
    "recommendation_page_templates": {"format":"text", "exact": True, "builder": prompt_recommendation_page_templates, "depends_on": ["analyze_page_templates"], "attach_from": ["analyze_page_templates"]},
    "recommendation_cta": {"format": "text", "exact": True, "builder": prompt_recommendation_cta, "depends_on": ["analyze_cta"], "attach_from": ["analyze_cta"]},
    "recommendation_unique_ux": {"format": "text", "exact": True, "builder": prompt_recommendation_unique_ux, "depends_on": ["analyze_unique_ux"], "attach_from": ["analyze_unique_ux"]},
    "recommendation_competitor_text": {"format": "text", "exact": True, "builder": prompt_recommendation_competitor_text, "depends_on": ["competitor_text"], "attach_from": ["competitor_text"]},
    "recommendation_competitor_visual": {"format": "text", "exact": True, "builder": prompt_recommendation_competitor_visual, "depends_on": ["competitor_visual"], "attach_from": ["competitor_visual"]},
}


