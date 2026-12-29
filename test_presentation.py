"""Run with python -m pytest -q test_presentation.py. Rebuild PDF by running this file."""
from collections.abc import Iterator
from io import BytesIO
from pathlib import Path
import re
import csv

import pytest
from playwright.sync_api import Browser, Page, expect, sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
PDF = ROOT / "Bolshoi_KP_2027.pdf"


def print_offer(browser: Browser) -> bytes:
    page = browser.new_page(viewport={"width": 794, "height": 1123})
    page.goto((ROOT / "kp.html").as_uri())
    page.emulate_media(media="print")
    page.evaluate("document.fonts.ready")
    assert page.locator("article").evaluate_all(
        "pages => pages.length===2 && pages.every(p=>p.scrollHeight<=1123 && p.scrollWidth<=795)"
    )
    data = page.pdf(print_background=True, prefer_css_page_size=True)
    page.close()
    return data


def check_copy(content: str) -> None:
    assert not re.search(r"[a-z–—]|\bбот|\?{3}|�", content, re.I)


def check_pdf(data: bytes) -> list[str]:
    reader = PdfReader(BytesIO(data))
    assert len(reader.pages) == 2
    for page in reader.pages:
        assert abs(float(page.mediabox.width)-595) < 2
        assert abs(float(page.mediabox.height)-842) < 2
    content = [" ".join(p.extract_text().split()) for p in reader.pages]
    check_copy(" ".join(content))
    for title in ("Система заявок", "Возврат клиентов", "Мини-приложения", "Продвижение в ответах ИИ"):
        assert title in content[0]
    assert "Написать Арсению" in content[1]
    assert {item.get_object()["/A"]["/URI"] for item in reader.pages[1]["/Annots"]} == {
        "https://t.me/Arsuxajayz", "https://bolshoistore.ru/revival.html"
    }
    return content


@pytest.fixture(scope="module")
def browser() -> Iterator[Browser]:
    with sync_playwright() as pw:
        instance = pw.chromium.launch()
        yield instance
        instance.close()


def test_pdf(browser: Browser) -> None:
    assert check_pdf(PDF.read_bytes()) == check_pdf(print_offer(browser))


def check_layout(page: Page) -> None:
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator("h1,h2,h3,p,button,.bubble,#status").evaluate_all(
        "els=>els.every(e=>e.scrollWidth<=e.clientWidth+1)"
    )


@pytest.mark.parametrize("width", [320, 375, 390, 768, 1280])
def test_links_and_screen(browser: Browser, width: int) -> None:
    page = browser.new_page(viewport={"width": width, "height": 820})
    page.goto((ROOT / "kp.html").as_uri())
    check_layout(page)
    articles = page.locator("main article").all_inner_texts()
    assert len(articles) == 2
    check_copy(" ".join(articles))
    page.locator('main a[href="./revival.html"]').first.click()
    expect(page).to_have_url((ROOT / "revival.html").as_uri())
    expect(page.locator("#rv-rows tr").first).to_be_visible()
    check_layout(page)
    page.goto((ROOT / "revival_cases.html").as_uri())
    check_layout(page)
    page.locator('a[href="./revival.html"]').click()
    expect(page).to_have_url((ROOT / "revival.html").as_uri())
    page.close()


@pytest.mark.parametrize("width", [320, 1024])
@pytest.mark.parametrize("story,route,status", [
    (0, (0, 0), "Запись подтверждена"),
    (0, (1, 0, 0), "Запись подтверждена"),
    (1, (0, 0), "Повторная запись"),
    (1, (1,), "Рассылка отключена"),
    (2, (0, 0), "Передано владельцу"),
    (2, (0, 1), "Разговор отложен"),
])
def test_dialogue(browser: Browser, width: int, story: int, route: tuple[int, ...], status: str) -> None:
    page = browser.new_page(viewport={"width": width, "height": 760})
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: errors.append(req.url) if not req.url.startswith("file:") else None)
    page.goto((ROOT / "revival_cases.html").as_uri())
    page.locator("nav button").nth(story).click()
    check_copy(page.locator("body").inner_text())
    initial = page.locator("main").inner_text()
    check_layout(page)
    for choice in route:
        page.locator("#choices button").nth(choice).click()
        check_layout(page)
        check_copy(page.locator("body").inner_text())
        if story == 2:
            assert page.locator(".bubble").count() == 0
    assert page.locator("#status").inner_text() == status
    page.locator("#reset").click()
    assert page.locator("main").inner_text() == initial
    assert not errors
    page.close()


