"""Собирает страницы услуг: ceny, kak-prohodit-konsultaciya, psiholog-pri-trevoge, psiholog-pri-panike, vygoranie,
kpt-psiholog-onlayn, dpdg-emdr, psiholog-po-otnosheniyam, obrazovanie.

Тексты страниц правятся здесь, затем: python3 tools/build-landings.py
Общие шапка, меню, подвал и форма заявки — в функциях page() и lead_section().
"""
import json, html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://pozitiv-psychology.ru/'

PHOTOS = {  # файл: (ширина, высота)
    'kamila-32.webp': (603, 800), 'kamila-19.webp': (800, 582), 'kamila-18.webp': (880, 1038), 'kamila-27.webp': (800, 570), 'kamila-39.webp': (852, 864), 'kamila-6.webp': (800, 544), 'psikholog-face-03.jpg': (800, 992),
}


def faq_html(items):
    out = []
    for q, a in items:
        out.append(f'''            <div class="faq-item">
                <button class="faq-question">
                    <span>{q}</span>
                    <span class="faq-icon">+</span>
                </button>
                <div class="faq-answer">
                    <p>{a}</p>
                </div>
            </div>''')
    return '\n'.join(out)


def strip_tags(s):
    import re
    return html.unescape(re.sub(r'<[^>]+>', '', s))


def faq_ld(items):
    return {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': strip_tags(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(a)}} for q, a in items]}


OLD_HINT = 'Напишите в одну строку, что беспокоит.'
ADS_HINT = 'Оставьте имя, контакт и коротко укажите тему встречи.'
AFTER_SEND = 'После отправки я напишу вам в течение суток и предложу время для встречи по видеосвязи. Платить заранее не нужно.'
SAFETY = 'Если подавленность сильная и долгая или появляются мысли о том, что жить не хочется, пожалуйста, обратитесь к врачу. Если совсем тяжело прямо сейчас — позвоните по номеру 112 или в телефон доверия вашего города.'


def lead_section(source, hint, ph=None, ads=False, note=None, adult=None, formats=False):
    if ads:
        if not formats:
            hint = ADS_HINT
        msg_label = 'Что вас беспокоит (можно одним словом)'
        msg_ph = ph or 'Например: хочу разобраться, что со мной происходит'
        after = f'\n                <p class="lead-after">{AFTER_SEND}</p>'
    else:
        msg_label = 'С каким вопросом хотите прийти (можно одним словом)'
        msg_ph = 'Можно без подробностей'
        after = ''
    format_field = """
                <label class="lead-field">
                    <span>Формат консультации</span>
                    <select name="meeting" class="meeting-choice">
                        <option value="">Пока выбираю</option>
                        <option value="solo">Индивидуально</option>
                        <option value="pair">Вдвоём</option>
                    </select>
                </label>""" if formats else ''
    return f'''    <section class="lead-section" id="zapis">
        <div class="lead-card lead-card-top">
            <div class="lead-intro">
                <div class="section-title">{'Записаться на знакомство' if formats else 'Записаться на встречу'}</div>
                <p class="lead-hint">{hint}</p>
                <p class="lead-note">{note or 'Знакомство — 20 минут: расскажете, с чем пришли, а я объясню, как проходит работа. Дальше сессии платные. Отвечу сама в течение суток, а встретиться, как правило, можно в течение 2–3 дней.'}</p>
            </div>

            <div class="lead-alt lead-alt-top">
                <span>Проще написать? Напишите — отвечу сама</span>
                <div class="lead-alt-buttons">
                    <a href="https://wa.me/79099030000" target="_blank" rel="noopener noreferrer" class="lead-alt-btn lead-alt-wa">WhatsApp</a>
                    <a href="https://t.me/Kamila_Zolotova" target="_blank" rel="noopener noreferrer" class="lead-alt-btn">Telegram</a>
                    <a href="tel:+79099030000" class="lead-alt-btn">Позвонить</a>
                </div>
                <a class="lead-alt-bot" href="https://t.me/Psyholog_Zolotova_bot?start=site" target="_blank" rel="noopener noreferrer">или записаться через бота</a>
            </div>

            <p class="lead-fallback">Если форма не открывается, <a href="https://t.me/Kamila_Zolotova">напишите в Telegram</a> или <a href="tel:+79099030000">позвоните</a>.</p>
            <form class="lead-form" method="post" style="display:none" data-lead-form="{html.escape(source)}">{format_field}
                <label class="lead-field">
                    <span>Как к вам обращаться</span>
                    <input type="text" name="name" autocomplete="name" placeholder="Имя" required>
                </label>
                <label class="lead-field">
                    <span>Как с вами связаться</span>
                    <input type="text" name="contact" autocomplete="on" placeholder="Телефон, @username или e-mail" required>
                </label>
                <label class="lead-field">
                    <span>{msg_label}</span>
                    <input type="text" name="message" required maxlength="300" placeholder="{html.escape(msg_ph)}">
                </label>
                <input type="text" name="website" class="lead-trap" tabindex="-1" autocomplete="off" aria-hidden="true">
                <p class="lead-error" role="alert" hidden></p>
                <label class="lead-agree"><input type="checkbox" name="adult" required> <span>{adult or 'Мне есть 18 лет, и я понимаю, что после знакомства сессии платные'}</span></label>
                <label class="lead-agree"><input type="checkbox" name="agree" required> <span>Даю <a href="soglasie.html" target="_blank">согласие на обработку персональных данных</a> и принимаю <a href="privacy.html" target="_blank">политику конфиденциальности</a></span></label>
                <button disabled type="submit" class="lead-submit">Отправить</button>{after}
            </form>
            <div class="lead-success" role="status" hidden>
                <div class="lead-success-icon">✓</div>
                <p><strong>Спасибо, заявка получена!</strong></p>
                <p>Я отвечу вам сама в течение суток.</p>
            </div>
        </div>
    </section>'''


# Блок «Читайте также»: тематические статьи на рекламных страницах (перелинковка).
# Заголовки статей проверены check-medical.py: на рекламных страницах только «чистые».
ARTICLE_TITLES = {
    'priznaki-trevogi': 'Признаки тревоги: как понять, что тревога мешает жить',
    'a-vdrug-sluchitsya-uzhasnoe-pochemu-mozg-risuet-strashnye-stsenarii-430b': 'А вдруг случится ужасное? Почему мозг рисует страшные сценарии',
    'a-vdrug-kak-ostanovit-mysl-kotoraya-prevrashchaet-mukhu-v-slona-8997': '«А вдруг?..»: как остановить мысль, которая превращает муху в слона',
    'on-eto-spetsialno-kogda-my-prinimaem-sluchaynost-za-zloy-umysel-ed33': '«Он это специально»: когда мы принимаем случайность за злой умысел',
    'pochemu-ya-ne-mogu-postroit-blizkie-otnosheniya-strakh-intimnosti-436a': 'Почему я не могу построить близкие отношения: страх интимности',
    'finansovye-konflikty-v-pare': 'Финансовые конфликты в паре: почему это не про деньги',
    'ne-khochu-rabotat': 'Не хочу работать: выгорание или пора менять профессию?',
    'ne-znayu-chego-khochu': 'Я не знаю, чего хочу: почему взрослые теряют себя',
    'kak-prinyat-reshenie': 'Как принять важное решение, если боишься ошибиться',
    'pochemu-ya-boyus-byt-soboy-tsena-odobreniya-i-put-k-svobode-f7f1': 'Почему я боюсь быть собой: цена одобрения и путь к свободе',
    'perfektsionizm-i-trevoga': 'Перфекционизм и тревога: почему «хорошо» никогда не достаточно',
    'kak-perestat-boyatsya-ostatsya-odnoy-mif-o-nepolnotsennosti-afef': 'Как перестать бояться остаться одной: миф о неполноценности',
    'chuvstvo-viny--eto-ne-sovest-kak-otlichit-realnyy-prostupok-ot-navyazannogo-dolga-e69d': 'Чувство вины и совесть: в чём разница и что с этим делать',
    'chuvstvo-viny-tormoz-vashikh-tseley-6009': 'Чувство вины — тормоз ваших целей: почему трудно остановиться',
    'tikhaya-agressiya-kak-podavlennoe-chuvstvo-viny-razrushaet-otnosheniya-s-blizkimi-65f1': 'Тихая агрессия: как подавленная вина разрушает отношения',
    'kak-spravitsya-s-rasstavaniem-psikhologiya-i-strategii-preodoleniya-0920': 'Как справиться с расставанием: психология и стратегии',
}
READ_ALSO = {
    'psiholog-pri-trevoge.html': ['priznaki-trevogi', 'a-vdrug-sluchitsya-uzhasnoe-pochemu-mozg-risuet-strashnye-stsenarii-430b', 'a-vdrug-kak-ostanovit-mysl-kotoraya-prevrashchaet-mukhu-v-slona-8997'],
    'psiholog-po-otnosheniyam.html': ['on-eto-spetsialno-kogda-my-prinimaem-sluchaynost-za-zloy-umysel-ed33', 'pochemu-ya-ne-mogu-postroit-blizkie-otnosheniya-strakh-intimnosti-436a', 'finansovye-konflikty-v-pare'],
    'vygoranie.html': ['ne-khochu-rabotat', 'ne-znayu-chego-khochu', 'kak-prinyat-reshenie'],
    'neuverennost-v-sebe.html': ['pochemu-ya-boyus-byt-soboy-tsena-odobreniya-i-put-k-svobode-f7f1', 'ne-znayu-chego-khochu', 'perfektsionizm-i-trevoga'],
    'odinochestvo.html': ['kak-perestat-boyatsya-ostatsya-odnoy-mif-o-nepolnotsennosti-afef', 'pochemu-ya-ne-mogu-postroit-blizkie-otnosheniya-strakh-intimnosti-436a', 'ne-znayu-chego-khochu'],
    'chuvstvo-viny.html': ['chuvstvo-viny--eto-ne-sovest-kak-otlichit-realnyy-prostupok-ot-navyazannogo-dolga-e69d', 'chuvstvo-viny-tormoz-vashikh-tseley-6009', 'tikhaya-agressiya-kak-podavlennoe-chuvstvo-viny-razrushaet-otnosheniya-s-blizkimi-65f1'],
    'rasstavanie.html': ['kak-spravitsya-s-rasstavaniem-psikhologiya-i-strategii-preodoleniya-0920', 'pochemu-ya-ne-mogu-postroit-blizkie-otnosheniya-strakh-intimnosti-436a', 'on-eto-spetsialno-kogda-my-prinimaem-sluchaynost-za-zloy-umysel-ed33'],
    'psiholog-dlya-muzhchin.html': ['on-eto-spetsialno-kogda-my-prinimaem-sluchaynost-za-zloy-umysel-ed33', 'pochemu-ya-ne-mogu-postroit-blizkie-otnosheniya-strakh-intimnosti-436a', 'kak-spravitsya-s-rasstavaniem-psikhologiya-i-strategii-preodoleniya-0920'],
    'perfektsionizm.html': ['perfektsionizm-i-trevoga', 'chuvstvo-viny-tormoz-vashikh-tseley-6009', 'kak-prinyat-reshenie'],
}


def readmore_section(slug):
    items = READ_ALSO.get(slug)
    if not items:
        return ''
    links = '\n'.join(f'                <li><a href="articles/{k}.html">{html.escape(ARTICLE_TITLES[k])}</a></li>' for k in items)
    return f'''
    <section class="lp-section lp-readmore-section">
        <div class="lp-narrow">
            <h2>Читайте также</h2>
            <ul class="lp-readmore">
{links}
            </ul>
        </div>
    </section>
'''


def page(slug, title, description, hero, body, faq=None, service=None, lead=None, photo=None, preload_photo=False, crumb=('Услуги', 'services.html'), ads=False, lead_kw=None):
    ld = [{'@type': 'WebPage', 'name': title, 'url': SITE + slug, 'description': description,
           'publisher': {'@type': 'Person', 'name': 'Камила Золотова', 'url': SITE}},
          {'@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Главная', 'item': SITE},
              {'@type': 'ListItem', 'position': 2, 'name': crumb[0], 'item': SITE + crumb[1]},
              {'@type': 'ListItem', 'position': 3, 'name': hero['h1'], 'item': SITE + slug}]}]
    if service:
        ld.append(service)
    if faq:
        ld.append(faq_ld(faq))
    ld_json = json.dumps({'@context': 'https://schema.org', '@graph': ld}, ensure_ascii=False, indent=2)

    og_img = SITE + 'images/' + (photo or 'kamila-18.webp')
    preload = f'\n    <link rel="preload" as="image" href="images/{photo}" fetchpriority="high">' if photo and preload_photo else ''
    if photo:
        w, h = PHOTOS[photo]
        photo_html = f'''
            <div class="lp-hero-photo"><img width="{w}" height="{h}" src="images/{photo}" alt="{'Камила Золотова — психолог' if ads else 'Камила Золотова — психолог КПТ и ДПДГ (EMDR)'}" fetchpriority="high"></div>'''
        hero_cls = 'lp-hero lp-hero-ads' if ads else 'lp-hero'
    else:
        photo_html = ''
        hero_cls = 'lp-hero lp-hero-simple'
    price = f'\n                <p class="lp-hero-price">{hero["price"]}</p>' if hero.get('price') else ''
    actions = hero.get('actions') or f'''                <div class="lp-hero-actions">
                    <a href="#zapis" class="btn-primary">{hero.get('cta', 'Записаться на знакомство')}</a>
                    <a href="{hero.get('second_href', 'ceny.html')}" class="btn-secondary">{hero.get('second_text', 'Цены и условия')}</a>
                </div>'''
    relationships = slug == 'psiholog-po-otnosheniyam.html'
    faq_block = ''
    if faq:
        faq_block = f'''
    <section class="lp-section lp-alt" id="voprosy">
        <div class="lp-narrow">
            <h2>{hero.get('faq_title', 'Частые вопросы')}</h2>
        <div class="faq-container">
{faq_html(faq)}
        </div>
        </div>
    </section>
'''
    lead_html = lead_section(*lead, ads=ads, **(lead_kw or {})) if lead else ''
    readmore_html = readmore_section(slug)
    if ads and slug not in ('psiholog-po-otnosheniyam.html', 'psiholog-pri-trevoge.html'):
        # Информация о безопасности: в FAQ и внизу страницы, не в середине
        lead_html += f'''

    <section class="lp-section lp-safety">
        <div class="lp-narrow">
            <p class="lp-note">{SAFETY}</p>
        </div>
    </section>'''

    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="copyright" content="© 2026 Камила Золотова">
    <meta name="author" content="Камила Золотова">
    <title>{html.escape(title)}</title>
    <link rel="icon" type="image/svg+xml" href="images/favicon.svg">
    <meta name="description" content="{html.escape(description)}">
    <meta property="og:title" content="{html.escape(title)}">
    <meta property="og:description" content="{html.escape(description)}">
    <meta property="og:url" content="{SITE}{slug}">
    <meta property="og:image" content="{og_img}">
    <meta property="og:type" content="website">
    <meta property="og:locale" content="ru_RU">
    <link rel="canonical" href="{SITE}{slug}">
    <script type="application/ld+json">
{ld_json}
    </script>{preload}
    <link rel="preload" as="font" type="font/woff2" href="fonts/montserrat-normal-cyrillic.woff2" crossorigin>
    <link rel="stylesheet" href="css/fonts.css?v=2026102510">
    <link rel="stylesheet" href="css/styles.css?v=2026102703">
    <link rel="stylesheet" href="css/services.css">
    <link rel="stylesheet" href="css/lead-form.css?v=20261108">
    <link rel="stylesheet" href="css/landing.css?v={'20261229' if relationships else '20261108'}">
    <link rel="stylesheet" href="css/footer.css">
