import json

from playwright.sync_api import Playwright, sync_playwright

def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto('https://google.com/maps')
    page.wait_for_timeout(3000)
    page.locator("#searchboxinput").click()
    page.locator("#searchboxinput").fill("astra")
    page.locator("#searchboxinput").press("Enter")
    page.get_by_text("HasilSebagian hasil").click()
    while True:
        page.mouse.wheel(0, 10000)
        page.wait_for_timeout(3000)
        if page.locator(".HlvSq").count() > 0:
            break
    place_elements = page.locator('.hfpxzc')
    count_place = place_elements.count()
    datas = []
    for index in range(count_place):
        url = place_elements.nth(index).get_attribute("href")
        label = place_elements.nth(index).get_attribute("aria-label")
        datas.append(
            {
                'url': url,
                'label': label
            }
        )
    with open("url_keyword_astra.json", "w", encoding="utf-8") as f:
        json.dump(datas, f, ensure_ascii=False, indent=2)
    print(f"Scraped {len(datas)} reviews.")


with sync_playwright() as playwright:
    run(playwright)
