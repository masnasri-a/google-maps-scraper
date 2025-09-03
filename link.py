import json

from confluent_kafka import Producer
from playwright.sync_api import Playwright, sync_playwright

conf = {
    'bootstrap.servers': '100.121.74.2:9092',
    'compression.type': 'gzip'
}


producer = Producer(conf)

def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    page.goto('https://google.com/maps')
    page.wait_for_timeout(3000)
    page.locator("#searchboxinput").click()
    with open("list_keyword.json", "r") as file:
        keywords = json.load(file)
        for keyword in keywords:
            page.locator("#searchboxinput").fill(keyword)
            page.locator("#searchboxinput").press("Enter")
            page.get_by_text("HasilSebagian hasil").click()
            while True:
                page.mouse.wheel(0, 10000)
                page.wait_for_timeout(3000)
                if page.locator(".HlvSq").count() > 0:
                    break
            place_elements = page.locator('.hfpxzc')
            count_place = place_elements.count()
            for index in range(count_place):
                url = place_elements.nth(index).get_attribute("href")
                label = place_elements.nth(index).get_attribute("aria-label")
                data = {'url': url, 'label': label}
                producer.produce('gmaps.url', key=label, value=json.dumps(data))
                producer.poll()


with sync_playwright() as playwright:
    run(playwright)
