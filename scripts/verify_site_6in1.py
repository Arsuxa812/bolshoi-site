"""Offline release checks. Read only. No requests to the site, analytics or IndexNow."""
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "work" / "deps"))
import html5lib
from bs4 import BeautifulSoup
from protego import Protego
import build_site as site
from catalogue import DATE, catalog, price_label

BASE = "https://bolshoistore.ru/"
ORG = BASE + "#organization"
TG = "https://t.me/Arsuxajayz"
VK = "https://vk.ru/app55008539"
PIXEL = "https://mc.yandex.ru/watch/116275456"
PRIVATE = {"leather.html", "revival_cases.html"}
CONFIRM = {"googlef11e2186bd55f43c.html", "yandex_d8b064ac542093f3.html"}
LANDINGS = {"vk-mini-apps.html", "sxo-audit.html"}
FAQ_REQUIRED = LANDINGS | {"index.html", "geo-ekaterinburg.html", "geo-audit-saita.html",
                           "proverka-saita-dlya-ii.html", "ii-avtomatizaciya-biznesa.html"}
AGENTS = ("YandexBot", "Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User",
          "PerplexityBot", "Claude-SearchBot", "Claude-User")
UNBOUND = re.compile(r"\d\s*(?:(?:тыс\.?\s*)?(?:₽|руб(?:\.|лей|ля|ль)?\b|RUB\b)|"
                     r"(?:рабочих\s+)?(?:день|дня|дней|недел[юьи])\b)", re.I)


def check(valid, note):
    if not valid:
        raise ValueError(note)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8-sig")


def parse_json(raw):
    def pairs(items):
        data = dict(items)
        check(len(data) == len(items), "повтор ключа в JSON")
        return data

    def reject(value):
        raise ValueError(f"недопустимое число JSON {value}")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=reject)


def one(page, selector):
    nodes = page.select(selector)
    check(len(nodes) == 1, f"{selector} найдено {len(nodes)}, ожидается 1")
    return nodes[0]


def canonical(name):
    return BASE if name == "index.html" else BASE + name


def verify_link(referrer, link, pages):
    check(link and link.strip() == link and "\\" not in link, f"неверная ссылка {link!r}")
    target = urlsplit(urljoin(canonical(referrer), link))
    if target.netloc != "bolshoistore.ru":
        check(link in {TG, VK, PIXEL}, f"неизвестный внешний адрес {link}")
        return
    check(target.scheme == "https", f"протокол {link}")
    name = unquote(target.path).lstrip("/") or "index.html"
    path = (ROOT / name).resolve()
    check(path.is_relative_to(ROOT) and path.is_file() and path.relative_to(ROOT).as_posix() == name,
          f"битая ссылка {link}")
    if target.fragment and name.endswith(".html"):
        check(name in pages and pages[name].find(id=unquote(target.fragment)), f"нет якоря {link}")


def check_catalog(pages):
    raw = parse_json(read("services.json"))
    check(raw == catalog(), "services.json отличается от утверждённого каталога")
    check(raw["provider"]["@id"] == ORG and raw["provider"]["contact"] == TG, "поставщик услуг")
    rows = raw["services"]
    items = {s["id"]: s for s in rows}
    core = {"check", "audit", "files", "turnkey", "sxo", "mini", "revival", "ai"}
    check(len(items) == len(rows) and core <= items.keys(), "состав услуг")
    for key, s in items.items():
        check(key and all(s[k].strip() for k in ("name", "description", "term", "priceType", "orderMethod")),
              f"{key} не заполнены сведения об услуге")
        check(s["currency"] == "RUB" and (s["price"] is None or
              (type(s["price"]) is int and s["price"] >= 0)), f"{key} валюта или цена")
        if s["status"] == "planned":
            check(s["orderUrl"] is None and s["price"] is None and s["priceType"] == "unavailable",
                  f"{key} направление в разработке доступно для заказа")
            continue
        check(s["status"] == "available" and s["priceType"] in {"quote", "range", "fixed", "from"},
              f"{key} статус и тип цены")
        check((s["price"] is None) == (s["priceType"] == "quote"), f"{key} договорная цена")
        if s["priceType"] == "range":
            check(type(s["maxPrice"]) is int and s["maxPrice"] >= s["price"], f"{key} диапазон цен")
        check(s["orderUrl"] == (s["url"] if key == "check" else TG), f"{key} способ заказа")
        for value in s.values():
            if isinstance(value, str) and value.startswith("https://"):
                verify_link("services.json", value, pages)
    return items


