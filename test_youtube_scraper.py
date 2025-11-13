import os
from youtube_scraper import scrape_youtube

def test_creates_csv():
    df = scrape_youtube("selenium python tutorial", top_n=3, output_csv="test_videos.csv")
    assert os.path.exists("test_videos.csv")
    assert not df.empty
    os.remove("test_videos.csv")