@pytest.fixture(params=[375, 1280])
def lab(browser: Browser, request: pytest.FixtureRequest) -> Iterator[Page]:
    page = browser.new_page(viewport={"width": request.param, "height": 820})
    page.set_default_timeout(5000)
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    try:
        yield page
        check_layout(page)
        assert not errors
    finally:
        page.close()


def test_revival_page(lab: Page) -> None:
    lab.goto((ROOT / "revival.html").as_uri())
    rows = lab.locator("#rv-rows")
    first = rows.inner_text()
    lab.select_option("#rv-source", "service")
    assert rows.inner_text() != first
    lab.select_option("#rv-source", "print")
    assert rows.inner_text() == first
    rows.locator("button").first.click()
    expect(lab.locator("#rv-history li")).to_have_count(2)
    assert lab.input_value("#rv-draft").startswith("Здравствуйте!")
    lab.fill("#rv-draft", "Здравствуйте! Проверяем текст.")
    check_layout(lab)
    lab.keyboard.press("Escape")
    rows.locator("button").first.click()
    expect(lab.locator("#rv-draft")).to_have_value("Здравствуйте! Проверяем текст.")
    lab.keyboard.press("Escape")


def test_csv_segments_and_injection(lab: Page) -> None:
    lab.goto((ROOT / "revival.html").as_uri())
    csv_data = (
        "Имя;Сумма;Дней;Заказов;Товар\n"
        '"<img src=x>";40000;90;2;"=1+1"\n'
        '"Анна; отдел";90000;150;3;Упаковка\n'
        "Олег;10000;32;1;Листовки"
    )
    lab.set_input_files("#rv-file", {
        "name": "clients.csv", "mimeType": "text/csv", "buffer": csv_data.encode()
    })
    expect(lab.locator("#rv-source")).to_have_value("own")
    for segment in ("sleep", "vip", "recent"):
        expect(lab.locator(f'[data-filter="{segment}"] span')).to_have_text("1")
    assert re.sub(r"\D", "", lab.inner_text("#rv-sum")) == "3000"
    lab.locator("#rv-vip").press("Home")
    expect(lab.locator('[data-filter="vip"] span')).to_have_text("2")
    lab.locator("#rv-vip").press("End")
    lab.locator("#rv-days").press("End")
    expect(lab.locator('[data-filter="sleep"] span')).to_have_text("0")
    assert re.sub(r"\D", "", lab.inner_text("#rv-sum")) == "0"
    lab.locator("#rv-days").press("Home")
    expect(lab.locator('[data-filter="sleep"] span')).to_have_text("3")
    lab.fill("#rv-days", "90")
    lab.fill("#rv-vip", "90000")
    lab.locator('[data-filter="vip"]').click()
    lab.locator("#rv-rows button").click()
    expect(lab.locator("#rv-reason")).to_contain_text("заблокирована")
    lab.keyboard.press("Escape")
    lab.locator('[data-filter="sleep"]').click()
    expect(lab.locator("#rv-rows button")).to_have_text("<img src=x>")
    lab.locator("#rv-rows button").click()
    expect(lab.locator("#rv-person")).to_have_text("<img src=x>")
    assert lab.locator("#rv-rows img, #rv-panel img").count() == 0
    lab.keyboard.press("Escape")
    with lab.expect_download() as downloaded:
        lab.click("#rv-export")
    with downloaded.value.path().open(encoding="utf-8-sig", newline="") as stream:
        entries = list(csv.DictReader(stream, delimiter=";"))
    assert len(entries) == 1
    assert entries[0]["Имя"] == "<img src=x>"
    assert entries[0]["Товар"] == "'=1+1"
    assert entries[0]["Сегмент"] == "Спящие"
    lab.set_input_files("#rv-file", {
        "name": "invalid.csv", "mimeType": "text/csv", "buffer": b"foo,bar\n1,2"
    })
    expect(lab.locator("#rv-note")).to_contain_text("Данные не изменены")
    expect(lab.locator("#rv-rows button")).to_have_text("<img src=x>")


