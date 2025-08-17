# scrape_batch.py
import time
import csv
import sys
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def scrape_model_specs(driver, model_url):
    driver.get(model_url)
    time.sleep(5)  # wait for JS to load

    specs = {"URL": model_url}

    # Brief specs
    try:
        brief_block = driver.find_element(By.ID, "model-brief-specifications")
        b_tags = brief_block.find_elements(By.TAG_NAME, "b")
        for b in b_tags:
            key = b.text.strip(": ")
            try:
                value = b.find_element(By.XPATH, "following-sibling::text()[1]")
            except:
                parent_text = b.find_element(By.XPATH, "..").text
                value = parent_text.replace(key + ":", "").strip()
            specs[key] = value
    except:
        pass

    # Section tables
    headers = driver.find_elements(By.CSS_SELECTOR, 'header.section-header')
    for header in headers:
        try:
            table = header.find_element(By.XPATH, 'following::table[1]')
            rows = table.find_elements(By.TAG_NAME, 'tr')
            for row in rows:
                cells = row.find_elements(By.TAG_NAME, 'td')
                if len(cells) == 2:
                    key = cells[0].text.strip().split("\n")[0]
                    value = cells[1].text.strip()
                    if key and value:
                        specs[key] = value
        except:
            continue

    return specs

def main():
    if len(sys.argv) < 2:
        print("Usage: python scrape_batch.py model_links_batch_X.csv")
        sys.exit(1)

    input_file = sys.argv[1]
    if not os.path.exists(input_file):
        print(f"File {input_file} not found.")
        sys.exit(1)

    # Extract batch number from filename
    batch_number = os.path.splitext(os.path.basename(input_file))[0].split("_")[-1]
    output_file = f"model_specs_batch_{batch_number}_801-1000.csv"

    # Read links
    with open(input_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_model_links = [row["URL"] for row in reader]

    # Set up Selenium
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)

    data = []
    num=1
    for url in all_model_links[800:1000]:
        print(f"Scraping {num}: {url}")
        data.append(scrape_model_specs(driver, url))
        num = num + 1

    driver.quit()

    # Collect all keys for CSV header
    all_keys = set()
    for d in data:
        all_keys.update(d.keys())
    headers = list(all_keys)

    # Save to CSV
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)

    print(f"✅ Saved specs to {output_file}")

if __name__ == "__main__":
    main()

