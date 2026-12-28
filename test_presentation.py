"""Run with python -m pytest -q test_presentation.py. Rebuild PDF by running this file."""
from collections.abc import Iterator
from io import BytesIO
from pathlib import Path
import re
import json

import pytest
from playwright.sync_api import Browser, Page, sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
PDF = ROOT / "Bolshoi_KP_2027.pdf"


def print_offer(browser: Browser) -> bytes:
    page = browser.new_page()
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
    assert not re.search(r"[a-z–—]|бот|\?{3}|�", content, re.I)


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
        "https://t.me/Arsuxajayz", "https://bolshoistore.site/revival.html"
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
    check_copy(page.locator("body").inner_text())
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator("h1,h2,h3,p,button,.bubble,#status").evaluate_all(
        "els=>els.every(e=>e.scrollWidth<=e.clientWidth+1)"
    )


@pytest.mark.parametrize("width", [320, 390, 768, 1280])
def test_links_and_screen(browser: Browser, width: int) -> None:
    page = browser.new_page(viewport={"width": width, "height": 820})
    page.goto((ROOT / "kp.html").as_uri())
    check_layout(page)
    page.locator('a[href="./revival_cases.html"]').click()
    check_layout(page)
    page.locator('a[href="./revival.html"]').click()
    page.get_by_text("Три диалога", exact=True).click()
    assert page.url.endswith("revival_cases.html")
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
    initial = page.locator("main").inner_text()
    check_layout(page)
    for choice in route:
        page.locator("#choices button").nth(choice).click()
        check_layout(page)
        if story == 2:
            assert page.locator(".bubble").count() == 0
    assert page.locator("#status").inner_text() == status
    page.locator("#reset").click()
    assert page.locator("main").inner_text() == initial
    assert not errors
    page.close()


def test_revival_page(browser: Browser) -> None:
    page = browser.new_page()
    data = json.loads((ROOT / "revival_queue.json").read_text(encoding="utf-8-sig"))
    page.route("https://studio.test/revival.html", lambda route: route.fulfill(
        path=ROOT / "revival.html", content_type="text/html; charset=utf-8"))
    page.route("https://studio.test/revival_queue.json", lambda route: route.fulfill(json=data))
    page.goto("https://studio.test/revival.html")
    page.locator(".card").first.wait_for(timeout=4000)
    assert page.locator(".card").count() == len(data["owner_only"]) + len(data["approval_queue"])
    check_copy(page.locator("body").inner_text())
    page.evaluate("""() => {
        allItems[0].name = '<img src=x>';
        allItems[0].segment = '"><img src=x>';
        render();
    }""")
    assert page.locator(".card img").count() == 0
    assert "<img src=x>" in page.locator(".name").first.inner_text()
    page.close()


if __name__ == "__main__":
    with sync_playwright() as runtime:
        chromium = runtime.chromium.launch()
        document = print_offer(chromium)
        check_pdf(document)
        PDF.write_bytes(document)
        chromium.close()