</head>
<body{' class="lp-ads relationships"' if relationships else ' class="lp-ads"' if ads else ''}>
    <nav>
        <a href="index.html" class="logo">
            <img width="44" height="44" src="images/logo-kz-flat-88.webp" alt="KZ" class="logo-icon-img">
            <span>Камила Золотова</span>
        </a>
        <ul class="nav-links">
            <li><a href="index.html">Главная</a></li>
            <li><a href="about.html">Обо мне</a></li>
            <li><a href="services.html" class="active">Услуги</a></li>
            <li><a href="articles/">Статьи</a></li>
            <li><a href="reviews.html">Отзывы</a></li>
            <li><a href="resources.html">Материалы</a></li>
            <li><a href="contact.html">Контакты</a></li>
        </ul>
        <button class="menu-toggle" id="menuToggle" aria-label="Открыть меню">
            <span></span>
            <span></span>
            <span></span>
        </button>
        <a href="#zapis" class="nav-cta">Записаться</a>
    </nav>

    <header class="{hero_cls}">
        <div class="lp-hero-inner">
            <div class="lp-hero-text">
                <div class="lp-hero-tag">{hero['tag']}</div>
                <h1>{hero['h1']}</h1>
                <p class="lp-hero-lead">{hero['lead']}</p>{price}
{actions}
            </div>{photo_html}
        </div>
    </header>
{body}{faq_block}{readmore_html}
{lead_html}

    <footer>
        <div class="footer-content">
            <div class="footer-main">
                <div class="footer-info">
                    <h4>Камила Золотова<span class="footer-credentials">, магистр психологии</span></h4>
                    <p class="footer-address">Золотова Камила Хамедовна · самозанятая, ИНН 772610218453</p>
                </div>
                <div class="footer-contacts">
                    <p>Тел: <a href="tel:+79099030000">+7 (909) 903-00-00</a></p>
                    <p>Telegram: <a href="https://t.me/Kamila_Zolotova" target="_blank">@Kamila_Zolotova</a></p>
                </div>
            </div>
            <div class="footer-bottom">
                <p class="footer-copy">© 2026 Камила Золотова. Все права защищены.</p>
                <ul class="footer-links">
                    <li><a href="ceny.html">Цены и условия</a></li>
                    <li><a href="privacy.html">Правовая информация</a></li>
                    <li><a href="soglasie.html">Согласие на обработку данных</a></li>
                </ul>
            </div>
        </div>
    </footer>

    <script src="js/nav.js?v=2026102402"></script>
    <script src="js/faq.js"></script>
    <script src="js/lead-form.js?v={'20261229' if relationships else '20261223'}"></script>
    <script src="js/metrika-goals.js?v={'20261229' if relationships else '2026102701'}"></script>
    <script src="js/cookie-consent.js?v={'20261106' if ads else '20261024'}"></script>
</body>
</html>
'''


def section(inner, alt=False, sid=None, narrow=True):
    cls = 'lp-section lp-alt' if alt else 'lp-section'
    idattr = f' id="{sid}"' if sid else ''
    wrap = 'lp-narrow' if narrow else 'lp-container'
    return f'''
    <section class="{cls}"{idattr}>
        <div class="{wrap}">
{inner}
        </div>
    </section>
