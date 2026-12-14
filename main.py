import os
import requests
import feedparser

PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_TOKEN")
PAGE_ID = "118812312172855"
RSS_URL = "https://www.bbc.com/hausa/index.xml" 

def post_to_facebook(news):
    message = f"📰 {news['title']}\n\n{news['summary']}\n\nTushe: {news['source']}\nKara karantawa: {news['link']}"
    url = f"https://graph.facebook.com/v27.0/{PAGE_ID}/feed"
    params = {"message": message, "access_token": PAGE_ACCESS_TOKEN}
    response = requests.post(url, data=params)
    print("Facebook Response:", response.json())
    if response.status_code == 200:
        print("SUCCESS: An wallafa post!")
    else:
        print("ERROR:", response.text)

def get_latest_news():
    print("Ana daukar labari daga BBC Hausa...")
    feed = feedparser.parse(RSS_URL)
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
    else:
        print("Babu sabon labari")
        return None

if __name__ == "__main__":
    news = get_latest_news()
    if news:
        post_to_facebook(news)
