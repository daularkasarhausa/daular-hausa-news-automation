import requests
import os
import json
import feedparser
import time
from datetime import datetime
from googletrans import Translator
import re

PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_TOKEN") 
PAGE_ID = os.getenv("FACEBOOK_PAGE_ID") 
HISTORY_FILE = "data/published.json"

# JERIN JARIDUN DUNIYA + NAJERIYA
RSS_FEEDS = [
    # Najeriya
    "https://dailytrust.com/feed/",
    "https://www.premiumtimesng.com/feed",
    "https://leadership.ng/feed/",
    "https://www.vanguardngr.com/feed/",
    "https://punchng.com/feed/",
    "https://www.bbc.com/hausa/index.xml",
    
    # Duniya - Turanci
    "https://rss.cnn.com/rss/edition_world.rss",  # CNN World
    "https://feeds.bbci.co.uk/news/world/rss.xml",  # BBC World
    "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",  # NY Times World
    "https://www.aljazeera.com/xml/rss/all.xml",  # Al Jazeera
    "https://feeds.reuters.com/reuters/worldNews",  # Reuters
    "https://www.theguardian.com/world/rss",  # The Guardian
    "https://www.france24.com/en/rss",  # France 24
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

def get_image_from_entry(entry):
    if 'media_content' in entry:
        return entry.media_content[0]['url']
    if 'enclosures' in entry and entry.enclosures:
        return entry.enclosures[0]['href']
    if 'media_thumbnail' in entry:
        return entry.media_thumbnail[0]['url']
    summary = entry.get("summary", "")
    img = re.search(r'<img[^>]+src="([^">]+)"', summary)
    if img:
        return img.group(1)
    return None

def get_latest_news():
    history = load_history()
    random.shuffle(RSS_FEEDS) # kada mu rika farawa daga wata site iri ɗaya
    for feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:2]:
                link = entry.link
                if link not in history:
                    title_en = entry.title
                    summary_en = entry.get("summary", "")[:500].replace("<p>", "").replace("</p>", "")
                    image_url = get_image_from_entry(entry)
                    
                    # Idan daga BBC Hausa ne kada mu fassara
                    if "bbc.com/hausa" in link:
                        title_ha = title_en
                        summary_ha = summary_en
                    else:
                        try:
                            title_ha = translator.translate(title_en, dest='ha').text
                            time.sleep(1.5) # jinkirin da dakika 1.5 don kada google ya block
                            summary_ha = translator.translate(summary_en, dest='ha').text
                        except:
                            title_ha = title_en 
                            summary_ha = summary_en

                    history.append(link)
                    save_history(history)
                    return {
                        "title": title_ha, 
                        "summary": summary_ha, 
                        "link": link,
                        "image": image_url,
                        "source": feed.feed.get("title", "Jarida")
                    }
        except:
            continue
    return None

def post_to_facebook(news):
    message = f"📰 {news['title']}\n\n{news['summary']}\n\nTushe: {news['source']}\nKara karantawa: {news['link']}\n\n#DaularHausa #Labarai #News"
    
    if news.get("image"):
        url = f"https://graph.facebook.com/v27.0/{PAGE_ID}/photos"
        params = {"url": news['image'], "caption": message, "access_token": PAGE_ACCESS_TOKEN}
    else:
        url = f"https://graph.facebook.com/v27.0/{PAGE_ID}/feed"
        params = {"message": message, "access_token": PAGE_ACCESS_TOKEN}
    
    response = requests.post(url, params=params)
    return response.json()

def main():
    print(f"[{datetime.now()}] Ana binciken sabbin labarai na duniya...")
    if not PAGE_ACCESS_TOKEN or not PAGE_ID:
        print("❌ Kuskure: Token ko Page ID bai cika ba")
        return
    news = get_latest_news()
    if news:
        result = post_to_facebook(news)
        if "id" in result or "post_id" in result:
            print(f"✅ An yi post: {news['title']}")
        else:
            print(f"❌ Kuskure: {result}")
    else:
        print("Babu sabon labari")

if __name__ == "__main__":
    import random
    main()