'''


def cards(items):
    return '            <div class="lp-cards">\n' + '\n'.join(
        f'                <div class="lp-card"><h3>{t}</h3><p>{d}</p></div>' for t, d in items) + '\n            </div>'


def steps(items):
    return '            <ol class="lp-steps">\n' + '\n'.join(
        f'                <li><h3>{t}</h3><p>{d}</p></li>' for t, d in items) + '\n            </ol>'


def terms(items):
    return '            <div class="lp-terms">\n' + '\n'.join(
        f'                <div class="lp-term"><h3>{t}</h3><p>{d}</p></div>' for t, d in items) + '\n            </div>'


def reviews(items):
    out = '\n'.join(f'            <blockquote class="lp-review"><p>"{t}"</p><cite>{who}</cite></blockquote>' for t, who in items)
    return out + '\n            <p><a href="reviews.html" class="lp-more">Все отзывы →</a></p>'


def links(items):
    return '            <div class="lp-links">\n' + '\n'.join(f'                <a href="{h}">{t}</a>' for h, t in items) + '\n            </div>'


def service_ld(name, slug, desc):
    return {'@type': 'Service', 'name': name, 'serviceType': 'Психологическое консультирование', 'description': desc,
            'url': SITE + slug, 'areaServed': 'Россия', 'availableChannel': {'@type': 'ServiceChannel', 'name': 'Онлайн, видеосвязь'},
            'provider': {'@type': 'Person', 'name': 'Камила Золотова', 'jobTitle': 'Психолог, магистр психологии', 'url': SITE + 'about.html'},
            'offers': {'@type': 'Offer', 'price': '5000', 'priceCurrency': 'RUB', 'description': 'Индивидуальная консультация 50 минут; знакомство 20 минут'}}


def who_block():
    return section(f'''            <h2>Кто с вами работает</h2>
{cards([
    ('Магистр психологии', 'Консультирую больше шести лет, работаю онлайн с людьми из разных городов.'),
    ('Образование и документы', 'Диплом магистра, дополнительное обучение, членство в профессиональной ассоциации. <a href="obrazovanie.html">Дипломы и документы</a>'),
])}
{reviews([
    ('Очень чуткая и внимательная, и как я понял — подбирает для каждого клиента индивидуальный набор разных техник и методов, которых в её "арсенале" приличное количество.', 'Иван Савченко, 2GIS'),
    ('В результате сессий получилось шире посмотреть на волнующие вопросы, понять, почему могут происходить те или иные ситуации в жизни, а также задуматься об их причинах.', 'Анна, B17.ru'),
])}''', alt=True, narrow=False)


CTA = '''            <p class="lp-cta"><a href="#zapis" class="btn-primary">Записаться на знакомство</a></p>'''

PRICE_LINE = '<strong>Знакомство 20 минут</strong> · далее 5&nbsp;000&nbsp;₽ за 50&nbsp;минут · онлайн'

pages = {}

# ---------------------------------------------------------------- Цены и условия
ceny_faq = [
    ('Можно прийти на одну консультацию, без абонемента?', 'Да. Абонемент нужен тем, кто планирует регулярную работу: он выгоднее на 2&nbsp;000&nbsp;₽ и включает поддержку между встречами. Но можно приходить и на отдельные консультации по 5&nbsp;000&nbsp;₽.'),
    ('Сколько встреч понадобится?', 'Это зависит от запроса. На первых встречах мы вместе сформулируем цель, и я честно скажу, какой ориентир по срокам вижу. Количество встреч вы всегда решаете сами.'),
    ('Что, если я заболею или что-то случится в день встречи?', 'Предупредите меня, как только сможете. Болезнь и форс-мажор — уважительные причины: встречу перенесём без оплаты.'),
    ('Что входит в поддержку между встречами?', 'В абонементе, если между встречами происходит что-то срочное, можно написать мне в Telegram или Макс — я отвечу в течение 2–3 часов.'),
    ('Сколько стоит консультация для пары?', 'Консультация для пары длится 90 минут и стоит 7&nbsp;800&nbsp;₽. На встрече присутствуют оба партнёра.'),
]
ceny_body = section(f'''            <h2>Форматы и цены</h2>
            <p class="lp-sub">Все встречи проходят онлайн по видеосвязи: Zoom, Telegram, WhatsApp или Яндекс Телемост — как вам удобнее.</p>
            <div class="services-grid">
                <div class="service-card">
                    <h3>Знакомство</h3>
                    <p>Коротко обсудим ваш запрос и поймём, подхожу ли я вам. Ни к чему не обязывает.</p>
                    <div class="service-price">20 минут</div>
                    <ul class="service-features"><li>По видеосвязи</li><li>Дальше сессии платные</li><li>Ответ на заявку — в течение суток</li></ul>
                    <a href="#zapis" class="btn-service">Записаться</a>
                </div>
                <div class="service-card">
                    <h3>Индивидуальная консультация</h3>
                    <p>Работа с тревогой, паникой, выгоранием, отношениями и поиском себя.</p>
                    <div class="service-price">5 000 ₽</div>
                    <ul class="service-features"><li>50 минут</li><li>КПТ и ДПДГ (EMDR)</li><li>Онлайн, из любого города и страны</li></ul>
                    <a href="#zapis" class="btn-service">Записаться</a>
                </div>
                <div class="service-card featured">
                    <h3>Абонемент на 4 встречи</h3>
                    <p>Для регулярной работы. Выгоднее на 2&nbsp;000&nbsp;₽, чем отдельные встречи.</p>
                    <div class="service-price">18 000 ₽</div>
                    <ul class="service-features"><li>4 встречи по 50 минут</li><li>Действует 30 дней</li><li>Срочные вопросы между встречами — в Telegram или Макс, отвечу в течение 2–3 часов</li></ul>
                    <a href="#zapis" class="btn-service">Записаться</a>
                </div>
                <div class="service-card">
                    <h3>Консультация для пары</h3>
                    <p>Помогаю партнёрам услышать друг друга, справляться с конфликтами и принимать решения вместе.</p>
                    <div class="service-price">7 800 ₽</div>
                    <ul class="service-features"><li>90 минут</li><li>Оба партнёра на встрече</li><li>Онлайн</li></ul>
                    <a href="#zapis" class="btn-service">Записаться</a>
                </div>
                <div class="service-card">
                    <h3>Онлайн-группа при тревоге</h3>
                    <p>КПТ-группа для работы с тревогой, стрессом и выгоранием в поддерживающей среде.</p>
                    <div class="service-price">4 500 ₽ <small>за встречу</small></div>
                    <ul class="service-features"><li>150 минут</li><li>До 8 человек</li><li>Zoom</li></ul>
                    <a href="group-therapy-landing.html" class="btn-service">Подробнее о группе</a>
                </div>
                <div class="service-card">
                    <h3>Курсы по финансовой психологии</h3>
                    <p>Групповые программы о деньгах, тревоге за финансы и денежных сценариях.</p>
                    <div class="service-price">от 17 500 ₽</div>
                    <ul class="service-features"><li><a href="denezhny-razryad.html">Интенсив "Денежный разряд"</a> — 17 500 ₽</li><li><a href="denezhnoe-zerkalo.html">Курс "Денежное зеркало"</a> — от 39 000 ₽</li></ul>
                    <a href="denezhnoe-zerkalo.html" class="btn-service">Подробнее о курсах</a>
                </div>
            </div>''', narrow=False)
ceny_body += section(f'''            <h2>Условия</h2>
{terms([
    ('Оплата', 'Переводом на карту, заранее — не позднее чем за сутки до встречи.'),
    ('Отмена и перенос', 'Бесплатно, если предупредить не позднее чем за сутки. При более поздней отмене встреча оплачивается — кроме болезни и форс-мажора.'),
    ('Время встреч', 'По будням с 10:00 до 20:00 по московскому времени. В выходные — по договорённости, если в будни никак не получается.'),
    ('Как быстро можно начать', 'На заявку отвечаю сама в течение суток. Как правило, встретиться можно в течение 2–3 дней.'),
    ('Связь', 'Zoom, Telegram, WhatsApp или Яндекс Телемост. Понадобятся тихое место, где вас не услышат, и стабильный интернет.'),
    ('Перед началом работы', 'Предложу заполнить короткую анкету, чтобы лучше понимать вашу ситуацию.'),
])}
            <p class="lp-note">Как проходят встречи, что нужно подготовить и чем психолог отличается от психиатра — на странице <a href="kak-prohodit-konsultaciya.html">"Как проходит консультация"</a>.</p>''', alt=True)
pages['ceny.html'] = page(
    'ceny.html',
    'Цены на консультации психолога онлайн | Камила Золотова',
    'Стоимость онлайн-консультаций психолога Камилы Золотовой: знакомство 20 минут, консультация 50 минут — 5 000 ₽, абонемент на 4 встречи — 18 000 ₽, консультация для пары — 7 800 ₽. Оплата, отмена и перенос.',
    {'tag': 'Цены и условия', 'h1': 'Цены и условия работы',
     'lead': 'На встречах вы получаете понимание, что с вами происходит, конкретные шаги на неделю и умение справляться в моменте. Онлайн по видеосвязи из любого города и страны. Знакомство 20 минут: познакомимся и решим, подходит ли нам совместная работа.',
     'second_href': 'kak-prohodit-konsultaciya.html', 'second_text': 'Как проходит консультация', 'faq_title': 'Вопросы об оплате и формате'},
    ceny_body, faq=ceny_faq, lead=('Страница "Цены"', 'Оставьте контакт — я напишу и предложу время для знакомства.'),
    service={'@type': 'OfferCatalog', 'name': 'Онлайн-консультации психолога', 'itemListElement': [
        {'@type': 'Offer', 'name': 'Первая встреча 20 минут', 'price': '0', 'priceCurrency': 'RUB'},
        {'@type': 'Offer', 'name': 'Индивидуальная консультация 50 минут', 'price': '5000', 'priceCurrency': 'RUB'},
        {'@type': 'Offer', 'name': 'Абонемент на 4 встречи', 'price': '18000', 'priceCurrency': 'RUB'},
        {'@type': 'Offer', 'name': 'Консультация для пары 90 минут', 'price': '7800', 'priceCurrency': 'RUB'},
        {'@type': 'Offer', 'name': 'Онлайн-группа, одна встреча 150 минут', 'price': '4500', 'priceCurrency': 'RUB'}]})

# ---------------------------------------------------------------- Как проходит консультация
kp_faq = [
    ('Чем психолог отличается от психотерапевта и психиатра?', 'Психиатр и психотерапевт — врачи: они ставят диагнозы и могут назначать лекарства. Психолог не ставит диагнозов и не назначает препаратов. Я помогаю разобраться в переживаниях, мыслях и отношениях и найти новые способы справляться. Если по нашим встречам я увижу, что вам нужна помощь врача, я честно скажу об этом.'),
    ('Сколько нужно встреч?', 'Зависит от запроса. Иногда хватает нескольких встреч, чтобы разобраться в конкретной ситуации, иногда работа длится несколько месяцев. На первых встречах мы сформулируем цели, и я скажу, какой ориентир вижу. Решение о продолжении всегда за вами.'),
    ('Как часто встречаться?', 'Чаще всего — раз в неделю: так между встречами есть время попробовать новое в жизни. Частоту мы обсуждаем вместе.'),
    ('Онлайн — это так же хорошо, как очно?', 'Да, для большинства запросов онлайн-формат работает так же: мы видим и слышим друг друга. А ещё не нужно тратить время на дорогу, и можно заниматься из привычной обстановки. Подробнее — в статье <a href="articles/psikholog-onlayn-vs-oflayn.html">"Психолог онлайн или офлайн"</a>.'),
    ('Я не знаю, с чего начать и как сформулировать запрос', 'Это нормально — многие приходят именно с этим. Достаточно рассказать, что вас беспокоит, своими словами. Сформулировать запрос — часть нашей совместной работы.'),
    ('Можно прийти вдвоём с партнёром?', 'Да. Консультация для пары длится 90 минут и стоит 7&nbsp;800&nbsp;₽.'),
    ('Можно ли писать между встречами?', 'В абонементе на 4 встречи — да: если происходит что-то срочное, напишите мне в Telegram или Макс, я отвечу в течение 2–3 часов.'),
    ('Что такое КПТ и ДПДГ (EMDR)?', 'Это методы, в которых я работаю. КПТ помогает замечать мысли и привычные реакции, которые запускают тревогу, и находить более спокойные и точные. ДПДГ (EMDR) — метод для переживаний, которые "застряли" и до сих пор отзываются сильной реакцией. Подробнее: <a href="articles/kpt-terapiya-chto-eto.html">что такое КПТ</a> и <a href="articles/dpdg-emdr-chto-eto.html">что такое ДПДГ (EMDR)</a>.'),
    ('Что делать, если мне очень плохо прямо сейчас?', 'Консультация психолога — не экстренная помощь. Если вам совсем тяжело или появляются мысли о том, чтобы причинить себе вред, пожалуйста, не оставайтесь с этим одни: позвоните по номеру 112 или в телефон доверия вашего города.'),
]
kp_body = section(f'''            <h2>Шаг за шагом</h2>
{steps([
    ('Заявка', 'Оставьте контакт в форме на сайте или напишите мне в WhatsApp, Telegram или Макс. Я отвечу сама в течение суток.'),
    ('Знакомство — 20 минут', 'По видеосвязи вы коротко рассказываете, с чем пришли, а я — как могу помочь. Решаем, подходим ли мы друг другу. Как правило, встретиться можно в течение 2–3 дней после заявки.'),
    ('Анкета и первые встречи', 'Перед началом работы предложу заполнить короткую анкету. На первых встречах разбираемся в ситуации и вместе формулируем цели — что именно вы хотите изменить.'),
    ('Регулярная работа', 'Встречи по 50 минут, чаще всего раз в неделю. Работаем методами КПТ и ДПДГ (EMDR): разбираем ситуации, пробуем новые способы реагировать, а между встречами вы выполняете небольшие упражнения в обычной жизни.'),
    ('Завершение', 'Подводим итоги и закрепляем инструменты, чтобы вы могли справляться самостоятельно. При необходимости договариваемся о поддерживающих встречах.'),
])}''')
kp_body += section(f'''            <h2>Как подготовиться к встрече</h2>
{cards([
    ('Тихое место', 'Комната, где вас не услышат и не будут отвлекать. Подойдёт и машина на парковке.'),
    ('Связь', 'Стабильный интернет и одно из приложений: Zoom, Telegram, WhatsApp или Яндекс Телемост. Наушники помогут чувствовать себя спокойнее.'),
    ('50 минут для себя', 'Хорошо, если после встречи будет несколько минут, чтобы не бежать сразу по делам.'),
])}
            <div class="lp-text" style="margin-top:2rem">
                <h3>Конфиденциальность</h3>
                <p>Всё, что вы рассказываете на встречах, остаётся между нами — это основа профессиональной этики психолога. Я не передаю сведения о вас третьим лицам. Подробнее — в <a href="privacy.html">политике конфиденциальности</a>.</p>
                <h3>Оплата и перенос</h3>
                <p>Оплата — переводом на карту, не позднее чем за сутки до встречи. Отменить или перенести встречу бесплатно можно, если предупредить не позднее чем за сутки. Все цены и условия — на странице <a href="ceny.html">"Цены и условия"</a>.</p>
            </div>''', alt=True)
pages['kak-prohodit-konsultaciya.html'] = page(
    'kak-prohodit-konsultaciya.html',
    'Как проходит консультация психолога онлайн | Камила Золотова',
    'Как проходит онлайн-консультация психолога: заявка, знакомство 20 минут, первые встречи и регулярная работа. Как подготовиться, конфиденциальность и ответы на частые вопросы.',
    {'tag': 'Как проходит консультация', 'h1': 'Как проходит консультация',
     'lead': 'От заявки до первых изменений — что происходит на встречах, как к ним подготовиться и что важно знать заранее.',
     'price': PRICE_LINE},
    kp_body, faq=kp_faq, lead=('Страница "Как проходит консультация"', 'Оставьте контакт — я напишу и предложу время для знакомства.'))

# ---------------------------------------------------------------- Тревога
tr_faq = [
    ('Тревожиться — это нормально?', 'Да, тревога — естественная реакция, которая помогает готовиться к трудностям. Повод обратиться к психологу — когда она не отпускает неделями, мешает спать, работать, общаться, и вы начинаете подстраивать жизнь под неё.'),
    ('Когда стоит обратиться к врачу?', 'Если тревога сопровождается телесными ощущениями, лучше сначала проконсультироваться с врачом.'),
    ('Сколько встреч понадобится?', 'Зависит от того, как давно и как сильно тревога влияет на жизнь. На первых встречах мы сформулируем цели, и я честно скажу, какой ориентир вижу.'),
    ('Подойдёт ли онлайн-формат?', 'Да. Для работы с тревогой онлайн подходит хорошо: вы занимаетесь из привычной и безопасной обстановки, а упражнения сразу пробуете там, где обычно и тревожитесь.'),
]
tr_body = who_block()
tr_body += section(f'''            <h2>Узнаёте себя?</h2>
            <p class="lp-sub">Если хотя бы пара пунктов про вас — это повод поговорить. Тревога не черта характера: с ней можно научиться справляться.</p>
{cards([
    ('Прокручиваю худшие сценарии', 'Мысли о том, что может случиться плохое, крутятся по кругу и не дают переключиться.'),
    ('Не могу расслабиться', 'Даже в выходные тело напряжено, а голова продолжает "работать".'),
    ('Тревога мешает спать', 'Долго не могу уснуть или просыпаюсь ночью с беспокойными мыслями.'),
    ('Начинаю избегать', 'Откладываю звонки, встречи и поездки — всё, что вызывает тревогу. Мир становится уже.'),
    ('Постоянно жду подвоха', 'Сложно радоваться, когда всё хорошо: кажется, что вот-вот что-то пойдёт не так.'),
    ('Тревожусь из-за мелочей', 'Сообщение без ответа, тон начальника, новость — и весь день уже не мой.'),
])}''', narrow=False)
tr_body += section(f'''            <h2>Как я работаю с тревогой</h2>
            <div class="lp-text">
                <p>Моя работа — не просто "поговорить". Это структурная работа с целями, которые мы формулируем вместе, и с упражнениями, которые вы применяете в обычной жизни.</p>
                <h3>Разобраться, как устроена ваша тревога</h3>
                <p>Мы замечаем, какие мысли и привычные реакции запускают тревогу, и проверяем их на реальность. Учимся снижать напряжение в теле и постепенно возвращаемся к тому, чего тревога заставляла избегать.</p>
                <h3>Если тревога тянется из прошлого</h3>
                <p>Иногда тревога связана с пережитым событием, которое до сих пор отзывается сильной реакцией. Мы бережно разбираем и такие ситуации, в вашем темпе и без подробного пересказа, если вы этого не хотите.</p>
                <h3>Вы остаётесь автором своих решений</h3>
                <p>Я не говорю, как вам жить. Я помогаю увидеть ситуацию ясно и найти способы справляться, которые подходят именно вам.</p>
            </div>
{CTA}''', alt=True)
tr_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: вы рассказываете, что беспокоит, и мы решаем, подходим ли друг другу.'),
    ('Разбираемся и ставим цели', 'На первых встречах выясняем, когда и почему появляется тревога, и формулируем, что вы хотите изменить.'),
    ('Учимся справляться', 'Пробуем способы, которые подходят именно вам, и применяем их между встречами.'),
    ('Подводим итоги', 'Смотрим, что получилось, и собираем свой набор приёмов, на которые можно опираться самостоятельно.'),
])}''')
tr_body += section(f'''            <h2>Отзывы</h2>
{reviews([
    ('Камила — отличный специалист. За 10 сеансов проработали с ней множество моментов касаемо тревожности, целеопределения и ценностей.', 'Илья Балахматов, 2GIS'),
    ('Помогла мне понять и поверить, что любую проблему можно решить. Самое трудное — решить с чего начать и осознать, из-за чего именно весь кавардак. Но и с этим Камила довольно быстро помогла определиться.', 'Иван Савченко, 2GIS'),
])}''', alt=True)
tr_body += section(f'''            <h2>Почитать о тревоге</h2>
{links([
    ('articles/priznaki-trevogi.html', 'Как понять, что тревога мешает жить'),
    ('articles/perfektsionizm-i-trevoga.html', 'Перфекционизм и тревога: почему "хорошо" никогда не достаточно'),
    ('articles/uprazhneniya-dlya-rasslableniya-i-snyatie-myshechnyx-blokov.html', 'Упражнения для расслабления и снятия мышечных блоков'),
])}''')
pages['psiholog-pri-trevoge.html'] = page(
    'psiholog-pri-trevoge.html',
    'Психолог при тревоге онлайн | Камила Золотова',
    'Психолог при тревоге онлайн: разбираемся, когда мысли крутятся по кругу, тело не расслабляется, а жизнь подстраивается под тревогу. Знакомство 20 минут, консультация 5 000 ₽.',
    {'tag': 'Психолог при тревоге · онлайн · для взрослых', 'h1': 'Спокойный сон без тревоги: психолог онлайн',
     'lead': 'На встречах мы добиваемся, чтобы вы лучше спали, быстрее выходили из тревожных мыслей, расслаблялись и возвращались к делам, которые откладывали. Разберём, что запускает тревогу, и составим шаги на ближайшую неделю.',
     'price': PRICE_LINE},
    tr_body, faq=tr_faq, photo='kamila-32.webp', preload_photo=True, ads=True,
    lead=('Страница "Тревога"', OLD_HINT, 'Например: тревога по вечерам'),
    service=service_ld('Психолог при тревоге онлайн', 'psiholog-pri-trevoge.html', 'Онлайн-консультации психолога при тревоге.'))

# ---------------------------------------------------------------- Паника
pa_faq = [
    ('Нужно ли идти к врачу?', 'Если паника появилась впервые или изменилась, сначала стоит обратиться к врачу, чтобы исключить телесные причины. Когда врач подтвердил, что со здоровьем всё в порядке, а страх остаётся, — работа с психологом помогает разорвать круг паники.'),
    ('Психолог назначает лекарства?', 'Нет. Вопрос о лекарствах решает только врач. Я работаю с мыслями, реакциями и поведением, которые поддерживают состояние паники. Работа с психологом хорошо совмещается с помощью врача.'),
    ('Что делать при панике прямо сейчас?', 'Несколько простых способов пережить панику я собрала в статье <a href="articles/kak-spravitsya-s-panikoy.html">"Как справиться с паникой"</a>. Но если паника повторяется, важно разобраться, что их поддерживает, — этим мы и занимаемся на консультациях.'),
    ('Сколько нужно встреч?', 'Это зависит от того, как давно появилась паника и насколько она изменила вашу жизнь. На первых встречах я скажу, какой ориентир вижу. Количество встреч вы решаете сами.'),
]
pa_body = section(f'''            <h2>Когда паника берёт верх</h2>
            <p class="lp-sub">Паника — очень сильный страх, который накрывает внезапно и ощущается всем телом. Он пугает, но с ним можно научиться справляться.</p>
{cards([
    ('Внезапный страх', 'Колотится сердце, не хватает воздуха, кажется, что сейчас случится что-то страшное.'),
    ('Страх повторения', 'Даже в спокойные дни живёт мысль: "А вдруг снова? А если там, где никто не поможет?"'),
    ('Избегание мест', 'Метро, магазины, поездки, очереди — всё, где однажды накрыло, хочется обходить стороной.'),
    ('Постоянная проверка себя', 'Прислушиваюсь к пульсу, дыханию, любому ощущению — и от этого тревожусь ещё сильнее.'),
    ('Жизнь сужается', 'Без "безопасного" человека рядом или телефона в руке уже никуда не выйти.'),
    ('Стыдно рассказать', 'Кажется, что окружающие не поймут или скажут "просто успокойся".'),
])}''', narrow=False)
pa_body += section(f'''            <h2>Как я помогаю при панике</h2>
            <div class="lp-text">
                <p>Паника держится на замкнутом круге: телесное ощущение → пугающая мысль ("мне плохо, сейчас случится страшное") → ещё больше страха → ещё сильнее ощущения. В работе мы шаг за шагом разрываем этот круг.</p>
                <h3>Понять, что происходит</h3>
                <p>Разбираемся, как устроена именно ваша паника: что её запускает, какие мысли её усиливают и что помогает, а что только кажется помощью.</p>
                <h3>Научиться не бороться с ощущениями</h3>
                <p>Осваиваем способы проходить через волну страха — дыхание, возвращение внимания в "здесь и сейчас" — и замечаем, что ощущения проходят сами.</p>
                <h3>Вернуть себе привычную жизнь</h3>
                <p>Постепенно и в вашем темпе возвращаемся туда, чего стали избегать: в транспорт, магазины, поездки. Это главный шаг к тому, чтобы страх ослабил хватку.</p>
                <p>Основа работы — когнитивно-поведенческий подход (КПТ). Если паника связана с тяжёлым пережитым событием, может помочь метод ДПДГ (EMDR) — решаем это вместе.</p>
            </div>
            <p class="lp-note">Если паника появилась недавно, сначала обсудите это с врачом, чтобы исключить телесные причины. Психолог не ставит диагнозов и не назначает лекарств.</p>''', alt=True)
