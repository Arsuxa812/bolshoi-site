"""Static contract and offline browser checks for the public pages."""
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

import pytest
from bs4 import BeautifulSoup
from playwright.sync_api import expect, sync_playwright
from protego import Protego

ROOT = Path(__file__).parent
BASE = 'https://bolshoistore.ru/'
SANDBOX = 'http://127.0.0.1:8731/'
SITEMAP = [e.text for e in ElementTree.parse(ROOT / 'sitemap.xml').iterfind('.//{*}loc')]


def read(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')


def test_discovery():
    demos = {'leather.html', 'revival_cases.html'}
    verification = {'googlef11e2186bd55f43c.html', 'yandex_d8b064ac542093f3.html'}
    content = {p.name for p in ROOT.glob('*.html')} - verification
    assert len(SITEMAP) == len(set(SITEMAP)) == 12
    assert {'geo-diff-lab.html', 'vk-mini-apps.html', 'sxo-audit.html'} <= content
    assert set(SITEMAP) == {BASE + ('' if p == 'index.html' else p) for p in content - demos}
    guide = re.findall(r'\]\((https://bolshoistore\.ru/[^)]*)\)', read('llms.txt'))
    assert BASE + 'services.json' in guide
    assert sorted(u for u in guide if not u.endswith(('.txt', '.json'))) == sorted(SITEMAP)
    robots = Protego.parse(read('robots.txt'))
    assert list(robots.sitemaps) == [BASE + 'sitemap.xml']
    for path in sorted(content):
        url = BASE + ('' if path == 'index.html' else path)
        page = BeautifulSoup(read(path), 'html.parser')
        if path in demos:
            assert 'noindex' in page.select_one('meta[name=robots]')['content']
        else:
            assert all(robots.can_fetch(url, agent) for agent in
                       ('GPTBot', 'OAI-SearchBot', 'YandexBot', 'Googlebot', 'ClaudeBot',
                        'PerplexityBot', 'ChatGPT-User', 'Bingbot', 'Claude-User', 'Claude-SearchBot'))
        assert len(page.select('script[src="studio.js"]')) == 1
        assert page.select_one('link[rel=canonical]')['href'] == url
        assert len(page.select('h1')) == 1
        assert len(page.select('[id]')) == len({x['id'] for x in page.select('[id]')})
        schema = json.loads(page.select_one('script[type="application/ld+json"]').string)
        assert schema['@context'] == 'https://schema.org'
        org, entity, *extra = schema['@graph']
        assert entity['provider']['@id'] == org['@id']
        assert entity['url'] == url
        assert entity['description'] == page.select_one('meta[name=description]')['content']
        faq_nodes = [item for item in extra if item['@type'] == 'FAQPage']
        if url in {BASE, BASE + 'vk-mini-apps.html', BASE + 'sxo-audit.html'} or page.select_one('#faq') or faq_nodes:
            assert len(faq_nodes) == 1
            faq = [(x['name'], x['acceptedAnswer']['text']) for x in faq_nodes[0]['mainEntity']]
            assert faq and faq == [(p.find_previous_sibling().text, p.text) for p in page.select('#faq h3 + p')]
            assert all(40 <= len(answer.split()) <= 60 for _, answer in faq)
        if url == BASE:
            assert [a['href'] for a in page.select('#cases a')] == [
                'geo-diff-lab.html', 'revival.html', 'horeca-ai.html']


def test_local_links():
    for path in ROOT.glob('*.html'):
        page = BeautifulSoup(read(path), 'html.parser')
        for node in page.select('[href],[src]'):
            url = urlsplit(urljoin(BASE + path.name, node.get('href') or node['src']))
            if url.scheme in {'tel', 'mailto'}:
                assert url.geturl() in {'tel:+79961765595', 'mailto:arsbuinakov@gmail.com'}
                continue
            if url.hostname in {'t.me', 'vk.ru', 'mc.yandex.ru'}:
                assert url.geturl().split('?')[0] in {
                    'https://t.me/Arsuxajayz', 'https://vk.ru/app55008539',
                    'https://mc.yandex.ru/watch/116275456'}
                continue
            assert url.hostname == 'bolshoistore.ru'
            file = url.path.lstrip('/') or 'index.html'
            assert (ROOT / file).is_file(), (path, file)
            if url.fragment:
                assert BeautifulSoup(read(file), 'html.parser').find(id=url.fragment), url


@pytest.fixture(scope='module')
def browser():
    with sync_playwright() as pw:
        instance = pw.chromium.launch()
        yield instance
        instance.close()


def serve_offline(route):
    url = route.request.url
    if not url.startswith(SANDBOX):
        return route.abort()
    route.fulfill(path=ROOT / urlsplit(url).path.lstrip('/'))


def watch_goals(page):
    page.add_init_script('''
        window.calls = [];
        window.ym = (...args) => window.calls.push(args);
    ''')


def goals(page):
    calls = page.evaluate('window.calls')
    assert all(len(call) == 3 and call[:2] == [116275456, 'reachGoal'] for call in calls)
    return [call[2] for call in calls]


@pytest.mark.parametrize('file', ['index.html', 'vk-mini-apps.html', 'sxo-audit.html'])
def test_link_goals(browser, file):
    page = browser.new_page(viewport={'width': 1280, 'height': 850})
    page.set_default_timeout(3500)
    page.route('**/*', serve_offline)
    watch_goals(page)
    page.goto(SANDBOX + file)
    page.evaluate("document.addEventListener('click', e => e.preventDefault(), true)")
    assert goals(page) == []
    page.locator('a.contact svg').first.click()
    assert goals(page) == ['tg_click', 'cta_click']
    if file == 'index.html':
        page.locator('#cases a h3').first.click()
        assert goals(page).count('case_open') == 1
    if file != 'sxo-audit.html':
        page.locator('a[data-case]').first.click()
        assert goals(page).count('case_open') == (2 if file == 'index.html' else 1)
    page.close()


@pytest.mark.parametrize('width', [360, 375, 1280])
@pytest.mark.parametrize('file', ['index.html', 'proverka-saita-dlya-ii.html'])
def test_report(browser, width, file):
    page = browser.new_page(viewport={'width': width, 'height': 850})
    page.set_default_timeout(3500)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    marker = '<img src=x onerror=alert(1)>'
    axes = {marker: 11, 'B': 12, 'C': 13, 'D': 14, 'E': 15}
    response = dict(score=65, axes=axes, issues=[marker], seo_score=74,
                    seo_axes={**axes, marker: 20}, seo_issues=[], report_id='a'*32,
                    llms_preview=marker)
    requests = []

    def router(route):
        path = urlsplit(route.request.url).path
        if path == '/api/geo/audit':
            requests.append((route.request.method, route.request.post_data_json))
            route.fulfill(json=response)
        else:
            serve_offline(route)

    page.route('**/*', router)
    watch_goals(page)
    page.goto(SANDBOX + file)
    page.fill('#domain', 'example.ru/path')
    page.click('#submit-audit')
    expect(page.locator('#status')).to_contain_text('без пути')
    assert not requests
    assert goals(page) == ['cta_click']
    page.fill('#domain', 'example.ru')
    page.click('#submit-audit')
    expect(page.locator('.axis')).to_have_count(10)
    assert requests == [('POST', {'url': 'example.ru', 'city': 'Екатеринбург'})]
    assert goals(page) == ['cta_click', 'cta_click', 'geo_check_start', 'geo_check_done']
    assert page.locator('.score-head b').all_text_contents() == ['74 / 100', '65 / 100']
    assert page.locator('#report img').count() == 0
    assert marker in page.inner_text('.report')
    assert page.text_content('#preview') == marker
    expect(page.locator('#pdf')).to_have_attribute('href', '/api/geo/pdf/'+'a'*32)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    for bad in [{'report_id': '../wrong'}, {'score': 99}, {'seo_axes': {}}, {'issues': None}]:
        previous = response.copy()
        response.update(bad)
        page.click('#submit-audit')
        expect(page.locator('#status')).to_contain_text('неполный')
        expect(page.locator('#report')).to_be_hidden()
        assert page.get_attribute('#pdf', 'href') is None
        response.update(previous)
    page.route('**/api/geo/audit', lambda route: route.fulfill(status=429, body=''))
    page.click('#submit-audit')
    expect(page.locator('#status')).to_contain_text('лимит')
    expect(page.locator('#submit-audit')).to_be_enabled()
    page.route('**/api/geo/audit', lambda route: route.abort())
    page.click('#submit-audit')
    expect(page.locator('#status')).to_contain_text('подключиться')
    expect(page.locator('#submit-audit')).to_be_enabled()
    assert goals(page)[4:] == ['cta_click', 'geo_check_start'] * 6
    page.evaluate("() => { window.ym = () => { throw Error('Analytics blocked'); }; }")
    page.route('**/api/geo/audit', lambda route: route.fulfill(json=response))
    page.click('#submit-audit')
    expect(page.locator('#report')).to_be_visible()
    assert not errors
    page.close()


@pytest.mark.parametrize('file', ['index.html', 'proverka-saita-dlya-ii.html'])
def test_public_counter_queue_offline(browser, file):
    """Emulate the public origin with all requests fulfilled locally, including tag.js."""
    context = browser.new_context(service_workers='block', offline=True)
    page = context.new_page()
    page.set_default_timeout(4000)
    requested = []
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def offline(route):
        req = route.request
        requested.append(req.url)
        if req.url == 'https://mc.yandex.ru/metrika/tag.js':
            return route.fulfill(content_type='application/javascript', body='/* offline */')
        if req.url.startswith(BASE):
            return route.fulfill(path=ROOT / urlsplit(req.url).path.lstrip('/'))
        return route.abort()

    try:
        context.route('**/*', offline)
        page.goto(BASE+file)
        page.evaluate("document.addEventListener('click', e => e.preventDefault(), true)")
        page.locator('.contact').click()
        queue = page.evaluate('ym.a.map(call => Array.from(call))')
        assert queue[0][:2] == [116275456, 'init']
        assert queue[0][2]['webvisor'] is False
        assert queue[1:] == [[116275456, 'reachGoal', k] for k in ('tg_click','cta_click')]
        assert requested.count('https://mc.yandex.ru/metrika/tag.js') == 1
        assert not errors
    finally:
        context.close()
