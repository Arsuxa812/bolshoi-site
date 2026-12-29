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
    assert len(SITEMAP) == len(set(SITEMAP)) == 11
    assert BASE + 'geo-diff-lab.html' in SITEMAP
    guide = re.findall(r'\]\((https://bolshoistore\.ru/[^)]*)\)', read('llms.txt'))
    assert sorted(guide) == sorted(SITEMAP)
    robots = Protego.parse(read('robots.txt'))
    assert list(robots.sitemaps) == [BASE + 'sitemap.xml']
    for url in SITEMAP:
        assert url.startswith(BASE)
        assert all(robots.can_fetch(url, agent) for agent in
                   ('GPTBot', 'OAI-SearchBot', 'YandexBot', 'Googlebot', 'ClaudeBot', 'PerplexityBot'))
        page = BeautifulSoup(read(url.removeprefix(BASE) or 'index.html'), 'html.parser')
        assert page.select_one('link[rel=canonical]')['href'] == url
        assert len(page.select('h1')) == 1
        assert len(page.select('[id]')) == len({x['id'] for x in page.select('[id]')})
        schema = json.loads(page.select_one('script[type="application/ld+json"]').string)
        assert schema['@context'] == 'https://schema.org'
        org, entity, *extra = schema['@graph']
        assert entity['provider']['@id'] == org['@id']
        assert entity['url'] == url
        assert entity['description'] == page.select_one('meta[name=description]')['content']
        if url == BASE:
            faq = [(x['name'], x['acceptedAnswer']['text']) for x in extra[0]['mainEntity']]
            assert faq == [(d.summary.text, d.p.text) for d in page.select('#faq details')]
            assert [a['href'] for a in page.select('#cases a')] == [
                'geo-diff-lab.html', 'revival.html', 'horeca-ai.html']


def test_local_links():
    for path in ROOT.glob('*.html'):
        page = BeautifulSoup(read(path), 'html.parser')
        for node in page.select('[href],[src]'):
            url = urlsplit(urljoin(BASE + path.name, node.get('href') or node['src']))
            if url.hostname == 't.me':
                assert url.path == '/Arsuxajayz'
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


@pytest.mark.parametrize('width', [375, 1280])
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
            route.fulfill(path=ROOT / path.lstrip('/'))

    page.route('**/*', router)
    page.goto(SANDBOX + file)
    page.fill('#domain', 'example.ru/path')
    page.click('#submit-audit')
    expect(page.locator('#status')).to_contain_text('без пути')
    assert not requests
    page.fill('#domain', 'example.ru')
    page.click('#submit-audit')
    expect(page.locator('.axis')).to_have_count(10)
    assert requests == [('POST', {'url': 'example.ru', 'city': 'Екатеринбург'})]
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
    assert not errors
    page.close()
