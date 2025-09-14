import os, time, re
from pathlib import Path
import pandas as pd
import certifi

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

URL = "https://owasp.org/www-project-top-ten/"
A_XPATH = "//main//*[self::a or self::li]//a[starts-with(normalize-space(),'A0') and contains(normalize-space(),':') and contains(normalize-space(),'-')]"
TITLE_RE = re.compile(r"^A(?P<idx>\d{2}):(?P<year>\d{4})\s*-\s*(?P<title>.+)$")

def start_driver():
    o = Options()
    if os.getenv("HEADLESS", "1") != "0":
        o.add_argument("--headless=new")
    o.add_argument("--no-sandbox")
    o.add_argument("--disable-gpu")
    o.add_argument("--window-size=1366,2400")
    o.add_argument("--lang=en-US,en")
    o.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=o)

def absolute(href: str) -> str:
    if href.startswith("http://") or href.startswith("https://"):
        return href
    return "https://owasp.org" + href

def maybe_accept_cookies(driver):
    for xp in [
        "//button[contains(.,'Accept')]",
        "//button[contains(translate(., 'ACEPT','acept'),'accept')]",
        "//div[contains(@class,'cookie')]//button"
    ]:
        try:
            btn = WebDriverWait(driver, 2).until(EC.element_to_be_clickable((By.XPATH, xp)))
            btn.click()
            time.sleep(0.3)
            return
        except:
            pass

def harvest(driver, seen_by_idx):
    anchors = driver.find_elements(By.XPATH, A_XPATH)
    for a in anchors:
        t = (a.text or "").strip()
        h = a.get_attribute("href") or ""
        m = TITLE_RE.match(t)
        if not m or not h:
            continue
        idx = m.group("idx")
        year = m.group("year")
        title = f"A{idx}:{year}-{m.group('title').strip()}"
        if idx not in seen_by_idx:
            seen_by_idx[idx] = {"Index": int(idx), "Title": title, "Href": absolute(h)}

def extract_top10(driver):
    WebDriverWait(driver, 25).until(EC.presence_of_element_located((By.TAG_NAME, "main")))
    time.sleep(0.8)
    maybe_accept_cookies(driver)

    seen_by_idx = {}
    for _ in range(8):
        harvest(driver, seen_by_idx)
        if len(seen_by_idx) >= 10:
            break
        driver.execute_script("window.scrollBy(0, 1200);")
        time.sleep(0.5)

    if "10" not in seen_by_idx:
        try:
            a10 = driver.find_element(By.XPATH, "//a[contains(@href,'A10_2021')]")
            t = (a10.text or "").strip()
            h = a10.get_attribute("href") or ""
            if t and h:
                m = TITLE_RE.match(t)
                if m:
                    seen_by_idx["10"] = {
                        "Index": 10,
                        "Title": f"A10:{m.group('year')}-{m.group('title').strip()}",
                        "Href": absolute(h),
                    }
        except:
            pass

    rows = [seen_by_idx[k] for k in sorted(seen_by_idx.keys(), key=lambda s: int(s))]
    return rows[:10]

def main():
    driver = start_driver()
    try:
        driver.get(URL)
        rows = extract_top10(driver)
    finally:
        driver.quit()
    print(rows)
    out_dir = Path(__file__).parent
    pd.DataFrame(rows, columns=["Index", "Title", "Href"]).to_csv(out_dir / "owasp_top_10.csv", index=False, encoding="utf-8")

if __name__ == "__main__":
    main()