pa_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: вы рассказываете о панике, я — как могу помочь.'),
    ('Разбираем ваш круг паники', 'Выясняем, что запускает и поддерживает панику, ставим понятные цели.'),
    ('Тренируем новые реакции', 'Осваиваем способы проходить через страх и пробуем их между встречами.'),
    ('Возвращаемся в жизнь', 'Постепенно возвращаем то, чего тревога заставляла избегать, и закрепляем результат.'),
])}''')
pa_body += section(f'''            <h2>Отзыв</h2>
{reviews([
    ('Мы вместе нашли проблемные моменты и проработали их. И реально стало легче и проще, а мои отношения с ребенком стали лучше. У меня уменьшилось количество страха и паники. И стало легче дышать.', 'Клиентка, проект "Адриатика"'),
])}''', alt=True)
pa_body += section(f'''            <h2>Почитать</h2>
{links([
    ('articles/kak-spravitsya-s-panikoy.html', 'Как справиться с паникой: техники и помощь'),
    ('articles/psikhosomatika-trevogi.html', 'Психосоматика тревоги: когда переживания говорят через тело'),
    ('psiholog-pri-trevoge.html', 'Психолог при тревоге онлайн'),
])}''')
pages['psiholog-pri-panike.html'] = page(
    'psiholog-pri-panike.html',
    'Помощь при панике — психолог онлайн | Камила Золотова',
    'Психолог онлайн при панике: разбираемся, что запускает панику, учимся проходить через страх и возвращаемся туда, чего стали избегать. КПТ и ДПДГ (EMDR). Знакомство 20 минут.',
    {'tag': 'Онлайн · КПТ · ДПДГ (EMDR)', 'h1': 'Помощь при панике',
     'lead': 'Когда внезапно колотится сердце, не хватает воздуха и страшно, что это повторится, — жизнь начинает сужаться. Вместе разберёмся, что поддерживает панику, и шаг за шагом вернём вам свободу.',
     'price': PRICE_LINE},
    pa_body, faq=pa_faq, photo='kamila-27.webp', preload_photo=True,
    lead=('Страница "Паника"', 'Напишите в одну строку, что беспокоит.'),
    service=service_ld('Помощь психолога при панике', 'psiholog-pri-panike.html', 'Онлайн-консультации психолога при панике методами КПТ и ДПДГ (EMDR).'))

# ---------------------------------------------------------------- Выгорание
vg_faq = [
    ('Как понять, что это выгорание, а не просто усталость?', 'Обычная усталость проходит после отдыха. При выгорании силы не возвращаются даже после выходных или отпуска, работа и привычные дела вызывают раздражение или пустоту, а радость будто выключили. Если это длится неделями — стоит поговорить с психологом.'),
    ('Мне нужно увольняться?', 'Не обязательно. Иногда выгорание связано не с самой работой, а с тем, как вы к ней относитесь: с привычкой всё тянуть на себе, страхом подвести, отсутствием границ. Мы разберёмся, что именно забирает силы, и вы примете решение — остаться, что-то изменить или уйти — спокойно, а не на пределе.'),
    ('Когда стоит обратиться к другому специалисту?', 'Если подавленность сильная и долгая, пропали сон и аппетит или появляются мысли о том, что жить не хочется, важно обратиться к врачу. Если совсем тяжело прямо сейчас — позвоните по номеру 112 или в телефон доверия вашего города.'),
    ('А если индивидуальная работа пока кажется слишком большим шагом?', 'Можно начать с <a href="group-therapy-landing.html">онлайн-группы</a>: это группа для работы с тревогой, стрессом и усталостью, до 8 человек.'),
]
vg_body = who_block()
vg_body += section(f'''            <h2>Узнаёте себя?</h2>
            <p class="lp-sub">Выгорание редко случается внезапно. Чаще силы утекают постепенно — пока однажды не оказывается, что их не осталось совсем.</p>
{cards([
    ('Нет сил даже после отдыха', 'Выходные и отпуск больше не помогают: просыпаюсь уже без сил.'),
    ('Работа вызывает отторжение', 'То, что раньше увлекало, раздражает или вызывает пустоту.'),
    ('Ничего не радует', 'Живу "на автомате", а планы и мечты будто потеряли цвет.'),
    ('Вина за отдых', 'Даже когда останавливаюсь, внутри звучит: "надо", "нельзя расслабляться", "не успеваю".'),
    ('Раздражение на близких', 'Нет ресурса на общение — хочется, чтобы все просто оставили в покое.'),
    ('Не знаю, чего хочу', 'Понимаю, что так больше нельзя, но не понимаю, куда двигаться.'),
])}''', narrow=False)
vg_body += section(f'''            <h2>Как я работаю с выгоранием</h2>
            <div class="lp-text">
                <h3>Разобраться, куда уходят силы</h3>
                <p>Смотрим, что именно истощает: объём задач, отсутствие границ, привычка всё тянуть на себе, перфекционизм, внутреннее "надо". Часто выгорание держится не на самой работе, а на правилах, по которым мы живём.</p>
                <h3>Найти опору</h3>
                <p>Учимся замечать сигналы усталости раньше, чем закончились силы, выстраивать границы и возвращать в жизнь то, что восстанавливает, — без чувства вины.</p>
                <h3>Понять, чего вы хотите</h3>
                <p>Когда появляется немного сил, разбираемся, что для вас важно и куда двигаться дальше. Если стоит вопрос о смене работы или профессии — помогаю принять это решение спокойно и осознанно.</p>
                <p>Работа структурная: с понятными целями и небольшими упражнениями между встречами.</p>
            </div>
{CTA}''', alt=True)
vg_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: рассказываете, что происходит, и мы решаем, подходим ли друг другу.'),
    ('Ищем, что забирает силы', 'Разбираемся в нагрузке, правилах и привычках, которые привели к истощению.'),
    ('Ищем опору', 'Пробуем новые способы беречь себя, выстраивать границы и восстанавливаться.'),
    ('Смотрим вперёд', 'Определяем, что для вас важно, и планируем следующие шаги — в работе и в жизни.'),
])}''')
vg_body += section(f'''            <h2>Почитать о выгорании</h2>
{links([
    ('articles/ne-khochu-rabotat.html', 'Я больше не хочу работать: выгорание, подавленность или пора менять профессию?'),
    ('articles/khronicheskiy-stress.html', 'Хронический стресс: признаки, причины и как помочь себе'),
    ('articles/ne-znayu-chego-khochu.html', 'Я не знаю, чего хочу: почему взрослые теряют себя'),
    ('articles/sindrom-samozvantsa.html', 'Почему успешные люди боятся разоблачения'),
])}''')
pages['vygoranie.html'] = page(
    'vygoranie.html',
    'Психолог при выгорании онлайн | Камила Золотова',
    'Психолог онлайн при эмоциональном выгорании: разбираемся, куда уходят силы, ищем опору и понимаем, чего вы хотите дальше. Знакомство 20 минут, консультация 5 000 ₽.',
    {'tag': 'Психолог при выгорании · онлайн · для взрослых', 'h1': 'Чтобы снова появились силы и энергия: психолог при выгорании',
     'lead': 'Когда нет сил даже после отдыха, работа вызывает отторжение, а радость будто выключили. На встречах мы находим, что забирает силы, замечаем усталость раньше и составляем план, что менять, чтобы стало понятно, куда двигаться.',
     'price': PRICE_LINE},
    vg_body, faq=vg_faq, photo='kamila-39.webp', preload_photo=True, ads=True,
    lead=('Страница "Выгорание"', OLD_HINT, 'Например: ни на что нет сил'),
    service=service_ld('Психолог при выгорании онлайн', 'vygoranie.html', 'Онлайн-консультации психолога при эмоциональном выгорании.'))

# ---------------------------------------------------------------- КПТ
kpt_faq = [
    ('КПТ — это про "позитивное мышление"?', 'Нет. В КПТ мы не заменяем тревожные мысли на "всё будет хорошо", а проверяем их на реальность и ищем более точный и спокойный взгляд. Иногда он оказывается и не радужным — зато честным и опорным.'),
    ('Обязательно ли делать задания между встречами?', 'Задания небольшие и всегда обсуждаются вместе: это могут быть наблюдения за собой, короткие записи или новые шаги в обычной жизни. Именно они помогают переносить то, что мы находим на встречах, в жизнь. Но темп и объём мы подбираем под вас.'),
    ('Сколько длится работа в КПТ?', 'КПТ — структурный подход с понятными целями, поэтому сроки обычно можно обсудить заранее. На первых встречах я скажу, какой ориентир вижу для вашего запроса. Решение о продолжении всегда за вами.'),
    ('Подходит ли КПТ онлайн?', 'Да. КПТ хорошо работает по видеосвязи: нам нужны разговор, совместный разбор ситуаций и упражнения — всё это прекрасно переносится в онлайн.'),
]
kpt_body = section(f'''            <h2>Что такое КПТ</h2>
            <div class="lp-text">
                <p>Когнитивно-поведенческий подход (КПТ) исходит из простой идеи: наше состояние зависит не только от того, что происходит, но и от того, как мы это толкуем. Одна и та же ситуация может вызвать спокойствие или панику — в зависимости от мысли, которая мелькнула в голове.</p>
                <p>Представьте: близкий человек не отвечает на сообщение. Мысль "он обиделся" или "что-то случилось" запускает тревогу, и рука сама тянется проверять телефон каждые пять минут. В КПТ мы учимся замечать такие мысли, проверять их на реальность и находить реакции, которые больше помогают, чем мешают.</p>
                <p>Это один из самых изученных подходов в психологии. Подробнее — в статье <a href="articles/kpt-terapiya-chto-eto.html">"КПТ терапия — что это и как помогает"</a>.</p>
            </div>''')
kpt_body += section(f'''            <h2>С чем помогает КПТ</h2>
{cards([
    ('Тревога и беспокойство', 'Мысли о худшем крутятся по кругу и не дают переключиться. <a href="psiholog-pri-trevoge.html">Подробнее</a>'),
    ('Паника', 'Внезапный сильный страх и желание избегать мест, где накрыло. <a href="psiholog-pri-panike.html">Подробнее</a>'),
    ('Перфекционизм и "вечное должен"', 'Ничего не бывает достаточно хорошо, а отдых вызывает чувство вины.'),
    ('Самокритика и неуверенность', 'Внутренний голос, который постоянно сравнивает, ругает и сомневается.'),
    ('Трудные решения', 'Страх ошибиться парализует, и выбор откладывается месяцами.'),
    ('Стресс и выгорание', 'Силы утекают, а привычные способы восстановиться больше не помогают. <a href="vygoranie.html">Подробнее</a>'),
])}''', alt=True, narrow=False)
kpt_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', 'Знакомство на 20 минут: вы рассказываете, что беспокоит, и мы решаем, подходим ли друг другу.'),
    ('Разбираемся и ставим цели', 'Выясняем, в каких ситуациях возникают трудности, какие мысли и реакции их поддерживают, и формулируем, что вы хотите изменить.'),
    ('Пробуем новое', 'На встречах разбираем конкретные ситуации, а между ними вы пробуете новые способы реагировать в обычной жизни.'),
    ('Становитесь себе опорой', 'К концу работы вы умеете сами замечать ловушки мышления и выбираться из них — это главный результат КПТ.'),
])}
            <p class="lp-note">Я член Ассоциации когнитивно-поведенческой психотерапии (АКПП). Моё образование и документы — на странице <a href="obrazovanie.html">"Образование"</a>.</p>''')
kpt_body += section(f'''            <h2>Отзывы</h2>
{reviews([
    ('Очень чуткая и внимательная, и как я понял — подбирает для каждого клиента индивидуальный набор разных техник и методов, которых в её "арсенале" приличное количество.', 'Иван Савченко, 2GIS'),
    ('В результате сессий получилось шире посмотреть на волнующие вопросы, понять, почему могут происходить те или иные ситуации в жизни, а также задуматься об их причинах. Рыбку, конечно, за нас никто не достанет, но удочку смастерить могут научить.', 'Анна, B17.ru'),
])}''', alt=True)
kpt_body += section(f'''            <h2>Почитать</h2>
{links([
    ('articles/kpt-terapiya-chto-eto.html', 'КПТ терапия — что это и как помогает'),
    ('articles/perfektsionizm-i-trevoga.html', 'Перфекционизм и тревога: почему "хорошо" никогда не достаточно'),
    ('articles/kak-prinyat-reshenie.html', 'Как принять важное решение, если боишься ошибиться'),
    ('dpdg-emdr.html', 'Метод ДПДГ (EMDR) онлайн'),
])}''')
pages['kpt-psiholog-onlayn.html'] = page(
    'kpt-psiholog-onlayn.html',
    'КПТ-психолог онлайн: когнитивно-поведенческий подход',
    'КПТ-психолог онлайн: разбираемся, как мысли влияют на чувства и поступки, и учимся находить более спокойные реакции. Тревога, паника, перфекционизм, выгорание. Знакомство 20 минут.',
    {'tag': 'Когнитивно-поведенческий подход', 'h1': 'КПТ-психолог онлайн',
     'lead': 'КПТ — понятный и структурный подход: разбираемся, как мысли, чувства и поступки влияют друг на друга, и учимся находить реакции, которые помогают, а не мешают жить.',
     'price': PRICE_LINE},
    kpt_body, faq=kpt_faq, photo='kamila-19.webp', preload_photo=True,
    lead=('Страница "КПТ"', 'Напишите в одну строку, что беспокоит.'),
    service=service_ld('Консультации КПТ-психолога онлайн', 'kpt-psiholog-onlayn.html', 'Онлайн-консультации психолога в когнитивно-поведенческом подходе (КПТ).'))

# ---------------------------------------------------------------- ДПДГ (EMDR)
dpdg_faq = [
    ('Нужно ли подробно рассказывать о том, что случилось?', 'Не обязательно. ДПДГ хорош тем, что не требует детального пересказа: достаточно удерживать воспоминание в уме. Для многих это настоящее облегчение.'),
    ('Это гипноз?', 'Нет. Вы всё время в сознании, всё помните и управляете процессом. Остановиться можно в любой момент.'),
    ('Будет ли тяжело?', 'Во время переработки могут подниматься чувства и ощущения в теле — это часть процесса. Поэтому до неё мы осваиваем способы успокоиться и вернуться в "здесь и сейчас", и я рядом на протяжении всей встречи.'),
    ('Сколько нужно встреч?', 'Зависит от запроса. С одним конкретным событием иногда хватает нескольких встреч, с долгой и сложной историей работа идёт дольше. Перед началом я скажу, какой ориентир вижу.'),
    ('Можно ли проводить ДПДГ онлайн?', 'Да. Вместо движения руки психолога можно следить за движущейся точкой на экране или использовать поочерёдные постукивания — подберём удобный для вас способ.'),
]
dpdg_body = section(f'''            <h2>Что такое ДПДГ</h2>
            <div class="lp-text">
                <p>ДПДГ расшифровывается как десенсибилизация и переработка движениями глаз, по-английски — EMDR. Метод разработала американский психолог Фрэнсин Шапиро в конце 1980-х, чтобы помогать людям после тяжёлых событий.</p>
                <p>Бывает, что болезненный эпизод будто застревает в памяти: времени прошло много, а при воспоминании всё так же сжимается внутри. ДПДГ не стирает воспоминание — он помогает ему "улечься", чтобы оно перестало вызывать прежнюю острую реакцию. Остаётся ощущение "да, это было, и это было тяжело" — но без паники и без чувства, что всё происходит снова.</p>
                <p>Подробно о методе — в статье <a href="articles/dpdg-emdr-chto-eto.html">"ДПДГ (EMDR): что это такое и как работает"</a>.</p>
            </div>''')
dpdg_body += section(f'''            <h2>Когда может помочь</h2>
{cards([
    ('Тяжёлые события', 'Пережитые потери, несчастные случаи, ситуации, в которых было очень страшно.'),
    ('Тревога из прошлого', 'Когда понимаете умом, что опасности нет, а тело реагирует так, будто она рядом.'),
    ('Страхи', 'Страх полётов, высоты, медицинских процедур и другие страхи, которые мешают жить.'),
    ('Трудные отношения', 'Последствия отношений, в которых было много критики, унижения или давления.'),
    ('Самокритика', 'Убеждения вроде "со мной что-то не так", которые не поддаются разговорам.'),
    ('Финансовые потери', 'Мошенничество или крупная потеря денег, после которых трудно доверять себе. <a href="articles/vosstanovlenie-posle-moshennichestva.html">Статья</a>'),
])}''', alt=True, narrow=False)
dpdg_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство и подготовка', 'Первые встречи — не про движения глаз. Разбираемся в вашем запросе и истории, решаем, подходит ли вам метод, и осваиваем способы успокоиться и почувствовать опору.'),
    ('Выбор воспоминания', 'Вместе определяем, с каким воспоминанием или образом работать, и отмечаем, насколько сильно оно отзывается сейчас.'),
    ('Переработка', 'Вы удерживаете воспоминание в уме, а я задаю двусторонний ритм: движения глаз за точкой на экране или поочерёдные постукивания. Между подходами обсуждаем, что меняется.'),
    ('Закрепление', 'Проверяем, как воспоминание отзывается теперь, и укрепляем новый, более спокойный взгляд на себя и ситуацию.'),
])}
            <p class="lp-note">ДПДГ подходит не всем и не всегда. Поэтому сначала мы вместе решаем, нужен ли он вам, и готовимся к нему. Если у вас есть особенности здоровья, о них важно сказать на первой встрече — иногда перед началом работы стоит посоветоваться с врачом.</p>''')
