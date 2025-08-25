import re
import json
from playwright.sync_api import Playwright, sync_playwright

from datetime import datetime, timedelta
import random
import re

def random_day_of_month(year: int, month: int) -> int:
    if month == 12:
        next_month = datetime(year + 1, 1, 1)
    else:
        next_month = datetime(year, month + 1, 1)
    days_in_month = (next_month - datetime(year, month, 1)).days
    return random.randint(1, days_in_month)

def parse_tanggal(text: str) -> str:
    now = datetime.now()

    if "bulan lalu" in text:
        bulan = int(re.findall(r"\d+", text)[0])
        result = now - timedelta(days=bulan*30)  # approx 30 hari/bulan
        return result.strftime("%Y-%m-%d")
    
    if "setahun lalu" in text:
        year = now.year - 1
        month = random.randint(1, 12)
        day = random_day_of_month(year, month)
        return datetime(year, month, day).strftime("%Y-%m-%d")

    if "tahun lalu" in text:
        tahun = int(re.findall(r"\d+", text)[0])
        year = now.year - tahun
        month = random.randint(1, 12)
        day = random_day_of_month(year, month)
        return datetime(year, month, day).strftime("%Y-%m-%d")

    if "Diedit" in text:
        match = re.findall(r"\d+", text)
        tahun = 1 if "setahun" in text else int(match[0]) if match else 1
        year = now.year - tahun
        month = random.randint(1, 12)
        day = random_day_of_month(year, month)
        return datetime(year, month, day).strftime("%Y-%m-%d")

    return text 


samples = [
    "9 bulan lalu",
    "setahun lalu",
    "3 tahun lalu",
    "Diedit setahun lalu"
]

for s in samples:
    print(s, "->", parse_tanggal(s))


def scrape_reviews(page):
    last_count = 0
    same_count = 0
    while True:
        page.mouse.wheel(0, 10000)
        page.wait_for_timeout(1000)
        reviews = page.locator("div[data-review-id]")
        count = reviews.count()
        print(f"Last count: {last_count}")
        print(f"Found {count} reviews...")
        
        if count == last_count:
            break
        last_count = count

    hasil = []
    ulasan_set = set()
    for i in range(reviews.count()):
        print(f"Processing review {i + 1} of {reviews.count()}...")
        review = reviews.nth(i)
        try:
            nama = review.locator(".d4r55.fontTitleMedium").inner_text()
            print(f"Nama: {nama}")
        except Exception:
            nama = "Unknown"
        try:
            rating = review.locator("span[class*='kvMYJc']").get_attribute("aria-label")
            print(f"Rating: {rating}")
        except Exception:
            rating = None
        try:
            tanggal = review.locator("span[class*='rsqaWe']").inner_text()
            print(f"Tanggal: {tanggal}")
        except Exception:
            tanggal = None
        try:
            try:
                comment = review.locator("span[class*='wiI7pd']").inner_text(timeout=100)
                print(f"Comment: {comment}")
            except Exception:
                comment = None 
        except Exception:
            comment = None
        key = (nama, rating, tanggal, comment)
        if key not in ulasan_set:
            ulasan_set.add(key)
            hasil.append({
                "nama": nama,
                "rating": rating,
                "tanggal": parse_tanggal(tanggal),
                "comment": comment
            })
        print("hasil:", hasil[-1])
        print("-" * 20)
    return hasil

def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    with open("list_url.json", "r") as f:
        urls = json.load(f)
        for url in urls:
            url = "https://www.google.com/maps/place/PT+Ako+Media+Asia/@-6.1910148,106.7605589,17z/data=!3m1!4b1!4m6!3m5!1s0x2e69f71fa3759843:0x4890d97f026061dd!8m2!3d-6.1910148!4d106.7631338!16s%2Fg%2F11dd_q1syn?entry=ttu&g_ep=EgoyMDI1MDgxOS4wIKXMDSoASAFQAw%3D%3D"
            page.goto(url)
            page.wait_for_timeout(3000)
            try:
                page.get_by_role("button", name=re.compile("Ulasan lainnya")).click()
                page.wait_for_timeout(2000)
            except Exception:
                pass
            hasil = scrape_reviews(page)
            with open("ulasan_ako_media_asia.json", "w", encoding="utf-8") as f:
                json.dump(hasil, f, ensure_ascii=False, indent=2)
            print(f"Scraped {len(hasil)} reviews.")
    context.close()
    browser.close()

with sync_playwright() as playwright:
    run(playwright)
