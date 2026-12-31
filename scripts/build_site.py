"""Compile static HTML, JSON-LD, Markdown and sitemap. No network access."""
import json
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

from catalogue import BASE, CORE, DATE, ORG, REGION, TG, VK, catalog, price_label
from faq import FAQ
from landings import PAGES, SHIRT

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
META = json.loads((HERE / 'pages.json').read_text(encoding='utf-8'))
META.update({name: (p['title'], p['description']) for name, p in PAGES.items()})
PUBLIC = {
    'index.html': [s['id'] for s in CORE],
    'geo-ekaterinburg.html': ['audit', 'files', 'turnkey'],
    'proverka-saita-dlya-ii.html': ['check', 'audit'],
    'geo-audit-saita.html': ['check', 'audit', 'files'],
    'sxo-audit.html': ['sxo', 'turnkey'],
    'vk-mini-apps.html': ['mini'],
    'ii-avtomatizaciya-biznesa.html': ['ai', 'revival'],
    'kp.html': ['revival', 'mini', 'turnkey'],
    'geo-dostavki-ekaterinburg.html': ['audit'],
    'geo-diff-lab.html': ['files'],
    'revival.html': ['revival'],
    'horeca-ai.html': ['ai']
}
ACTIVE = {s['id']: s for s in catalog()['services'] if s['status']=='available'}
EXTRA = [key for key in ACTIVE if key not in PUBLIC['index.html']]
LABS = ('revival', 'geo-diff-lab', 'horeca-ai')
CHECK = ('index', 'proverka-saita-dlya-ii')
UPDATED = f'<time datetime="{DATE}">{".".join(DATE.split("-")[::-1])}</time>'


def url(name):
    return BASE if name=='index.html' else BASE+name


def part(name):
    return (HERE/'parts'/(name+'.inc')).read_text(encoding='utf-8').strip()


def ref(identifier):
    return {'@id':identifier}