dpdg_body += section(f'''            <h2>Отзыв</h2>
{reviews([
    ('После первого же сеанса ДПДГ стало легче. Работаем с детской травмой. Обратившись в проект Адриатика в непростой период своей жизни, я получила высококвалифицированную помощь и смогла выйти из казалось бы безвыходного положения почти без потерь.', 'Лариса, проект "Адриатика"'),
])}''', alt=True)
dpdg_body += section(f'''            <h2>Почитать</h2>
{links([
    ('articles/dpdg-emdr-chto-eto.html', 'ДПДГ (EMDR): что это такое и как работает'),
    ('articles/vosstanovlenie-posle-moshennichestva.html', 'Как восстановить доверие к себе после мошенничества'),
    ('psiholog-pri-trevoge.html', 'Психолог при тревоге онлайн'),
    ('obrazovanie.html', 'Образование и документы'),
])}''')
pages['dpdg-emdr.html'] = page(
    'dpdg-emdr.html',
    'ДПДГ (EMDR) онлайн — психолог Камила Золотова',
    'Метод ДПДГ (EMDR) онлайн: помогает, когда тяжёлое воспоминание до сих пор отзывается сильной реакцией. Без подробного пересказа и многолетнего анализа прошлого. Знакомство 20 минут.',
    {'tag': 'Метод ДПДГ (EMDR)', 'h1': 'ДПДГ (EMDR) онлайн',
     'lead': 'Метод для переживаний, которые "застряли": прошло время, а воспоминание по-прежнему отзывается острой реакцией. ДПДГ помогает пережить это иначе — без подробного пересказа и многолетнего анализа прошлого.',
     'price': PRICE_LINE},
    dpdg_body, faq=dpdg_faq, photo='kamila-6.webp', preload_photo=True,
    lead=('Страница "ДПДГ (EMDR)"', 'Напишите в одну строку, с чем хотите поработать.'),
    service=service_ld('ДПДГ (EMDR) онлайн', 'dpdg-emdr.html', 'Онлайн-консультации психолога методом ДПДГ (EMDR).'))

# ---------------------------------------------------------------- Образование
def timeline(items):
    return '            <ul class="lp-timeline">\n' + '\n'.join(
        f'                <li><div><h3>{t}</h3><p>{d}</p></div></li>' for t, d in items) + '\n            </ul>'


def docs(items):
    return '            <div class="lp-docs">\n' + '\n'.join(
        f'                <figure><a href="images/{img}" target="_blank" rel="noopener"><img width="{w}" height="{h}" loading="lazy" src="images/{img}" alt="{alt}"></a><figcaption><strong>{t}</strong>{d}</figcaption></figure>'
        for img, w, h, alt, t, d in items) + '\n            </div>'


ed_body = section(f'''            <h2>Образование</h2>
{timeline([
    ('Магистратура по психологии', 'Московский институт психоанализа, направление 37.04.01 "Психология", специализация — когнитивно-поведенческая терапия (КПТ). Диплом магистра.'),
    ('Бакалавриат по психологии', 'Тольяттинский государственный университет, направление 37.03.01 "Психология". Диплом бакалавра с отличием.'),
    ('Профессиональная переподготовка: семейная психология', 'АНО "НИИДПО", программа "Семейная психология. Практическая психологическая помощь в области семейных и детско-родительских отношений", 340 часов. Квалификация "Семейный психолог".'),
])}''')
ed_body += section(f'''            <h2>Повышение квалификации и профессиональное сообщество</h2>
{timeline([
    ('Метод ДПДГ (EMDR)', 'Институт повышения квалификации "Высшая школа практической психологии и бизнеса", программа "Десенсибилизация психических травм с помощью движений глаз в практической работе психолога-консультанта и психотерапевта. Метод ДПДГ (EMDR). Супервизия", 32 часа.'),
    ('Член Ассоциации когнитивно-поведенческой психотерапии (АКПП)', 'Профессиональное сообщество специалистов, работающих в когнитивно-поведенческом подходе.'),
    ('Сертификат супервизора', 'SP Adriatika, программа рефлексивной супервизии: 180 часов обучения и 20 часов практики.'),
    ('Практики социально-психологического тренинга', 'Московский институт психоанализа, программа "Практики социально-психологического тренинга с людьми старшего возраста", 72 часа.'),
])}
            <p class="lp-note">Консультирую больше шести лет. Работаю в когнитивно-поведенческом подходе (<a href="kpt-psiholog-onlayn.html">КПТ</a>) и методе <a href="dpdg-emdr.html">ДПДГ (EMDR)</a>, с отдельными людьми и с парами.</p>''', alt=True)
ed_body += section(f'''            <h2>Документы</h2>
            <p class="lp-sub">Нажмите на документ, чтобы открыть его крупнее.</p>
{docs([
    ('diplom-magistr-mip-2026.webp', 1200, 872, 'Диплом магистра психологии, Московский институт психоанализа', 'Диплом магистра', 'Московский институт психоанализа'),
    ('cert2.webp', 1200, 871, 'Диплом бакалавра психологии с отличием, Тольяттинский государственный университет', 'Диплом бакалавра с отличием', 'Тольяттинский государственный университет'),
    ('cert1.webp', 1200, 848, 'Диплом о профессиональной переподготовке по семейной психологии', 'Диплом о переподготовке', 'Семейная психология, АНО "НИИДПО"'),
    ('cert3.webp', 1200, 871, 'Удостоверение о повышении квалификации по методу ДПДГ (EMDR)', 'Удостоверение', 'Метод ДПДГ (EMDR)'),
    ('cert5.webp', 1200, 767, 'Сертификат члена Ассоциации когнитивно-поведенческой психотерапии', 'Членство в АКПП', 'Ассоциация когнитивно-поведенческой психотерапии'),
    ('cert4.webp', 1035, 701, 'Сертификат SP Adriatika о подготовке по рефлексивной супервизии', 'Сертификат супервизора', 'SP Adriatika'),
    ('cert6.webp', 1200, 871, 'Удостоверение о повышении квалификации, Московский институт психоанализа', 'Удостоверение', 'Социально-психологический тренинг, Московский институт психоанализа'),
])}''', narrow=False)
pages['obrazovanie.html'] = page(
    'obrazovanie.html',
    'Образование и документы психолога Камилы Золотовой',
    'Образование психолога Камилы Золотовой: магистр психологии (Московский институт психоанализа), бакалавр с отличием (ТГУ), переподготовка по семейной психологии, ДПДГ (EMDR), член АКПП. Дипломы и удостоверения.',
    {'tag': 'Квалификация', 'h1': 'Образование и документы',
     'lead': 'Магистр психологии со специализацией в КПТ. Работаю в когнитивно-поведенческом подходе и методе ДПДГ (EMDR), член Ассоциации когнитивно-поведенческой психотерапии. Ниже — мои дипломы и удостоверения.',
     'second_href': 'about.html', 'second_text': 'Обо мне'},
    ed_body, crumb=('Обо мне', 'about.html'),
    lead=('Страница "Образование"', 'Оставьте контакт — я напишу и предложу время для знакомства.'))

# ---------------------------------------------------------------- Отношения
ot_faq = [
    ('Нужно ли приходить обязательно вдвоём?', 'Нет. Можно прийти одному или одной: консультация для пары (90 минут, 7&nbsp;800&nbsp;₽) подходит, когда готовы оба партнёра, а индивидуальная встреча (50 минут, 5&nbsp;000&nbsp;₽) — когда партнёр пока не хочет или вам нужно сначала разобраться в себе. Часто с индивидуальных встреч работа и начинается.'),
    ('Партнёр не хочет идти к психологу. Что делать?', 'Это частая ситуация. Принуждать не стоит: на встрече без желания мало пользы. Можно прийти самой или самому, а партнёра пригласить позже — когда увидит, что здесь не ищут виноватого. На знакомстве мы обсудим, как мягко об этом поговорить.'),
    ('Вы поможете сохранить отношения?', 'Я не обещаю результат и не решаю за вас, оставаться ли вместе. Моя задача — помочь вам услышать друг друга, понять, что происходит, и принять решение спокойно, а не на эмоциях. Что делать с отношениями дальше, решаете только вы.'),
    ('Вы будете выяснять, кто виноват?', 'Нет. Мы смотрим на то, как вы общаетесь и что запускает конфликты, а не на то, кто прав. Никто не становится "плохим".'),
    ('Подойдёт ли онлайн-формат для пары?', 'Да. Можно подключиться с одного устройства из дома или с двух разных — если партнёры сейчас в разных городах. Нужны только тихое место и стабильный интернет.'),
    ('Сколько встреч понадобится?', 'Зависит от запроса и от того, как давно длятся трудности. На первых встречах мы сформулируем цели, и я скажу, какой ориентир вижу. Решение о продолжении всегда за вами.'),
    ('Что если в отношениях есть насилие?', 'Если вам страшно за свою безопасность или вас бьют, унижают и контролируют, парная консультация не подходит: сначала нужна безопасность. Напишите мне — поговорим индивидуально. Если опасно прямо сейчас, позвоните по номеру 112.'),
]
ot_body = section(f'''            <h2>Вместе или по отдельности?</h2>
            <div class="services-grid">
                <div class="service-card">
                    <h3>Консультация для пары</h3>
                    <p>Если оба готовы участвовать, выберем один недавний спор. У каждого будет время рассказать, чего он ждал от другого и о чём хотел бы договориться.</p>
                    <div class="service-price">7 800 ₽</div>
                    <ul class="service-features"><li>90 минут</li><li>Стоимость за двоих</li><li>Онлайн</li></ul>
                    <a href="#zapis" class="btn-service" data-meeting="pair">Записаться вдвоём</a>
                </div>
                <div class="service-card">
                    <h3>Индивидуальная консультация</h3>
                    <p>Можно прийти без партнёра. Обсудим, что вы хотите изменить в отношениях, где проходят ваши границы и как начать трудный разговор.</p>
                    <div class="service-price">5 000 ₽</div>
                    <ul class="service-features"><li>50 минут</li><li>Для взрослых</li><li>Онлайн, из любого города</li></ul>
                    <a href="#zapis" class="btn-service" data-meeting="solo">Записаться индивидуально</a>
                </div>
            </div>
            <p class="lp-note"><a href="articles/k-psihologu-vmeste-ili-odnomu.html">Как выбрать формат, если партнёр сомневается?</a> · <a href="ceny.html">Оплата и перенос</a></p>''', sid="formats", narrow=False)
ot_body += section(f'''            <h2>Кто с вами работает</h2>
{cards([
    ('Магистр психологии', 'Консультирую больше шести лет, работаю с парами и с отдельными людьми.'),
    ('Семейный психолог', 'Профессиональная переподготовка по семейной психологии, 340 часов. <a href="obrazovanie.html">Дипломы и документы</a>'),
])}
{reviews([
    ('Очень чуткая и внимательная, и как я понял — подбирает для каждого клиента индивидуальный набор разных техник и методов, которых в её "арсенале" приличное количество.', 'Иван Савченко, 2GIS'),
    ('В результате сессий получилось шире посмотреть на волнующие вопросы, понять, почему могут происходить те или иные ситуации в жизни, а также задуматься об их причинах.', 'Анна, B17.ru'),
])}
            <p class="lp-note"><a href="reviews.html">Все отзывы</a></p>''', alt=True, narrow=False)
ot_body += section(f'''            <h2>Узнаёте себя?</h2>
            <p class="lp-sub">Трудности в отношениях бывают у всех. Повод обратиться к психологу — когда они повторяются и забирают силы.</p>
{cards([
    ('Повторяющиеся ссоры', 'Начинается с мелочи, а заканчивается тем же спором, что и месяц назад.'),
    ('Холод и молчание', 'Вы рядом, но будто далеко: разговоры сводятся к бытовому, обиды копятся.'),
    ('Не слышим друг друга', 'Кажется, что вас не понимают, а объяснять всё снова нет сил.'),
    ('Недоверие и ревность', 'Мысли о том, что что-то не так, не отпускают, а проверки не успокаивают.'),
    ('Быть вместе или расстаться', 'Сомнения не дают жить: решение откладывается, а напряжение растёт.'),
    ('Деньги, быт, границы', 'Споры о том, кто и сколько вкладывается, как проводить время и где личное пространство.'),
])}''', narrow=False)
ot_body += section(f'''            <h2>Как я работаю с отношениями</h2>
            <div class="lp-text">
                <h3>Без поиска виноватого</h3>
                <p>Мы не выясняем, кто прав. Смотрим, что происходит между вами: на какие слова вы реагируете, что запускает ссоры и где накапливается недосказанность.</p>
                <h3>Как это выглядит на встрече</h3>
                <p>Например, один из вас пригласил родных на выходные, а другой рассчитывал отдохнуть вдвоём. Первый слышит «ты не любишь мою семью», второй — «мои планы опять не важны». Я попрошу каждого рассказать, в какой момент стало обидно и чего хотелось от партнёра.</p>
                <p>Затем попробуем сформулировать конкретную просьбу. Например, «Давай сначала сверим наши планы, а потом ответим родителям». Вы сможете обсудить, подходит ли вам обоим такая договорённость.</p>
                <h3>Решение остаётся за вами</h3>
                <p>Я не обещаю сохранить отношения и не подталкиваю ни к сближению, ни к расставанию. Помогаю увидеть ситуацию ясно и принять решение, с которым вам будет спокойнее.</p>
                <p>У меня есть профессиональная переподготовка по семейной психологии: подробнее — на странице <a href="obrazovanie.html">"Образование"</a>.</p>
            </div>
            <p class="lp-note">Если в отношениях есть насилие, парная консультация не подходит — напишите мне, поговорим индивидуально. Если опасно прямо сейчас, позвоните по номеру 112.</p>''')
