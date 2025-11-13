# youtube_scraper.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

def scrape_youtube(keyword="latest AI technology", top_n=5, output_csv="youtube_videos.csv"):
    # Setup Chrome driver (auto-downloads matching chromedriver)
    service = Service(ChromeDriverManager().install())
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    # options.add_argument("--headless=new")  # enable for headless mode (no browser UI)
    driver = webdriver.Chrome(service=service, options=options)

    try:
        driver.get("https://www.youtube.com/")
        wait = WebDriverWait(driver, 15)

        # Accept cookies popups if present (best-effort)
        try:
            # Example selector for cookie button — may vary by region
            cookie_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'I agree') or contains(., 'Accept')]")))
            cookie_btn.click()
        except Exception:
            pass

        # Find search box, type keyword and press Enter
        search_box = wait.until(EC.presence_of_element_located((By.NAME, "search_query")))
        search_box.clear()
        search_box.send_keys(keyword)
        search_box.send_keys(Keys.ENTER)

        # Wait for results to load
        wait.until(EC.presence_of_all_elements_located((By.ID, "dismissible")))
        time.sleep(2)  # small buffer for dynamic content

        # Grab top N video containers
        videos = driver.find_elements(By.ID, "dismissible")
        videos = videos[:top_n]

        titles, channels, views = [], [], []

        for v in videos:
            try:
                title_el = v.find_element(By.ID, "video-title")
                title = title_el.text.strip()

                # channel name
                channel_el = v.find_element(By.CSS_SELECTOR, "#channel-name a")
                channel = channel_el.text.strip()

                # view count is often the first metadata-line span
                view_el = v.find_element(By.CSS_SELECTOR, "#metadata-line span:nth-child(1)")
                view_count = view_el.text.strip()

                titles.append(title)
                channels.append(channel)
                views.append(view_count)
            except Exception:
                # skip if any field missing for this card
                continue

        # Save to CSV using pandas
        df = pd.DataFrame({
            "Video Title": titles,
            "Channel Name": channels,
            "Views": views
        })
        df.to_csv(output_csv, index=False)
        print(f"✅ Saved {len(df)} videos to {output_csv}")
        return df

    finally:
        driver.quit()

if __name__ == "__main__":
    kw = input("Enter search keyword (or press Enter for default): ").strip() or "latest AI technology"
    scrape_youtube(kw, top_n=5)