def check_prices(name, page, items, meta):
    rows = page.select("tr[data-service]")
    expected = site.PUBLIC.get(name, []) + (site.EXTRA if name == "index.html" else [])
    check([r['data-service'] for r in rows] == expected, "набор или порядок тарифов")
    for row in rows:
        key = row["data-service"]
        check(key in items, f"нет услуги {key}")
        item = items[key]
        check(one(row,'th').get_text(strip=True)==item['name'], f"{key} название услуги")
        cells = row.select('td')
        check(len(cells)==3 and cells[1].get_text(strip=True)==item['description'] and
              cells[2].get_text(strip=True)==item['measurement'], f"{key} состав и критерий")
        for attr in ("data-term", "data-price"):
            check(one(row, f"[{attr}]")[attr] == key, f"{key} другая услуга в {attr}")
    # Remove verified labels from a copy, then catch unbound amounts even across inline tags.
    body = BeautifulSoup(str(page.body), "html.parser")
    if name == "leather.html":
        for tag in body.select("#itemsGrid button[data-price], #leatherChips [data-add], #priceVal"):
            tag.decompose()
    for tag in body.select("[data-price], [data-term]"):
        price = "data-price" in tag.attrs
        key = tag["data-price" if price else "data-term"]
        check(key in items, f"неизвестная услуга {key}")
        label = price_label(items[key]) if price else items[key]["term"]
        check(" ".join(tag.text.split()) == " ".join(label.split()), f"{key} {tag.text!r}, ожидается {label}")
        tag.replace_with(" • ")
    copy = " ".join([body.get_text(" ", strip=True), *meta])
    stray = UNBOUND.search(copy)
    if stray:
        raise ValueError(f"цена или срок вне каталога {copy[max(0, stray.start()-24):stray.end()+20]}")
    check(all(handle == "@Arsuxajayz" for handle in re.findall(r"@[\w.]+", copy)),
          "посторонний контакт")
    check(not re.search(r"\bбот(?:а|ов|ы|у|ом|ами|е|ам|ах)?\b", copy, re.I), "запрещённое слово в предложении")


def check_graph(name, page, description):
    raw = parse_json(one(page, 'script[type="application/ld+json"]').string)
    check(raw["@context"] == "https://schema.org", "контекст JSON-LD")
    graph = raw["@graph"]
    org = [n for n in graph if n.get("@id") == ORG]
    check(len(org) == 1 and {"Organization", "LocalBusiness"} <= set(org[0]["@type"]), "организация")
    check({TG, BASE} <= set(org[0]["sameAs"]) and org[0]["address"]["addressLocality"] == "Екатеринбург",
          "контакты или регион")
    check(any(n.get("url") == canonical(name) and n.get("description") == description for n in graph),
          "описание или адрес страницы в JSON-LD")
    services = [n for n in graph if n["@type"] == "Service"]
    if name not in PRIVATE:
        check(services and any(n.get("offers") for n in services), "отсутствуют услуги или предложения")
    for node in services:
        check(node["provider"]["@id"] == ORG, "связь услуги и организации")
    faq = [n for n in graph if n["@type"] == "FAQPage"]
    questions = page.select("#faq h3")
    check(bool(questions) == bool(faq) and len(faq) <= 1, "FAQPage не соответствует странице")
    if name in FAQ_REQUIRED:
        check(questions and page.select("table thead th") and page.find("time", datetime=DATE),
              "отсутствует FAQ, таблица или дата")
    if questions:
        answers = []
        selectors = []
        for heading in questions:
            p = heading.find_next_sibling()
            check(p and p.name == "p" and p.get("id"), "после вопроса нужен абзац с id")
            text = p.get_text().strip()
            count = len(text.split())
            check(40 <= count <= 60, f"FAQ {p['id']} содержит {count} слов")
            answers.append((heading.get_text().strip(), text))
            selectors.append("#" + p["id"])
        entries = [(q["name"], q["acceptedAnswer"]["text"]) for q in faq[0]["mainEntity"]]
        check(answers == entries, "видимые ответы расходятся с FAQPage")
        speech = faq[0]["speakable"]
        check(speech["@type"] == "SpeakableSpecification" and speech["cssSelector"] == selectors,
              "неверный список речевых ответов")
    check(raw == site.graph(name), "JSON-LD отличается от данных страницы и каталога")
    return len(questions)