def graph(filename):
    title, desc = META[filename]
    address = url(filename)
    org = {'@type':['Organization','LocalBusiness'], '@id':ORG, 'name':'Bolshoi Studio',
           'url':BASE, 'sameAs':[BASE,TG], 'logo':BASE+'mark.svg',
           'telephone':'+7-996-176-55-95', 'email':'arsbuinakov@gmail.com',
           'founder':{'@type':'Person','name':'Арсений Буйнаков'},
           'address':{'@type':'PostalAddress','addressLocality':'Екатеринбург','addressCountry':'RU'},
           'areaServed':'Россия', 'contactPoint':{'@type':'ContactPoint','url':TG,
           'telephone':'+7-996-176-55-95','email':'arsbuinakov@gmail.com',
           'contactType':'Обсуждение проекта','availableLanguage':'ru'}}
    page = {'@type':'WebPage','@id':address+'#page','url':address,'name':title,
            'description':desc,'provider':ref(ORG),'dateModified':DATE,'inLanguage':'ru'}
    nodes = [org,page]
    if filename == 'index.html':
        nodes.append({
            '@type':'HowTo','@id':BASE+'#howto',
            'name':'Как проходит аудит и внедрение SEO, GEO и SXO',
            'step':[
                {'@type':'HowToStep','position':1,'name':'Экспресс-проверка','text':'Укажите домен сайта и получите технический отчёт по 6 слоям.'},
                {'@type':'HowToStep','position':2,'name':'Согласование плана','text':'Фиксируем список правок, срок и стоимость до старта работ.'},
                {'@type':'HowToStep','position':3,'name':'Внедрение','text':'Готовим файлы, разметку, правки страниц и цели Яндекс.Метрики.'},
                {'@type':'HowToStep','position':4,'name':'Повторный замер','text':'Проверяем индексацию, коды ответов и рост обращений в Метрике.'}
            ]
        })
        nodes.append({
            '@type':'Product','@id':BASE+'#product-turnkey',
            'name':'Пакет внедрения SEO, GEO и SXO под ключ',
            'description':'Полное техническое внедрение поиска, AI-видимости и конверсии на сайт клиента за 3–5 дней.',
            'brand':{'@type':'Brand','name':'Bolshoi Studio'},
            'offers':{
                '@type':'Offer','url':BASE+'sxo-audit.html',
                'priceCurrency':'RUB','price':'30000',
                'availability':'https://schema.org/InStock',
                'hasMerchantReturnPolicy':{
                    '@type':'MerchantReturnPolicy',
                    'applicableCountry':'RU',
                    'returnPolicyCategory':'https://schema.org/MerchantReturnFiniteReturnWindow',
                    'merchantReturnDays':14,
                    'returnMethod':'https://schema.org/ReturnByMail',
                    'refundType':'https://schema.org/FullRefund'
                }
            }
        })
    if filename in FAQ:
        questions = FAQ[filename]
        page['hasPart'] = ref(address+'#faq')
        nodes.append({'@type':'FAQPage','@id':address+'#faq','isPartOf':ref(page['@id']),
                      'mainEntity':[{'@type':'Question','name':q,
                      'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in questions],
                      'speakable':{'@type':'SpeakableSpecification',
                      'cssSelector':[f'#answer-{i+1}' for i in range(len(questions))]}})
    for key in PUBLIC.get(filename, []) + (EXTRA if filename=='index.html' else []):
        s = ACTIVE[key]
        sid, oid = BASE+'#service-'+key, BASE+'#offer-'+key
        page.setdefault('about', []).append(ref(sid))
        org.setdefault('makesOffer', []).append(ref(oid))
        offer = {'@type':'Offer','@id':oid,'seller':ref(ORG),'itemOffered':ref(sid),
                 'url':s['url'],'name':s['name'],'description':f"Стоимость {price_label(s)}. Срок {s['term']}."}
        if s['priceType']=='fixed':
            offer.update(priceCurrency='RUB',price=s['price'])
        elif s['price'] is not None:
            spec = {'@type':'PriceSpecification','priceCurrency':'RUB','minPrice':s['price']}
            if 'maxPrice' in s:
                spec['maxPrice'] = s['maxPrice']
            offer.update(priceSpecification=spec,priceCurrency='RUB')
        nodes.extend([{'@type':'Service','@id':sid,'name':s['name'],'description':s['description'],
                       'url':s['url'],'areaServed':'Россия','provider':ref(ORG),'offers':ref(oid)},offer])
    return {'@context':'https://schema.org','@graph':nodes}


def guide(full):
    if not full:
        lines = [
            '# Bolshoi Studio', '',
            '> Инженерная студия Арсения Буйнакова. '+REGION, '',
            f'Обновлено {DATE}. Телеграм: {TG}, телефон: +7 996 176-55-95, почта: arsbuinakov@gmail.com. Пн–Сб 10:00–20:00 МСК.',
            'Работаем по всем 6 направлениям поиска и конверсии: SEO, GEO, AEO, AIO, SXO и ACO.', '',
            '## Каталог и документация', '',
            f'- [Каталог услуг в JSON]({BASE}services.json): Машиночитаемый прайс всех услуг Bolshoi Studio в RUB.',
            f'- [Каталог для ИИ-агентов]({BASE}catalog.json): Актуальный перечень пакетов и сроков.',
            f'- [Подробная версия llms-full.txt]({BASE}llms-full.txt): Полные описания услуг, FAQ и проверок.',
            f'- [Написать Арсению в Телеграм]({TG}): Обсуждение задачи и оценка проекта.',
            f'- [Кейс TaKi_CRAFT во ВКонтакте]({VK}): Интерактивный конструктор вышивки и ковров на отдельном российском VPS.', '',
            '## Страницы студии', ''
        ]
        for name in PUBLIC:
            title, desc = META[name]
            lines.append(f"- [{title.split(' | ')[0]}]({url(name)}): {desc}")
        return '\n'.join(lines)+'\n'
    lines = ['# Bolshoi Studio', '', '> Инженерная студия Арсения Буйнакова. '+REGION, '',
             f'Обновлено {DATE}. [Написать Арсению в Телеграм]({TG}).',
             f'[Каталог услуг для ИИ-агентов]({BASE}services.json) · '+
             (f'[Краткая версия]({BASE}llms.txt)' if full else f'[Подробная версия]({BASE}llms-full.txt)'),
             '', '## Поиск и заявки', '',
             'SEO помогает найти страницы в Яндексе и Google. GEO готовит проверяемые материалы для Алисы, ChatGPT и Perplexity. AEO даёт прямые ответы на вопросы клиентов. AIO связывает сведения о компании и услугах. SXO охватывает путь от клика до заявки. ACO делает каталог доступным ИИ-агентам.',
             '', '## Условия прямого заказа', '']
    for key, s in ACTIVE.items():
        if key == EXTRA[0]:
            if not full:
                break
            lines += ['', '## Дополнительные услуги по запросу', '', 'Диапазоны служат ориентиром. Итоговую смету согласуем по задаче.', '']
        terms = ('стоимость и срок по согласованию' if s['priceType']=='quote' else
                 f"{price_label(s)} · {s['term']}")
        lines.append(f"- **{s['name']}** · {terms}." +
                     (' '+s['description'] if full else ''))
        if full and key not in EXTRA:
            lines.append('  Проверка результата. '+s['measurement'])
    lines += ['', 'Для оценки проекта пришлите ссылку и опишите задачу. Стоимость и срок согласуем до начала работ. В каталоге позиции со статусом «в разработке» (planned) пока недоступны для заказа.',
              '', '## TaKi_CRAFT', '',
              f'[Конструктор вышивки и ковров во ВКонтакте]({VK}) работает на отдельном виртуальном сервере в России. Покупатель загружает эскиз и примеряет рисунок на изделии. Мастер отслеживает заявки в журнале.',
              '', '## Страницы студии', '']
    for name in PUBLIC:
        title, desc = META[name]
        lines.append(f"- [{title.split(' | ')[0]}]({url(name)})"+(' '+desc if full else ''))
    if full:
        lines += ['', '## Вопросы клиентов']
        for pairs in FAQ.values():
            for question, answer in pairs:
                lines += ['', '### '+question, '', answer]
    return '\n'.join(lines)+'\n'


def rate_table(keys):
    rows = []
    for key in keys:
        item = ACTIVE[key]
        name = escape(item['name'])
        link = item['url'].removeprefix(BASE)
        if key not in EXTRA:
            name = f'<a href="{link}">{name}</a>'
        terms = (f'<span data-price="{key}">{price_label(item)}</span><span data-term="{key}">{item["term"]}</span>'
                 if item['priceType']!='quote' else f'<span data-price="{key}" data-term="{key}">по согласованию</span>')
        rows.append(f"""<tr data-service="{key}">
  <th scope="row">{name}</th>
  <td>{terms}</td>
  <td>{item['description']}</td><td>{item['measurement']}</td>
</tr>""")
    return ('<table class="rates"><thead><tr><th>Услуга</th><th>Стоимость и срок</th>'
            '<th>Что входит</th><th>Как проверяем</th></tr></thead><tbody>\n' +
            '\n'.join(rows) + '\n</tbody></table>')


def prices(name):
    extra = ''
    if name == 'index.html':
        extra = ('<details id="custom"><summary>Дополнительные услуги по запросу</summary>'
                 '<p>Цены указаны для оценки бюджета. Итоговую смету согласуем по задаче.</p>'
                 +rate_table(EXTRA)+'</details>')
    return f"""<section class="block pricing screen-only" id="services">
<div class="section-head"><h2>Состав работ и цены</h2><p class="tiny">Обновлено {UPDATED}</p></div>
{rate_table(PUBLIC[name])}
{extra}
</section>"""


def render_main(name):
    stem = Path(name).stem
    cls = 'wrap lab' if stem in LABS else 'wrap offer' if stem=='kp' else 'wrap'
    body = PAGES[name]['body'] if name in PAGES else part(stem)
    body = body.replace('{{checker}}',part('checker')).replace('{{cases}}',part('cases'))
    body = body.replace('{{illustration}}',SHIRT)
    if name == 'vk-mini-apps.html':
        body = body.replace('{price}',price_label(ACTIVE['mini'])).replace('{term}',ACTIVE['mini']['term'])
    if '{{prices}}' in body:
        body = body.replace('{{prices}}',prices(name))
    else:
        body += '\n'+prices(name)
    if name in FAQ:
        body += '\n<section class="block" id="faq"><h2>Частые вопросы</h2>'
        for i, (q,a) in enumerate(FAQ[name], 1):
            body += f'\n<div class="qa"><h3>{escape(q)}</h3><p class="faq-answer" id="answer-{i}">{escape(a)}</p></div>'
        body += '\n</section>'
    if stem!='kp':
        body += f"""<section class="block next-step">
  <div><h2>Обсудим вашу задачу</h2><p>Пришлите ссылку на сайт или сообщество и опишите, что должен сделать клиент.</p></div>
  <a class="action" href="{TG}">Написать Арсению ↗</a>
</section>"""
    return f'{part("header")}\n<main class="{cls}">\n{body}\n</main>\n{part("footer")}'

# Load analytics only on the public host. Keep visitor inputs out of session replay.
COUNTER = """<script>
if (['bolshoistore.ru','www.bolshoistore.ru'].includes(location.hostname)) {
  window.ym = window.ym || function(){ (window.ym.a = window.ym.a || []).push(arguments); };
  window.ym.l = Date.now();
  const tag = document.createElement('script');
  tag.async = true;
  tag.src = 'https://mc.yandex.ru/metrika/tag.js';
  document.head.appendChild(tag);
  ym(116275456, 'init', {clickmap:true, trackLinks:true, accurateTrackBounce:true, webvisor:false});
}
</script>"""
PIXEL = '<noscript><img src="https://mc.yandex.ru/watch/116275456" alt="" width="1" height="1" style="position:absolute;left:-9999px"></noscript>'


def html(name):
    stem = Path(name).stem
    title, desc = map(escape, META[name])
    address = url(name)
    styles, scripts = ['studio'], ['studio']
    extra, pixel = '', ''
    if name not in PUBLIC:
        styles = []
        extra = '<meta name="robots" content="noindex">\n'+part(stem+'-style')
        if stem=='revival_cases':
            extra = """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' 'unsafe-inline'; img-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">\n"""+extra
        body = part(stem)
    else:
        body = render_main(name)
        if stem in LABS:
            styles.append(stem)
            scripts.append(stem)
        elif stem in CHECK:
            scripts.append('audit')
        elif name in PAGES:
            styles.append('landings')
    if stem!='revival_cases':
        counter = COUNTER if stem in (*CHECK, 'leather', 'revival', 'horeca-ai') else COUNTER.replace('webvisor:false', 'webvisor:true')
        extra += '\n'+counter
        pixel = PIXEL
    assets = '\n'.join([f'<link rel="stylesheet" href="{s}.css">' for s in styles]+
                       [f'<script src="{s}.js" defer></script>' for s in scripts])
    schema = json.dumps(graph(name), ensure_ascii=False, indent=2).replace('<',r'\u003c')
    document = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{address}">
<meta property="og:url" content="{address}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:locale" content="ru_RU">
<meta property="og:site_name" content="Bolshoi Studio">
<meta property="og:image" content="{BASE}og-cover.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="mark.svg" type="image/svg+xml">
<link rel="alternate" type="application/json" title="Каталог услуг" href="services.json">
{extra}
{assets}
<script type="application/ld+json">{schema}</script>
</head>
<body>
{pixel}
{body}
</body>
</html>
"""
    return "\n".join(line.rstrip() for line in document.splitlines()) + "\n"


def build():
    files = {name:html(name) for name in META}
    cat_data = catalog()
    files['services.json'] = json.dumps(cat_data, indent=2, ensure_ascii=False)+'\n'
    files['catalog.json'] = json.dumps({**cat_data, 'items': [s for s in cat_data['services'] if s.get('price') is not None]}, indent=2, ensure_ascii=False)+'\n'
    files['llms.txt'], files['llms-full.txt'] = guide(False), guide(True)
    tree = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for name in PUBLIC:
        entry = ET.SubElement(tree, 'url')
        ET.SubElement(entry, 'loc').text = url(name)
        ET.SubElement(entry, 'lastmod').text = DATE
    ET.indent(tree)
    files['sitemap.xml'] = ET.tostring(tree, encoding='unicode', xml_declaration=True)+'\n'
    for name, text in files.items():
        (ROOT/name).write_text(text, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    build()