ot_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: вы рассказываете, что беспокоит, и мы решаем, как лучше работать — вдвоём или сначала по отдельности.'),
    ('Разбираемся в ситуации', 'Выясняем, как устроены ваши ссоры и общение, и формулируем, что вы хотите изменить.'),
    ('Пробуем новое', 'На встречах разбираем конкретные ситуации, а между ними пробуем новые способы общаться дома.'),
    ('Подводим итоги', 'Закрепляем то, что помогло, и решаем, нужны ли ещё встречи.'),
])}''', alt=True)
ot_body += section(f'''            <h2>До первой встречи</h2>
{links([
    ('articles/pervaya-vstrecha-dlya-pary.html', 'Первая встреча для пары — что спросить до оплаты'),
    ('articles/muzhchine-trudno-govorit-o-chuvstvah.html', 'Почему мужчине трудно говорить о чувствах'),
    ('psiholog-dlya-muzhchin.html', 'Индивидуальные консультации для мужчин об отношениях'),
    ('articles/tikhaya-agressiya-kak-podavlennoe-chuvstvo-viny-razrushaet-otnosheniya-s-blizkimi-65f1.html', 'Тихая агрессия: как подавленное чувство вины разрушает отношения с близкими'),
    ('articles/emotsionalnye-kacheli-ili-lyubov-kak-otlichit-zavisimost-ot-privyazannosti-9443.html', 'Эмоциональные качели или любовь? Как отличить привязанность'),
    ('articles/finansovye-konflikty-v-pare.html', 'Финансовые конфликты в паре: кто платит и почему это не про деньги'),
    ('articles/kak-spravitsya-s-rasstavaniem-psikhologiya-i-strategii-preodoleniya-0920.html', 'Как справиться с расставанием: психология и стратегии преодоления'),
])}''')
pages['psiholog-po-otnosheniyam.html'] = page(
    'psiholog-po-otnosheniyam.html',
    'Психолог по отношениям онлайн: для пары и себя | Камила Золотова',
    'Психолог по отношениям онлайн: консультация для пары (90 минут, 7 800 ₽) и индивидуальная (50 минут, 5 000 ₽). Ссоры, холод, недоверие, сомнения «быть вместе или расстаться». Знакомство 20 минут.',
    {'tag': 'Камила Золотова · семейный психолог', 'h1': 'Психолог по отношениям онлайн',
     'lead': 'Разговор о деньгах, близости или планах снова закончился ссорой? Разберём, в какой момент вы перестаёте слышать друг друга и как вернуться к разговору.',
     'actions': '''                <p class="meeting-prompt">Запись на знакомство</p>
                <div class="meeting-actions">
                    <a href="#zapis" data-meeting="solo"><strong>Прийти без партнёра</strong><span>50 минут · 5 000 ₽</span></a>
                    <a href="#zapis" data-meeting="pair"><strong>Прийти вдвоём</strong><span>90 минут · 7 800 ₽ за двоих</span></a>
                </div>
                <p class="meeting-note">Знакомство длится 20 минут. Цены указаны за последующие консультации. <a href="#formats">Как выбрать формат?</a></p>'''},
    ot_body, faq=ot_faq, photo='kamila-39.webp', preload_photo=True, ads=True,
    lead_kw={'formats': True, 'note': 'За 20 минут обсудим ваш вопрос и выберем формат. Дальше вы решите, нужна ли платная консультация.'},
    lead=('Страница "Отношения"', 'Коротко укажите тему. Подробности можно оставить до встречи.', 'Например, ссоры из-за денег'),
    service=dict(service_ld('Психолог по отношениям онлайн', 'psiholog-po-otnosheniyam.html', 'Онлайн-консультации психолога по отношениям: для пары и индивидуально.'),
                 offers=[{'@type': 'Offer', 'price': '5000', 'priceCurrency': 'RUB', 'description': 'Индивидуальная консультация 50 минут; знакомство 20 минут'},
                         {'@type': 'Offer', 'price': '7800', 'priceCurrency': 'RUB', 'description': 'Консультация для пары 90 минут'}]))

# ---------------------------------------------------------------- Неуверенность в себе (реклама)
nv_faq = [
    ('Это просто характер или с этим можно работать?', 'Неуверенность чаще всего складывается из опыта: критики в детстве, сравнений, прошлых неудач. Это не приговор и не «такой уж характер». Мы смотрим, откуда берутся сомнения, и шаг за шагом находим опору в себе.'),
    ('Сколько встреч понадобится?', 'Это зависит от запроса. На знакомстве я скажу, какой ориентир вижу, а решение о продолжении всегда за вами.'),
    ('Работаете ли вы онлайн?', 'Да, консультации проходят по видеосвязи из любого города. Нужны только интернет и тихое место на 50 минут.'),
    ('Когда стоит обратиться к другому специалисту?', 'Если подавленность сильная и долгая, пропали сон и аппетит или появляются мысли о том, что жить не хочется, важно обратиться к врачу. Если совсем тяжело прямо сейчас — позвоните по номеру 112 или в телефон доверия вашего города.'),
]
nv_body = who_block()
nv_body += section(f'''            <h2>Узнаёте себя?</h2>
            <p class="lp-sub">Неуверенность редко выглядит как большая проблема. Чаще это тихие сомнения, которые каждый день решают за вас.</p>
{cards([
    ('Сомневаюсь в каждом решении', 'Долго выбираю, перепроверяю, а потом всё равно думаю, что решение было неверным.'),
    ('Не могу сказать «нет»', 'Соглашаюсь, даже когда не хочу, чтобы не обидеть и не потерять расположение.'),
    ('Сравниваю себя с другими', 'Кажется, что у всех получается лучше, а мои успехи «не считаются».'),
    ('Боюсь высказаться', 'Мысли есть, но на встречах и в разговорах молчу или тушуюсь.'),
    ('Внутренний критик', 'Голос в голове говорит: «ты недостаточно хороша», «ничего не получится».'),
    ('Нужно одобрение других', 'Собственное мнение зависит от того, что скажут близкие и коллеги.'),
])}''', narrow=False)
nv_body += section(f'''            <h2>Как мы будем работать с неуверенностью</h2>
            <div class="lp-text">
                <h3>Понять, откуда сомнения</h3>
                <p>Смотрим, когда и в каких ситуациях неуверенность появляется сильнее всего и какие внутренние правила за ней стоят: «нельзя ошибаться», «нужно всем нравиться», «надо быть лучше».</p>
                <h3>Укрепить опору на себя</h3>
                <p>Учимся замечать свои сильные стороны и реальные заслуги, отличать собственное мнение от чужого и бережно относиться к себе, когда что-то не получается.</p>
                <h3>Пробовать новое в обычной жизни</h3>
                <p>Небольшие шаги: сказать «нет», выразить мнение, попросить о том, что важно. Мы вместе подбираем темп, чтобы было непросто, но посильно.</p>
            </div>
{CTA}''', alt=True)
nv_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: вы рассказываете, что беспокоит, и мы решаем, подходим ли друг другу.'),
    ('Разбираемся, откуда сомнения', 'Находим ситуации, где неуверенность мешает, и формулируем, что вы хотите изменить.'),
    ('Пробуем по-новому', 'На встречах разбираем конкретные случаи, а между ними пробуем небольшие шаги в жизни.'),
    ('Закрепляем', 'Отмечаем, что получилось, и решаем, нужны ли ещё встречи.'),
])}''')
nv_body += section(f'''            <h2>Почитать</h2>
{links([
    ('articles/perfektsionizm-i-trevoga.html', 'Перфекционизм и тревога'),
    ('articles/ne-znayu-chego-khochu.html', 'Я не знаю, чего хочу: почему взрослые теряют себя'),
    ('articles/kak-prinyat-reshenie.html', 'Как принять решение'),
])}''')
pages['neuverennost-v-sebe.html'] = page(
    'neuverennost-v-sebe.html',
    'Психолог при неуверенности в себе онлайн | Камила Золотова',
    'Психолог онлайн при неуверенности в себе и низкой самооценке: разбираемся, откуда сомнения, и находим опору на себя. Знакомство 20 минут, консультация 5 000 ₽.',
    {'tag': 'Онлайн · для взрослых', 'h1': 'Психолог при неуверенности в себе',
     'lead': 'Когда сомневаешься в каждом решении, сравниваешь себя с другими и не можешь поверить в свои силы. Разберёмся, откуда берутся сомнения, и шаг за шагом найдём опору в себе.',
     'price': PRICE_LINE},
    nv_body, faq=nv_faq, photo='kamila-39.webp', preload_photo=True, ads=True,
    lead=('Страница "Неуверенность в себе"', OLD_HINT, 'Например: сомневаюсь в себе'),
    service=service_ld('Психолог при неуверенности в себе онлайн', 'neuverennost-v-sebe.html', 'Онлайн-консультации психолога при неуверенности в себе и низкой самооценке.'))