def check_page(name, page, pages, items, seen):
    source = read(name)
    parser = html5lib.HTMLParser()
    parser.parse(source)
    check(not parser.errors, f"HTML5 {parser.errors[:3]}")
    check(page.html.get("lang") == "ru" and one(page, "h1").get_text(strip=True), "язык или H1")
    ids = [tag["id"] for tag in page.select("[id]")]
    check(len(set(ids)) == len(ids) and all(ids), "дубли или пустые id")
    title = one(page, "head title").text.strip()
    desc = one(page, 'head meta[name="description"]')["content"].strip()
    for kind, value in (("title", title), ("description", desc)):
        key = kind, value.casefold()
        check(value and key not in seen, f"пустой или повторный {kind} {seen.get(key, '')}")
        seen[key] = name
    url = canonical(name)
    check(one(page, 'head link[rel="canonical"]')["href"] == url, "canonical")
    check(bool(page.select('meta[name=robots][content*="noindex" i]')) == (name in PRIVATE), "noindex")
    og = {k: one(page, f'head meta[property="og:{k}"]')["content"].strip()
          for k in ("title", "description", "url", "type", "image")}
    check(all(og.values()) and og["url"] == url and og["description"] == desc, "OpenGraph")
    verify_link(name, og["image"], pages)
    for img in page.select("img"):
        check("alt" in img.attrs and all(re.fullmatch(r"[1-9]\d*", img.get(k, "")) for k in ("width", "height")),
              f"alt или размеры изображения {img.get('src')}")
    for attr in ("href", "src", "poster", "action", "formaction"):
        for tag in page.select(f"[{attr}]"):
            if tag.get("id") == "audit-form" and attr == "action":
                check(tag[attr] == "/api/geo/audit" and tag["method"].lower() == "post", "адрес проверки")
            else:
                verify_link(name, tag[attr], pages)
    for tag in page.select("[srcset]"):
        for candidate in tag["srcset"].split(","):
            verify_link(name, candidate.split()[0], pages)
    if name not in PRIVATE:
        check(page.select('script[src="studio.js"]') and "116275456" in source, "Метрика")
        check(page.find('time', datetime=DATE), "видимая дата")
        check(LANDINGS <= {a["href"] for a in page.select("footer a[href]")}, "ссылки в подвале")
        check(page.find("a", href=TG), "контакт в Телеграме")
    if name == "vk-mini-apps.html":
        check(page.find("a", href=VK) and page.select("#taki"), "публичный пример TaKi_CRAFT")
    if name == "index.html":
        paths = {urlsplit(a["href"]).path for a in page.select("main a[href]")}
        check(LANDINGS <= paths, "нет переходов с главной на посадочные")
    check_prices(name, page, items, [title, desc, og["title"], og["description"]])
    count = check_graph(name, page, desc)
    check(source==site.html(name), "расхождение с исходным шаблоном, проверьте изменения и пересоберите")
    return count


