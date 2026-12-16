import os
import requests
import feedparser
import sys

PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_TOKEN")
PAGE_ID = "118812312172855"
RSS_URL = "https://www.bbc.com/hausa/index.xml" 

print("=================================")
print("=== BOT YA FARA AIKI DAULAH ===")
print("=================================")
print(f"Token yana nan?: {'EH' if PAGE_ACCESS_TOKEN else 'BA YA NAN'}")

def post_to_facebook(news):
    print("Ana kokarin wallafawa zuwa Facebook...")
    message = f"📰 {news['title']}\n\n{news['summary']}\n\nTushe: {news['source']}\nKara karantawa: {news['link']}"
    url = f"https://graph.facebook.com/v27.0/{PAGE_ID}/feed"
    params = {"message": message, "access_token": PAGE_ACCESS_TOKEN}
    try:
        response = requests.post(url, data=params)
        print("Facebook Response:", response.json())
        if 'id' in response.json():
            print("SUCCESS: An wallafa post!")
    except Exception as e:
        print("Kuskuren wallafa:", e)

def get_latest_news():
    print("Ana daukar labari daga BBC Hausa...")
    feed = feedparser.parse(RSS_URL)
    print(f"An sami labarai: {len(feed.entries)}")
    if len(feed.entries) > 0:
        latest = feed.entries[0]
        news = {
            "title": latest.title, 
            "summary": latest.summary[:300] + "...", 
            "link": latest.link, 
            "source": "BBC Hausa"
        }
        print(f"An sami labari: {news['title']}")
        return news
    print("Babu sabon labari a yanzu")
    return None

if __name__ == "__main__":
    news = get_latest_news()
    if news:
        post_to_facebook(news)
    else:
        print("Ba a wallafa komai ba")
    print("=== BOT YA KARE ===")
