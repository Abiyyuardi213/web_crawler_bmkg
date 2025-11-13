import requests, concurrent.futures, os
from bs4 import BeautifulSoup
from src.config import BMKG_URL, CITIES
from src.utils import timer, save_json

RAW_PATH = "data/raw/weather_data.html"
PROCESSED_PATH = "data/processed/weather.json"

def fetch_weather_html():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    res = requests.get(BMKG_URL, headers=headers, timeout=10)
    res.raise_for_status()
    os.makedirs("data/raw", exist_ok=True)
    with open(RAW_PATH, "w", encoding="utf-8") as f:
        f.write(res.text)
    return res.text

def extract_city_weather(html, city):
    """Cari data cuaca berdasarkan nama kota dari BMKG"""
    soup = BeautifulSoup(html, "lxml")

    # Cari semua elemen kota
    kota_blocks = soup.select(".kota")

    for block in kota_blocks:
        name = block.find("h2")
        if not name:
            continue
        nama_kota = name.get_text(strip=True)
        if city.lower() in nama_kota.lower():
            table = block.find("table")
            if not table:
                continue
            rows = table.find_all("tr")
            if len(rows) > 1:
                cols = rows[1].find_all("td")
                if len(cols) >= 3:
                    waktu = cols[0].text.strip()
                    cuaca = cols[1].text.strip()
                    suhu = cols[2].text.strip()
                    kelembapan = cols[3].text.strip() if len(cols) > 3 else "N/A"
                    return {
                        "kota": nama_kota,
                        "cuaca": cuaca,
                        "suhu": suhu,
                        "kelembapan": kelembapan,
                        "prediksi": [waktu]
                    }
    # Jika tidak ketemu
    return {
        "kota": city,
        "cuaca": "-",
        "suhu": "-",
        "kelembapan": "-",
        "prediksi": []
    }

@timer
def scrape_single():
    html = fetch_weather_html()
    results = []
    for city in CITIES:
        results.append(extract_city_weather(html, city))
    save_json(results, PROCESSED_PATH)
    return results

@timer
def scrape_multi():
    html = fetch_weather_html()
    results = []
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [executor.submit(extract_city_weather, html, city) for city in CITIES]
        for f in concurrent.futures.as_completed(futures):
            results.append(f.result())
    save_json(results, PROCESSED_PATH)
    return results