def check_discovery(pages):
    public = {canonical(name) for name in pages if name not in PRIVATE}
    xml = ET.fromstring(read("sitemap.xml"))
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    check(xml.tag == ns + "urlset", "корень sitemap.xml")
    urls = [e.findtext(ns + "loc") for e in xml]
    check(set(urls) == public and len(urls) == len(public), f"sitemap.xml {set(urls) ^ public} или дубли")
    for e in xml:
        stamp = date.fromisoformat(e.findtext(ns + "lastmod"))
        check(e.tag == ns + "url" and stamp == date.fromisoformat(DATE),
              f"sitemap.xml {e.findtext(ns + 'loc')} дата {stamp}")
    text = read("robots.txt")
    rules = Protego.parse(text)
    check(list(rules.sitemaps) == [BASE + "sitemap.xml"], "robots.txt Sitemap")
    check("Clean-param: utm_source&utm_medium&utm_campaign&yclid&gclid /" in text.splitlines(),
          "robots.txt Clean-param")
    check("Allow: /" in text.splitlines(), "robots.txt Allow")
    agents = re.findall(r"^User-agent:\s*(\S+)", text, re.M | re.I)
    for bot in AGENTS:
        check(bot in agents and all(rules.can_fetch(url, bot) for url in public | {BASE + "services.json", BASE + "llms.txt", BASE + "llms-full.txt"}),
              f"robots.txt {bot}")
    for full, name in enumerate(("llms.txt", "llms-full.txt")):
        guide = read(name)
        check(guide.strip() == site.guide(bool(full)).strip(), f"{name} отличается от эталона")
        links = set(re.findall(r"\]\(([^)]+)\)", guide))
        check(public | {BASE + "services.json", TG} <= links, f"{name} пропущены ссылки")
        check("TaKi_CRAFT" in guide and "Екатеринбург" in guide, f"{name} кейс или регион")
        for link in links:
            verify_link(name, link, pages)
    keys = [p for p in ROOT.glob("*.txt") if re.fullmatch(r"[a-zA-Z0-9-]{8,128}", p.stem)
            and p.name != "llms-full.txt" and read(p.name).strip() == p.stem]
    check(len(keys) == 1 and (ROOT / "scripts/ping_indexnow.py").is_file(), "IndexNow ключ или скрипт")
    return len(urls)


def main():
    check(read("googlef11e2186bd55f43c.html").strip() == "google-site-verification: googlef11e2186bd55f43c.html",
          "подтверждение Google")
    check(BeautifulSoup(read("yandex_d8b064ac542093f3.html"), "html.parser").body.get_text(strip=True)
          == "Verification: d8b064ac542093f3", "подтверждение Яндекса")
    names = {path.name for path in ROOT.glob("*.html")} - CONFIRM
    check(names == set(site.META), "разница между HTML и списком страниц")
    check(FAQ_REQUIRED | PRIVATE | {"geo-dostavki-ekaterinburg.html", "geo-diff-lab.html", "kp.html",
                                     "revival.html", "horeca-ai.html"} <= names, "неполный набор HTML")
    pages = {name: BeautifulSoup(read(name), "html.parser") for name in sorted(names)}
    items = check_catalog(pages)
    seen, errors, count = {}, [], 0
    for name, page in pages.items():
        try:
            count += check_page(name, page, pages, items, seen)
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as err:
            errors.append(f"{name} {err}")
    check(not errors, "\n".join(errors))
    urls = check_discovery(pages)
    print(f"OK | HTML и JSON-LD {len(pages)} | подтверждения {len(CONFIRM)} | FAQ {count} | "
          f"каталог {len(items)} (доступно {len(site.ACTIVE)}) | sitemap {urls} | robots, llms, IndexNow | "
          "битых внутренних ссылок и расхождений в ценах, сроках и контактах не найдено")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError, KeyError, AttributeError, IndexError, ET.ParseError) as exc:
        sys.exit(f"ОШИБКА | {exc}")

