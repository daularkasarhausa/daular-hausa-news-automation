import os
import requests
import feedparser

PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_TOKEN")
PAGE_ID = "118812312172855"  # ID din Daular Kasar Hausa

RSS_URL = "https://www.bbc.com/hausa/index.xml" 

def post_to_facebook(news):
    message = f"📰 {news['title']}\n\n{news['summary']}\n\nTushe: {news['source']}\nKara karantawa: {news['link']}"
    url = f"https://graph.facebook.com/v27.0/{PAGE_ID}/feed"
    params = {"message": message, "access_token": PAGE_ACCESS_TOKEN}
    response = requests.post(url, data=params)
    print("Facebook Response:", response.json())
    return response.json()

def get_latest_news():
    print("Ana daukar labari daga BBC Hausa...")
    feed = feedparser.parse(RSS_URL)
    if len(feed.entries) > 0:
        latest = feed.entries[0]
        news = {
            "title": latest.title,
            "summary": latest.summary[:200] + "...",
            "link": latest.link,
            "source": "BBC Hausa"
        }
        print(f"An sami labari: {news['title']}")
        return news
    else:
        print("Babu sabon labari")
        return None

if __name__ == "__main__":
    news = get_latest_news()
    if news:
        post_to_facebook(news)
    else:
        print("Ba a wallafa komai ba")
