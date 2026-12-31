"""Only after publication: python scripts/ping_indexnow.py --send"""
import argparse
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
HOST = 'bolshoistore.ru'
BASE = 'https://' + HOST + '/'


def main():
    parser = argparse.ArgumentParser(description='Отправить опубликованные страницы в IndexNow')
    parser.add_argument('--send', action='store_true', required=True, help='Сайт уже опубликован')
    parser.parse_args()
    keyfile, = [f for f in ROOT.glob('*.txt') if re.fullmatch('[a-zA-Z0-9-]{8,128}',f.stem)
                and f.read_text(encoding='utf-8').strip() == f.stem]
    sitemap = (ROOT / 'sitemap.xml').read_bytes()
    urls = [loc.text for loc in ElementTree.fromstring(sitemap).iterfind('.//{*}loc')]
    if not 1 <= len(urls) <= 10000 or not all(url.startswith(BASE) for url in urls):
        raise SystemExit('Проверьте адреса и размер sitemap.xml')
    for name, expected in [(keyfile.name,keyfile.read_bytes()),('sitemap.xml',sitemap)]:
        with urlopen(BASE+name, timeout=20) as res:
            if res.read().splitlines() != expected.splitlines():
                raise SystemExit('Данные на сайте ещё отличаются от локальных. Отправка отменена.')
    payload = dict(host=HOST, key=keyfile.stem, keyLocation=BASE+keyfile.name, urlList=urls)
    req = Request('https://api.indexnow.org/indexnow', data=json.dumps(payload).encode(),
                  headers={'Content-Type':'application/json; charset=utf-8'})
    with urlopen(req, timeout=30) as res:
        if res.status not in (200, 202):
            raise SystemExit(f'Ответ IndexNow {res.status}')
        print(f'IndexNow HTTP {res.status}, отправлено адресов {len(urls)}')


if __name__ == '__main__':
    main()
