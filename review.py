import json

from confluent_kafka import Consumer, KafkaException, Producer
from playwright.sync_api import Playwright, sync_playwright

from datetime import datetime, timedelta
import random
import re

conf = {
    'bootstrap.servers': '100.121.74.2:9092',  # broker(s)
    'group.id': 'review-1',
    'auto.offset.reset': 'earliest'         # 'earliest' or 'latest'
}

consumer = Consumer(conf)

consumer.subscribe(['gmaps.url'])

conf = {
    'bootstrap.servers': '100.121.74.2:9092',
    'compression.type': 'gzip'
}

producer = Producer(conf)


def random_day_of_month(year: int, month: int) -> int:
    if month == 12:
        next_month = datetime(year + 1, 1, 1)
    else:
        next_month = datetime(year, month + 1, 1)
    days_in_month = (next_month - datetime(year, month, 1)).days
    return random.randint(1, days_in_month)

def parse_tanggal(text: str) -> str:
    now = datetime.now()

    if "sebulan lalu" in text:
        bulan = now.month - 1
        year = now.year
        day = random_day_of_month(year, bulan)
        return datetime(year, bulan, day).strftime("%Y-%m-%d")

    elif "bulan lalu" in text:
        bulan = int(re.findall(r"\d+", text)[0])
        result = now - timedelta(days=bulan*30)  # approx 30 hari/bulan
        return result.strftime("%Y-%m-%d")
    
    elif "setahun lalu" in text:
        year = now.year - 1
        month = random.randint(1, 12)
        day = random_day_of_month(year, month)
        return datetime(year, month, day).strftime("%Y-%m-%d")

    elif "tahun lalu" in text:
        tahun = int(re.findall(r"\d+", text)[0])
        year = now.year - tahun
        month = random.randint(1, 12)
        day = random_day_of_month(year, month)
        return datetime(year, month, day).strftime("%Y-%m-%d")

    elif "Diedit" in text:
        match = re.findall(r"\d+", text)
        tahun = 1 if "setahun" in text else int(match[0]) if match else 1
        year = now.year - tahun
        month = random.randint(1, 12)
        day = random_day_of_month(year, month)
        return datetime(year, month, day).strftime("%Y-%m-%d")

    return text 


samples = [
    "sebulan lalu",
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
        reviews = page.locator(".jJc9Ad")
        count = reviews.count()
        print(f'Total count: {count}')
        print(f"Last count: {last_count}")
        print(f"Found {count} reviews...")
        
        if count == last_count:
            break
        last_count = count

    hasil = []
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
        try:
            url_images = []
            if review.locator(".fontDisplayMedium.Tap5If").count() > 0:
                review.locator(".fontDisplayMedium.Tap5If").click(timeout=1000)
                image_elements = review.locator('.Tya61d')
                count_image = image_elements.count()
                for index in range(count_image):
                    style = image_elements.nth(index).get_attribute("style")
                    if style:
                        match_style = re.search(r'url\(["\']?(.*?)["\']?\)', style)
                        if match_style:
                            url_image = match_style.group(1)
                            url_images.append(url_image)
        except Exception:
            url_images = []
        hasil.append({
            "nama": nama,
            "rating": rating,
            "tanggal": parse_tanggal(tanggal),
            "comment": comment,
            "images": url_images
        })
        print("hasil:", hasil[-1])
        print("-" * 20)
    return hasil

def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    try:
        while True:
            msg = consumer.poll(timeout=1.0)
            if msg is None:
                continue
            if msg.error():
                # handle error
                raise KafkaException(msg.error())
            else:
                value = msg.value().decode('utf-8')
                json_value = json.loads(value)
                page.goto(json_value.get('url'))
                page.wait_for_timeout(3000)
                try:
                    page.get_by_role("button", name=re.compile("Ulasan lainnya")).click()
                    page.wait_for_timeout(2000)
                except Exception:
                    pass
                hasil = scrape_reviews(page)
                for has in hasil:
                    has['url'] = json_value.get('url')
                    has['label'] = json_value.get('label')
                    producer.produce('gmaps.review', key=has['nama'], value=json.dumps(has))
                    producer.poll()
    except KeyboardInterrupt:
        print("Stopping consumer...")
    finally:
        # Close down consumer cleanly
        consumer.close()
        context.close()
        browser.close()

with sync_playwright() as playwright:
    run(playwright)
