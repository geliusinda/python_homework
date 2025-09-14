import os, time, json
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

URL = "https://durhamcounty.bibliocommons.com/v2/search?query=learning%20spanish&searchType=smart"

LI_XPATH = "//li[contains(@class,'cp-search-result-item') or @data-test-id='searchResultItem']"
TITLE_XPATH = (
    ".//div[contains(@class,'cp-search-result-item-info')]"
    "//a[@title and not(contains(@href,'/author')) and not(contains(@href,'hoopla'))][1]"
)
AUTHOR_XPATH = (
    ".//div[contains(@class,'cp-search-result-item-info')]//a[contains(@href,'/author')]"
)
YEAR_XPATH = (
    ".//div[contains(@class,'info')]//*[self::span or self::a][contains(normalize-space(), ', 20')"
    " or contains(normalize-space(), ', 19')]"
)

def normalize_fmt_year(s: str) -> str:
    if not s:
        return ""
    parts = [p.strip() for p in s.splitlines() if p.strip()]
    seen = []
    for p in parts:
        if p not in seen:
            seen.append(p)
    return " — ".join(seen)

def start_driver():
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1280,2000")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)

def extract_results(driver):
    items = WebDriverWait(driver, 25).until(EC.presence_of_all_elements_located((By.XPATH, LI_XPATH)))
    print("cards found:", len(items))
    results = []
    for li in items:
        title = ""
        try:
            title = li.find_element(By.XPATH, TITLE_XPATH).text.strip()
        except:
            pass
        if not title:
            lines = [t.strip() for t in li.text.splitlines() if t.strip()]
            title = lines[0] if lines else ""

        authors = []
        try:
            for a in li.find_elements(By.XPATH, AUTHOR_XPATH):
                t = a.text.strip()
                if t and t not in authors:
                    authors.append(t)
        except:
            pass

        fmt_year = ""
        try:
            fmt_year = li.find_element(By.XPATH, YEAR_XPATH).text.strip()
        except:
            pass
        if not fmt_year:
            for line in [t.strip() for t in li.text.splitlines() if t.strip()]:
                if ", 20" in line or ", 19" in line:
                    fmt_year = line
                    break
        fmt_year = normalize_fmt_year(fmt_year)

        if title:
            results.append({"Title": title, "Author": "; ".join(authors), "Format-Year": fmt_year})
    return results

def main():
    driver = start_driver()
    try:
        driver.get(URL)
        WebDriverWait(driver, 25).until(EC.presence_of_all_elements_located((By.XPATH, LI_XPATH)))
        time.sleep(1.2)
        rows = extract_results(driver)
    finally:
        driver.quit()

    out_dir = Path(__file__).parent
    csv_path = out_dir / "get_books.csv"
    json_path = out_dir / "get_books.json"

    df = pd.DataFrame(rows)
    print(df.head(10))
    df.to_csv(csv_path, index=False, encoding="utf-8")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(f"rows: {len(rows)} | wrote {csv_path.name} and {json_path.name}")

if __name__ == "__main__":
    main()