# ---------------------------------------------------------------- Одиночество (реклама)
od_faq = [
    ('Одиночество — это когда рядом нет людей?', 'Не обязательно. Одиночество можно чувствовать и среди друзей, и в паре, и в большой компании. Это ощущение, что вас не видят и не слышат по-настоящему. Мы разбираемся, что именно вам не хватает: близости, понимания или безопасности в общении.'),
    ('Почему мне трудно сближаться с людьми?', 'Часто причина в прошлом опыте: отвержении, критике, страхе быть непонятым. Мы смотрим, как это влияет на ваши отношения сейчас, и шаг за шагом пробуем новые способы быть ближе к людям, не жертвуя собой.'),
    ('Работаете ли вы онлайн?', 'Да, консультации проходят по видеосвязи из любого города. Нужны только интернет и тихое место на 50 минут.'),
    ('Когда стоит обратиться к другому специалисту?', 'Если подавленность сильная и долгая, пропали сон и аппетит или появляются мысли о том, что жить не хочется, важно обратиться к врачу. Если совсем тяжело прямо сейчас — позвоните по номеру 112 или в телефон доверия вашего города.'),
]
od_body = who_block()
od_body += section(f'''            <h2>Узнаёте себя?</h2>
            <p class="lp-sub">Одиночество не всегда видно со стороны. Можно быть среди людей и всё равно чувствовать, что поговорить по-настоящему не с кем.</p>
{cards([
    ('Одиноко даже среди людей', 'Рядом люди, но кажется, что никто не понимает, что со мной на самом деле.'),
    ('Не с кем поделиться', 'Когда случается важное, не знаю, кому позвонить и рассказать.'),
    ('Трудно сближаться', 'Хочу близости, но, когда человек подходит ближе, отдаляюсь или боюсь.'),
    ('Переезд и одиночество', 'Новый город или страна, старые связи ослабли, а новых пока нет.'),
    ('Вечера в тишине', 'Выходные и праздники даются тяжело: нет планов и нет тех, с кем их провести.'),
    ('Страшно остаться в одиночестве', 'Держусь за отношения или людей, которые меня не устраивают, лишь бы не оставаться в одиночестве.'),
])}''', narrow=False)
od_body += section(f'''            <h2>Как мы будем работать с одиночеством</h2>
            <div class="lp-text">
                <h3>Понять, что стоит за одиночеством</h3>
                <p>Одиночество бывает разным: нехватка близких людей, невозможность быть собой рядом с другими, пережитое расставание или переезд. Сначала разберёмся, что именно переживаете вы.</p>
                <h3>Увидеть, что мешает сближаться</h3>
                <p>Смотрим на привычные способы держать дистанцию: страх отказа, ожидание подвоха, привычку справляться самой(самому). Часто они когда-то помогали защититься, но сегодня мешают близости.</p>
                <h3>Пробовать по-новому, в своём темпе</h3>
                <p>Небольшие шаги в обычной жизни: позвонить, предложить встречу, сказать о том, что вам важно. Темп выбираете вы, без давления и обещаний «срочно изменить жизнь».</p>
            </div>
{CTA}''', alt=True)
od_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: вы рассказываете, что происходит, и мы решаем, подходим ли друг другу.'),
    ('Разбираемся в ощущении одиночества', 'Выясняем, когда оно появляется сильнее всего и чего вам в эти моменты не хватает.'),
    ('Пробуем по-новому', 'На встречах разбираем конкретные ситуации, а между ними пробуем небольшие шаги навстречу людям.'),
    ('Закрепляем', 'Отмечаем, что получилось, и решаем, нужны ли ещё встречи.'),
])}''')
od_body += section(f'''            <h2>Почитать</h2>
{links([
    ('articles/kak-perestat-boyatsya-ostatsya-odnoy-mif-o-nepolnotsennosti-afef.html', 'Как перестать бояться остаться одной: миф о неполноценности'),
    ('articles/pochemu-ya-ne-mogu-postroit-blizkie-otnosheniya-strakh-intimnosti-436a.html', 'Почему я не могу построить близкие отношения: страх интимности'),
    ('articles/kak-spravitsya-s-rasstavaniem-psikhologiya-i-strategii-preodoleniya-0920.html', 'Как справиться с расставанием: психология и стратегии преодоления'),
])}''')
pages['odinochestvo.html'] = page(
    'odinochestvo.html',
    'Психолог при одиночестве онлайн | Камила Золотова',
    'Психолог онлайн при одиночестве: разбираемся, что стоит за ощущением, что поговорить не с кем, и учимся сближаться с людьми. Знакомство 20 минут, консультация 5 000 ₽.',
    {'tag': 'Онлайн · для взрослых', 'h1': 'Психолог при одиночестве',
     'lead': 'Когда рядом люди, но всё равно одиноко, не с кем поговорить по-настоящему или трудно подпускать к себе близких. Разберёмся, что стоит за этим чувством, и найдём свой путь к близости.',
     'price': PRICE_LINE},
    od_body, faq=od_faq, photo='kamila-39.webp', preload_photo=True, ads=True,
    lead=('Страница "Одиночество"', OLD_HINT, 'Например: не с кем поговорить'),
    service=service_ld('Психолог при одиночестве онлайн', 'odinochestvo.html', 'Онлайн-консультации психолога при одиночестве и трудностях в близких отношениях.'))

# ---------------------------------------------------------------- Чувство вины (реклама)
vi_faq = [
    ('Чувство вины — это всегда плохо?', 'Нет. Вина, которая подсказывает, что вы задели близкого, помогает исправить ситуацию. Но бывает вина, которая не отпускает годами, возникает без причины или заставляет жить в долг перед всеми. Мы разбираемся, какая она у вас и что с ней делать.'),
    ('Почему я чувствую вину, даже когда ни в чём не виновата(виноват)?', 'Часто это привычка, сложившаяся в детстве: быть удобной(удобным), заботиться о других, не расстраивать. Вина становится фоном, который включается в ответ на любые просьбы, отказы и отдых. Это можно заметить и постепенно ослабить.'),
    ('Работаете ли вы онлайн?', 'Да, консультации проходят по видеосвязи из любого города. Нужны только интернет и тихое место на 50 минут.'),
    ('Когда стоит обратиться к другому специалисту?', 'Если подавленность сильная и долгая, пропали сон и аппетит или появляются мысли о том, что жить не хочется, важно обратиться к врачу. Если совсем тяжело прямо сейчас — позвоните по номеру 112 или в телефон доверия вашего города.'),
]
vi_body = who_block()
vi_body += section(f'''            <h2>Узнаёте себя?</h2>
            <p class="lp-sub">Вина часто звучит как «надо», «должна» и «опять я виновата», и со временем начинает управлять решениями.</p>
{cards([
    ('Извиняюсь за всё', 'Прошу прощения даже тогда, когда вины нет.'),
    ('Не могу отказать', 'Отказ вызывает вину, поэтому соглашаюсь и потом злюсь на себя.'),
    ('Вина за отдых', 'Когда отдыхаю или трачу время на себя, внутри звучит: «могла бы сделать больше».'),
    ('Вина перед близкими', 'Кажется, что я недостаточно делаю для родителей, детей, партнёра.'),
    ('Прокручиваю прошлое', 'Возвращаюсь к старым поступкам и не могу простить себя.'),
    ('Живу «в долг»', 'Чувствую себя в долгу перед всеми и не позволяю себе радоваться.'),
])}''', narrow=False)
vi_body += section(f'''            <h2>Как мы будем работать с чувством вины</h2>
            <div class="lp-text">
                <h3>Отделить настоящую вину от привычной</h3>
                <p>Смотрим, за что именно вы себя корите: был ли реальный поступок, которому нужны исправление и извинение, или вина стала привычным фоном без видимой причины.</p>
                <h3>Найти, откуда это «должна»</h3>
                <p>Часто вина тянется из детства и семейных правил: «хорошие девочки не злятся», «нужно заботиться обо всех». Мы замечаем эти правила и проверяем, нужны ли они вам сегодня.</p>
                <h3>Учиться заботиться и о себе тоже</h3>
                <p>Небольшие шаги: сказать «нет», отдохнуть без оправданий, попросить о помощи. Темп выбираете вы, без давления и обещаний «срочно изменить жизнь».</p>
            </div>
{CTA}''', alt=True)
vi_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: вы рассказываете, что происходит, и мы решаем, подходим ли друг другу.'),
    ('Разбираемся в чувстве вины', 'Выясняем, в каких ситуациях оно появляется и что вы при этом себе говорите.'),
    ('Пробуем по-новому', 'На встречах разбираем конкретные случаи, а между ними пробуем небольшие шаги в жизни.'),
    ('Закрепляем', 'Отмечаем, что получилось, и решаем, нужны ли ещё встречи.'),
])}''')
vi_body += section(f'''            <h2>Почитать</h2>
{links([
    ('articles/chuvstvo-viny-tormoz-vashikh-tseley-6009.html', 'Чувство вины — тормоз ваших целей: почему трудно остановиться'),
    ('articles/toksichnoe-chuvstvo-viny-kak-perestat-izvinyatsya-za-to-chto-vy-prosto-zhivete-0355.html', 'Токсичное чувство вины: как перестать извиняться за себя'),
    ('articles/tikhaya-agressiya-kak-podavlennoe-chuvstvo-viny-razrushaet-otnosheniya-s-blizkimi-65f1.html', 'Тихая агрессия: как подавленная вина разрушает отношения'),
])}''')
pages['chuvstvo-viny.html'] = page(
    'chuvstvo-viny.html',
    'Психолог при чувстве вины онлайн | Камила Золотова',
    'Психолог онлайн при чувстве вины: разбираемся, откуда оно берётся, когда вина настоящая, а когда привычная, и учимся заботиться о себе. Знакомство 20 минут, консультация 5 000 ₽.',
    {'tag': 'Онлайн · для взрослых', 'h1': 'Психолог при чувстве вины',
     'lead': 'Когда извиняешься за всё, не можешь отказать и чувствуешь себя в долгу перед всеми. Разберёмся, откуда берётся вина, и научимся отличать настоящую от привычной.',
     'price': PRICE_LINE},
    vi_body, faq=vi_faq, photo='kamila-39.webp', preload_photo=True, ads=True,
    lead=('Страница "Чувство вины"', OLD_HINT, 'Например: вина за отдых'),
    service=service_ld('Психолог при чувстве вины онлайн', 'chuvstvo-viny.html', 'Онлайн-консультации психолога при чувстве вины и трудностях с границами.'))

# ---------------------------------------------------------------- Психолог после расставания (реклама)
ra_faq = [
    ('Сколько длится боль после расставания?', 'Сроки у всех разные и зависят от отношений, обстоятельств и вашей жизни сейчас. Мы не торопим «отпустить», а даём вам прожить потерю бережно и без спешки.'),
    ('Стоит ли пытаться вернуть отношения?', 'Это решаете вы. Я не подталкиваю ни к возвращению, ни к окончательному разрыву: мы вместе смотрим на ситуацию ясно, и вы принимаете решение, с которым вам будет спокойнее.'),
    ('Работаете ли вы онлайн?', 'Да, консультации проходят по видеосвязи из любого города. Нужны только интернет и тихое место на 50 минут.'),
    ('Когда стоит обратиться к другому специалисту?', 'Если подавленность сильная и долгая, пропали сон и аппетит или появляются мысли о том, что жить не хочется, важно обратиться к врачу. Если совсем тяжело прямо сейчас — позвоните по номеру 112 или в телефон доверия вашего города.'),
]
ra_body = who_block()
ra_body += section(f'''            <h2>Узнаёте себя?</h2>
            <p class="lp-sub">Расставание или развод — это потеря, и со временем в ней нет «правильных» сроков.</p>
{cards([
    ('Прокручиваю разговор снова и снова', 'Мысли возвращаются к последним словам, и я ищу, что можно было сделать иначе.'),
    ('Хочется написать бывшему', 'Знаю, что не стоит, но тянет проверить страницу или написать.'),
    ('Пустота по вечерам', 'Привычный распорядок рухнул, и дома стало слишком тихо.'),
    ('Виню себя или его', 'Злость и вина сменяют друг друга, и я не могу остановиться.'),
    ('Страшно начинать заново', 'Кажется, что доверять и сближаться больше не получится.'),
    ('Не понимаю, как жить дальше', 'Планы были связаны с человеком, которого рядом больше нет.'),
])}''', narrow=False)
ra_body += section(f'''            <h2>Как мы будем работать после расставания</h2>
            <div class="lp-text">
                <h3>Пережить потерю без спешки</h3>
                <p>Расставание — это потеря, и ей нужно время. Мы не торопим вас «отпустить», а даём место чувствам: боли, злости, вине, облегчению.</p>
                <h3>Разобраться, что произошло</h3>
                <p>Смотрим на отношения без поиска виноватых: что в них было ценного, что не работало и чему вы научились.</p>
                <h3>Вернуть опору и планы</h3>
                <p>Постепенно возвращаем в жизнь то, что поддерживает: режим, людей, дела. И думаем о том, чего вы хотите дальше.</p>
            </div>
{CTA}''', alt=True)
ra_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: вы рассказываете, что происходит, и мы решаем, подходим ли друг другу.'),
    ('Разбираемся в том, что вы переживаете', 'Выясняем, что сейчас тяжелее всего, и формулируем, что вам нужно.'),
    ('Пробуем по-новому', 'На встречах разбираем конкретные ситуации, а между ними пробуем небольшие шаги в обычной жизни.'),
    ('Закрепляем', 'Отмечаем, что стало легче, и решаем, нужны ли ещё встречи.'),
])}''')
ra_body += section(f'''            <h2>Почитать</h2>
{links([
    ('articles/kak-spravitsya-s-rasstavaniem-psikhologiya-i-strategii-preodoleniya-0920.html', 'Расставание: психология и стратегии преодоления'),
    ('articles/emotsionalnye-kacheli-ili-lyubov-kak-otlichit-zavisimost-ot-privyazannosti-9443.html', 'Эмоциональные качели или любовь? Как отличить привязанность'),
    ('articles/kak-perestat-boyatsya-ostatsya-odnoy-mif-o-nepolnotsennosti-afef.html', 'Страх остаться одной: миф о неполноценности'),
])}''')
pages['rasstavanie.html'] = page(
    'rasstavanie.html',
    'Психолог после расставания или развода онлайн | Камила Золотова',
    'Психолог онлайн после расставания или развода: разбираемся, что вы переживаете, даём место чувствам и находим опору, чтобы двигаться дальше. Знакомство 20 минут, консультация 5 000 ₽.',
    {'tag': 'Онлайн · для взрослых', 'h1': 'Психолог после расставания или развода',
     'lead': 'Когда расставание или развод перевернули жизнь, трудно спать, думать о другом и представить, как жить дальше. Разберёмся, что с вами происходит, и найдём опору — в вашем темпе.',
     'price': PRICE_LINE},
    ra_body, faq=ra_faq, photo='kamila-39.webp', preload_photo=True, ads=True,
    lead=('Страница "Расставание"', OLD_HINT, 'Например: тяжело после развода'),
    service=service_ld('Психолог после расставания онлайн', 'rasstavanie.html', 'Онлайн-консультации психолога после расставания.'))

# ---------------------------------------------------------------- Психолог при перфекционизме (реклама)
pf_faq = [
    ('Перфекционизм — это плохо?', 'Стремление делать хорошо — не проблема. Трудности начинаются, когда «идеально» становится единственным допустимым результатом, а ошибка — поводом для самокритики.'),
    ('Смогу ли я остаться ответственной, если стану спокойнее?', 'Да. Мы не убираем ваши стандарты, а смотрим, какие из них вам полезны, а какие только изматывают.'),
    ('Работаете ли вы онлайн?', 'Да, консультации проходят по видеосвязи из любого города. Нужны только интернет и тихое место на 50 минут.'),
    ('Когда стоит обратиться к другому специалисту?', 'Если подавленность сильная и долгая, пропали сон и аппетит или появляются мысли о том, что жить не хочется, важно обратиться к врачу. Если совсем тяжело прямо сейчас — позвоните по номеру 112 или в телефон доверия вашего города.'),
]
pf_body = who_block()
pf_body += section(f'''            <h2>Узнаёте себя?</h2>
            <p class="lp-sub">Перфекционизм часто выглядит как достоинство, а на деле отнимает силы и радость.</p>
{cards([
    ('Не могу остановиться на «достаточно хорошо»', 'Переделываю по десять раз и всё равно вижу, что можно лучше.'),
    ('Страшно ошибиться', 'Из-за страха сделать неидеально откладываю важное.'),
    ('Хвалят, а я не верю', 'Достижения не радуют: всегда есть, чего не хватает.'),
    ('Внутренний критик', 'Голос в голове оценивает каждый мой шаг строже, чем любого другого человека.'),
    ('Усталость от «надо»', 'Силы уходят на то, чтобы соответствовать, и на себя их не остаётся.'),
    ('Сравниваю себя с другими', 'Кажется, что у всех получается легче и лучше.'),
])}''', narrow=False)
pf_body += section(f'''            <h2>Как мы будем работать с перфекционизмом</h2>
            <div class="lp-text">
                <h3>Увидеть правила, по которым вы живёте</h3>
                <p>«Нельзя ошибаться», «нужно быть лучшей», «похвалят только за результат». Замечаем их и проверяем, нужны ли они вам сегодня.</p>
                <h3>Снижать цену ошибки</h3>
                <p>Пробуем делать «достаточно хорошо» и смотрим, что происходит на самом деле. Небольшие шаги в обычной жизни, в вашем темпе.</p>
                <h3>Учиться отдыхать без вины</h3>
                <p>Находим способы останавливаться и заботиться о себе, не заслуживая это очередным результатом.</p>
            </div>
{CTA}''', alt=True)
pf_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: вы рассказываете, что происходит, и мы решаем, подходим ли друг другу.'),
    ('Находим правила и ловушки', 'Разбираем, где «надо идеально» мешает вам сильнее всего.'),
    ('Пробуем по-новому', 'На встречах разбираем конкретные случаи, а между ними пробуем небольшие шаги в жизни.'),
    ('Закрепляем', 'Отмечаем, что получилось, и решаем, нужны ли ещё встречи.'),
])}''')
pf_body += section(f'''            <h2>Почитать</h2>
{links([
    ('articles/perfektsionizm-i-trevoga.html', 'Перфекционизм и тревога: почему «хорошо» никогда не достаточно'),
    ('articles/sindrom-otlichnika-i-vechnoe-dolzhen-kak-vyyti-iz-zamknutogo-kruga-samonakazaniya-2b2b.html', 'Отличница и вечное «должна»: как выйти из круга самонаказания'),
    ('articles/chuvstvo-viny-tormoz-vashikh-tseley-6009.html', 'Чувство вины — тормоз ваших целей: почему трудно остановиться'),
])}''')
pages['perfektsionizm.html'] = page(
    'perfektsionizm.html',
    'Психолог при перфекционизме онлайн | Камила Золотова',
    'Психолог онлайн при перфекционизме: разбираемся, откуда берётся «надо идеально», и учимся быть довольной собой. Знакомство 20 минут, консультация 5 000 ₽.',
    {'tag': 'Онлайн · для взрослых', 'h1': 'Психолог при перфекционизме',
     'lead': 'Когда всё должно быть идеально, ошибки пугают, а отдых вызывает вину. Разберёмся, откуда берётся «надо лучше», и найдём способ жить спокойнее и быть довольной собой.',
     'price': PRICE_LINE},
    pf_body, faq=pf_faq, photo='kamila-39.webp', preload_photo=True, ads=True,
    lead=('Страница "Перфекционизм"', OLD_HINT, 'Например: всё переделываю по кругу'),
    service=service_ld('Психолог при перфекционизме онлайн', 'perfektsionizm.html', 'Онлайн-консультации психолога при перфекционизме.'))

