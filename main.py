import requests
import os
import json
import feedparser
import time
from datetime import datetime
from googletrans import Translator

# GYARA: Yi amfani da sunan da ke cikin Secrets
PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_TOKEN") 
PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")  # 118812312172855
HISTORY_FILE = "data/published.json"

RSS_FEEDS = [
    "https://dailytrust.com/feed/",
    "https://www.premiumtimesng.com/feed",
    "https://leadership.ng/feed/",
    "https://www.vanguardngr.com/feed/",
    "https://punchng.com/feed/",
    "https://www.bbc.com/hausa/index.xml"
]

translator = Translator()

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(history):
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def get_latest_news():
    history = load_history()
    for feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:2]:
                link = entry.link
                if link not in history:
                    title_en = entry.title
                    summary_en = entry.get("summary", "")[:400]
                    
                    if "bbc.com/hausa" in link:
                        title_ha = title_en
                        summary_ha = summary_en
                    else:
                        try:
                            title_ha = translator.translate(title_en, dest='ha').text
                            time.sleep(1)
                            summary_ha = translator.translate(summary_en, dest='ha').text
                        except:
                            title_ha = title_en 
                            summary_ha = summary_en

                    history.append(link)
                    save_history(history)
                    return {"title": title_ha, "summary": summary_ha, "link": link}
        except:
            continue
    return None

def post_to_facebook(news):
    url = f"https://graph.facebook.com/v27.0/{PAGE_ID}/feed"
    message = f"📰 {news['title']}\n\n{news['summary']}\n\nKara karantawa: {news['link']}\n\n#DaularHausa #Labarai"
    params = {"message": message, "access_token": PAGE_ACCESS_TOKEN}
    response = requests.post(url, params=params)
    return response.json()

def main():
    print(f"[{datetime.now()}] Ana binciken sabbin labarai...")
    if not PAGE_ACCESS_TOKEN or not PAGE_ID:
        print("❌ Kuskure: Token ko Page ID bai cika ba")
        return
    news = get_latest_news()
    if news:
        result = post_to_facebook(news)
        if "id" in result:
            print(f"✅ An yi post: {news['title']}")
        else:
            print(f"❌ Kuskure: {result}")
    else:
        print("Babu sabon labari")

if __name__ == "__main__":
    main()