def test_diff(lab: Page) -> None:
    lab.goto((ROOT / "geo-diff-lab.html").as_uri())
    expect(lab.locator(".diff-axis")).to_have_count(10)
    expect(lab.locator("#diff-code .removed").first).to_be_visible()
    expect(lab.locator("#diff-geo")).to_have_text("32")
    for name in ("headings", "price", "faq", "robots", "guide"):
        previous = lab.inner_text("#diff-geo")
        lab.check(f'.diff input[name="{name}"]')
        assert lab.inner_text("#diff-geo") != previous
        check_layout(lab)
    expect(lab.locator("#diff-geo")).to_have_text("32 → 88")
    expect(lab.locator("#diff-seo")).to_have_text("86 → 93")
    expect(lab.locator("#diff-count")).to_have_text("5 из 5 фактов")
    for tab, expected in (("robots", "Allow: /"), ("html", "4 800 ₽"),
                          ("guide", "## Каталог"), ("schema", "FAQPage")):
        lab.locator(f'[data-file="{tab}"]').click()
        expect(lab.locator("#diff-code")).to_contain_text(expected)
        check_layout(lab)
    lab.locator('[data-preset="before"]').click()
    expect(lab.locator("#diff-code")).not_to_contain_text("FAQPage")
    expect(lab.locator("#diff-count")).to_have_text("1 из 5 фактов")
    lab.locator('[data-preset="after"]').click()
    expect(lab.locator(".diff input:checked")).to_have_count(5)


def test_horeca(lab: Page) -> None:
    lab.goto((ROOT / "horeca-ai.html").as_uri())
    expect(lab.locator("#shifts button")).to_have_count(6)
    lab.select_option("#branch", "Московская")
    lab.select_option("#slot", "Вечер")
    expect(lab.locator("#shifts button")).to_have_count(1)
    expect(lab.locator("#radar-totals strong")).to_have_text(["98", "4", "4,1%"])
    expect(lab.locator("#shift-info")).to_contain_text("4312")
    check_layout(lab)
    lab.click("#calls-tab")
    lab.locator("#call-list button").filter(has_text="5207").click()
    lab.locator("#checklist button").filter(has_text="00:18").click()
    expect(lab.locator("#excerpt")).to_contain_text("00:18")
    expect(lab.locator("#excerpt")).to_contain_text("Уточню готовность")
    assert re.sub(r"\D", "", lab.inner_text("#excerpt h3")) == "3180"
    check_layout(lab)
    lab.click("#rules-tab")
    lab.fill("#query", "Курьер опаздывает. Что сказать гостю?")
    expect(lab.locator("#answer a")).to_have_attribute("href", "#delay")
    lab.locator("#answer a").click()
    expect(lab.locator("#delay")).to_be_visible()
    assert lab.inner_text("#answer p") == lab.inner_text("#delay p")
    lab.fill("#query", "Сколько стоит парковка?")
    expect(lab.locator("#answer")).to_contain_text("В базе нет")
    assert not lab.locator("#answer a").count()


if __name__ == "__main__":
    with sync_playwright() as runtime:
        chromium = runtime.chromium.launch()
        document = print_offer(chromium)
        check_pdf(document)
        PDF.write_bytes(document)
        chromium.close()