# ---------- Для мужчин: отношения с женщиной ----------
mz_faq = [
    ('Мне неловко идти к психологу. Это нормально?', 'Да. Многим мужчинам непривычно обращаться за такой поддержкой. На первой встрече можно просто рассказать, что происходит, в своём темпе и своими словами. Подбирать "правильные" формулировки не нужно.'),
    ('Нужно ли приходить вдвоём с девушкой или женой?', 'Нет. Можно прийти одному и разобраться в своих реакциях, ожиданиях и решениях. Если партнёрша захочет, позже можно добавить встречу для пары (90 минут, 7&nbsp;800&nbsp;₽).'),
    ('Вы будете меня осуждать или искать виноватого?', 'Нет. Мы смотрим на то, что происходит между вами, и на то, как вы реагируете, а не на то, кто прав. Никто не становится "плохим".'),
    ('Вы поможете сохранить отношения?', 'Я не обещаю результат и не решаю за вас, оставаться ли вместе. Мы вместе смотрим на ситуацию ясно, разбираемся в чувствах, и вы принимаете решение, с которым вам будет спокойнее жить.'),
    ('Если вопрос деликатный, о нём можно говорить?', 'Да. На первой встрече вы сами решаете, о чём и насколько подробно рассказывать. Я спокойно отношусь к любым темам, связанным с отношениями и близостью, и не осуждаю.'),
    ('Как проходит онлайн-консультация и это конфиденциально?', 'Консультация идёт по видеосвязи: нужны тихое место и стабильный интернет. Содержание встреч остаётся между нами и не передаётся третьим лицам.'),
]
mz_body = section(f'''            <h2>Кто с вами работает</h2>
{cards([
    ('Магистр психологии', 'Консультирую больше шести лет, работаю с парами и с отдельными людьми.'),
    ('Семейный психолог', 'Профессиональная переподготовка по семейной психологии, 340 часов. <a href="obrazovanie.html">Дипломы и документы</a>'),
])}''', alt=True, narrow=False)
mz_body += section(f'''            <h2>Узнаёте себя?</h2>
            <p class="lp-sub">Трудности в отношениях бывают у всех. Повод обратиться к психологу — когда они повторяются и забирают силы.</p>
{cards([
    ('Ссоры с девушкой или женой', 'Начинается с мелочи, а заканчивается тем же спором. Непонятно, что сказать, чтобы стало спокойнее.'),
    ('Не понимаю, чего от меня хотят', 'Что бы вы ни сделали, выходит не так, а обсуждать это вслух непросто.'),
    ('Холод и молчание', 'Вы рядом, но будто далеко: разговоры сводятся к бытовому, обиды копятся.'),
    ('Недоверие и ревность', 'Мысли о том, что что-то не так, не отпускают, а проверки не успокаивают.'),
    ('Расставание', 'Тяжело отпустить: мысли возвращаются к одному и тому же, трудно сосредоточиться на работе и жизни.'),
    ('Не складываются отношения', 'Знакомства есть, а близость не получается, или после сближения хочется отдалиться.'),
])}''', narrow=False)
mz_body += section(f'''            <h2>Как я работаю</h2>
            <div class="lp-text">
                <h3>Без осуждения и поиска виноватого</h3>
                <p>Мы не выясняем, кто прав. Смотрим, что происходит между вами: на какие слова вы реагируете, что запускает ссоры и что остаётся несказанным.</p>
                <h3>О чувствах — без давления</h3>
                <p>Многим мужчинам непривычно говорить о чувствах. Подбирать красивые слова не нужно: сформулируем то, что происходит, в вашем темпе и без оценок.</p>
                <h3>Конкретно и по делу</h3>
                <p>Разбираем реальные ситуации из вашей жизни и пробуем другие способы разговаривать и просить о том, что вам нужно. Между встречами — небольшие задания в обычной жизни.</p>
                <h3>Решение остаётся за вами</h3>
                <p>Я не обещаю сохранить отношения и не подталкиваю ни к сближению, ни к расставанию. Смотрим на ситуацию ясно, чтобы вы приняли решение, которое подходит вам.</p>
            </div>
            <p class="lp-note">Если вопрос деликатный, на первой встрече вы сами решаете, о чём и насколько подробно говорить.</p>''', alt=True)
mz_body += section(f'''            <h2>Формат работы</h2>
            <div class="services-grid">
                <div class="service-card">
                    <h3>Индивидуальная консультация</h3>
                    <p>Разбираемся в ситуации, в своих реакциях и решениях. Подходит, если вы пока идёте один.</p>
                    <div class="service-price">5 000 ₽</div>
                    <ul class="service-features"><li>50 минут</li><li>Для взрослых</li><li>Онлайн, из любого города</li></ul>
                    <a href="#zapis" class="btn-service">Записаться</a>
                </div>
            </div>
            <p class="lp-note">Знакомство — 20 минут: расскажете, что происходит, и мы решим, как лучше работать. Если партнёрша захочет присоединиться, возможна консультация для пары (90 минут, 7&nbsp;800&nbsp;₽).</p>''', narrow=False)
mz_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Знакомство', '20 минут по видеосвязи: вы рассказываете, что беспокоит, и мы решаем, как лучше работать.'),
    ('Разбираемся в ситуации', 'Выясняем, как устроены ваши отношения и общение, и формулируем, что вы хотите изменить.'),
    ('Пробуем новое', 'На встречах разбираем конкретные ситуации, а между ними пробуем другие способы общаться.'),
    ('Подводим итоги', 'Смотрим, что оказалось полезным, и решаем, нужны ли ещё встречи.'),
])}''', alt=True)
mz_body += section(f'''            <h2>Почитать об отношениях</h2>
{links([
    ('articles/muzhchine-trudno-govorit-o-chuvstvah.html', 'Почему мужчине трудно говорить о чувствах'),
    ('psiholog-po-otnosheniyam.html#formats', 'Как выбрать между индивидуальной встречей и консультацией для пары'),
    ('articles/on-eto-spetsialno-kogda-my-prinimaem-sluchaynost-za-zloy-umysel-ed33.html', '"Он это специально": когда мы принимаем случайность за злой умысел'),
    ('articles/pochemu-ya-ne-mogu-postroit-blizkie-otnosheniya-strakh-intimnosti-436a.html', 'Почему я не могу построить близкие отношения: страх интимности'),
    ('articles/kak-spravitsya-s-rasstavaniem-psikhologiya-i-strategii-preodoleniya-0920.html', 'Как справиться с расставанием: психология и стратегии преодоления'),
    ('articles/tikhaya-agressiya-kak-podavlennoe-chuvstvo-viny-razrushaet-otnosheniya-s-blizkimi-65f1.html', 'Тихая агрессия: как подавленное чувство вины разрушает отношения'),
])}''')
pages['psiholog-dlya-muzhchin.html'] = page(
    'psiholog-dlya-muzhchin.html',
    'Психолог для мужчин онлайн: отношения с девушкой и женой | Камила Золотова',
    'Психолог для мужчин онлайн: ссоры, холод, недоверие, расставание. Спокойно и без осуждения. Знакомство 20 минут, далее 5 000 ₽.',
    {'tag': 'Для мужчин · онлайн', 'h1': 'Психолог для мужчин онлайн: отношения с женщиной',
     'lead': 'Ссоры с девушкой или женой, холод, недоверие, сомнения, быть ли вместе. Разберёмся спокойно и без осуждения: онлайн, из любого города.',
     'price': PRICE_LINE},
    mz_body, faq=mz_faq, photo='kamila-39.webp', preload_photo=True, ads=True,
    lead=('Страница "Для мужчин"', OLD_HINT, 'Например: ссоры с девушкой'),
    service=service_ld('Психолог для мужчин онлайн', 'psiholog-dlya-muzhchin.html', 'Онлайн-консультации психолога для мужчин: отношения с девушкой или женой, расставание, недоверие.'))

# ---------- Супервизия для психологов ----------
SV_PRICE_LINE = '<strong>2&nbsp;000&nbsp;₽ за 50&nbsp;минут</strong> · онлайн · индивидуально · справка о пройденных часах'
sv_faq = [
    ('Чем супервизия отличается от личной работы с психологом?', 'Супервизия — это разбор вашей профессиональной работы: случаев, сомнений и решений. Личные переживания мы обсуждаем только настолько, насколько они влияют на работу с клиентами. Личная работа с психологом — отдельная услуга.'),
    ('Для кого подходит супервизия?', 'Для психологов и консультантов: начинающих и практикующих, работающих в КПТ, EMDR (ДПДГ) или другом подходе. Если ваш подход далёк от моих, я честно скажу об этом при записи и подскажу, чем могу быть полезна.'),
    ('Как проходит встреча?', 'Онлайн по видеосвязи, индивидуально, 50 минут. Вы описываете случай или вопрос, мы разбираем его вместе: что происходит, какие есть варианты и какой шаг разумен дальше. Решение по случаю остаётся за вами.'),
    ('Сколько стоит и как часто встречаться?', '2&nbsp;000&nbsp;₽ за 50&nbsp;минут. Частоту выбираете вы: разово, по запросу или регулярно, например раз в две недели.'),
    ('Как быть с конфиденциальностью клиентов?', 'Случаи обсуждаются без данных, по которым клиента можно узнать: без имён, места работы и других подробностей. Содержание нашей работы я не передаю третьим лицам.'),
    ('Засчитаются ли часы для сертификации в ассоциации?', 'Я выдаю справку о пройденных часах супервизии. Я проводила более 100 часов супервизий, но не вхожу в списки супервизоров профессиональных ассоциаций, поэтому засчитает ли справку ваша ассоциация, нужно уточнить заранее.'),
]
sv_body = section(f'''            <h2>С чем приходят на супервизию</h2>
{cards([
    ('Трудный случай', 'Клиент в тупике, нет понимания, как продолжать, или хочется проверить свою концептуализацию.'),
    ('Сомнения в своих решениях', 'Правильно ли выбрана тактика, не упускаете ли что-то важное, как вести следующую встречу.'),
    ('Первые случаи в практике', 'Хочется опоры после обучения: с кем обсудить сомнения и как выстроить свою работу.'),
    ('Профессиональное напряжение', 'Усталость от работы и эмоциональная нагрузка, из-за которых тяжело держать рамку.'),
])}''', alt=True, narrow=False)
sv_body += section(f'''            <h2>Как проходит работа</h2>
{steps([
    ('Заявка', 'Вы оставляете контакт и коротко пишете, что хотите разобрать. Я отвечаю в течение суток и предлагаю время.'),
    ('Разбор случая', 'Вы описываете ситуацию без данных, по которым клиента можно узнать, и мы вместе смотрим, что в ней происходит.'),
    ('Варианты и следующий шаг', 'Обсуждаем, что можно попробовать: вопросы, приёмы, границы. Выбор остаётся за вами.'),
    ('Договорённости', 'Решаем, нужна ли следующая встреча и в каком ритме.'),
])}''')
sv_body += section(f'''            <h2>Кто ведёт супервизию</h2>
            <p><img src="images/psikholog-face-02.jpg" width="560" height="694" loading="lazy" alt="Камила Золотова — психолог, супервизор" style="width:100%;max-width:340px;height:auto;border-radius:16px;display:block;margin:0 auto 1.5rem"></p>
{cards([
    ('Магистр психологии, КПТ и EMDR', 'Консультирую больше шести лет, работаю в КПТ и EMDR (ДПДГ). <a href="obrazovanie.html">Дипломы и документы</a>'),
    ('Подготовка по супервизии', 'Сертификат SP Adriatika по рефлексивной супервизии: 180 часов обучения и 20 часов практики. Проведено более 100 часов супервизий. Выдаю справку о пройденных часах.'),
    ('Членство в ассоциации', 'Член АКПП (Ассоциация когнитивно-поведенческой психотерапии).'),
])}
{reviews([
    ('Спасибо Камиле за супервизорскую поддержку в КПТ-подходе. Это внимательная супервизия, помогающая яснее видеть рабочие ситуации и увереннее выстраивать свою практику.', 'Мария Г., B17.ru, декабрь 2025'),
])}''', alt=True, narrow=False)
sv_body += section(f'''            <h2>Формат и стоимость</h2>
            <div class="services-grid">
                <div class="service-card">
                    <h3>Индивидуальная супервизия</h3>
                    <p>Разбор рабочих случаев и вопросов практики. Для психологов и консультантов.</p>
                    <div class="service-price">2 000 ₽</div>
                    <ul class="service-features"><li>50 минут</li><li>Индивидуально</li><li>Онлайн, из любого города</li></ul>
                    <a href="#zapis" class="btn-service">Записаться</a>
                </div>
            </div>
            <p class="lp-note">Справку о пройденных часах супервизии выдаю. Супервизия не заменяет обучение, личную работу с психологом и сертификацию в ассоциации. Я не проверяю и не оцениваю вас, мы вместе разбираем ситуации.</p>''')
pages['superviziya.html'] = page(
    'superviziya.html',
    'Супервизия для психологов онлайн | Камила Золотова',
    'Индивидуальная онлайн-супервизия для психологов и консультантов: разбор рабочих случаев, КПТ и EMDR. 2 000 ₽ за 50 минут, справка о пройденных часах.',
    {'tag': 'Для психологов и консультантов · онлайн', 'h1': 'Супервизия для психологов онлайн',
     'lead': 'Разберём ваш рабочий случай: что в нём происходит, какие есть варианты и какой шаг разумен дальше. Индивидуально, без оценок и поиска ошибок. Результат не обещаю: решение по случаю остаётся за вами.',
     'price': SV_PRICE_LINE, 'cta': 'Записаться на супервизию', 'second_href': '#voprosy', 'second_text': 'Вопросы и ответы'},
    sv_body, faq=sv_faq, photo='psikholog-face-03.jpg', preload_photo=True,
    lead_kw={'note': 'Расскажите, что хотите разобрать, и я предложу время. Отвечу сама в течение суток. Стоимость — 2 000 ₽ за 50 минут.', 'adult': 'Мне есть 18 лет, и я понимаю, что супервизия платная'},
    lead=('Страница "Супервизия"', 'Напишите в одну строку, что хотите разобрать.'),
    service={'@type': 'Service', 'name': 'Супервизия для психологов онлайн', 'serviceType': 'Супервизия', 'description': 'Индивидуальная онлайн-супервизия для психологов и консультантов.',
             'url': SITE + 'superviziya.html', 'areaServed': 'Россия', 'availableChannel': {'@type': 'ServiceChannel', 'name': 'Онлайн, видеосвязь'},
             'provider': {'@type': 'Person', 'name': 'Камила Золотова', 'jobTitle': 'Психолог, магистр психологии', 'url': SITE + 'about.html'},
             'offers': {'@type': 'Offer', 'price': '2000', 'priceCurrency': 'RUB', 'description': 'Индивидуальная супервизия 50 минут'}})

for name, content in pages.items():
    with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as f:
        f.write(content)
    print('written', name, len(content))
