import os
import re
import json
import html
from pathlib import Path
from datetime import datetime, timezone, timedelta

import feedparser
import requests
from openai import OpenAI

# Saitunan aikin
PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
PAGE_TOKEN = os.getenv("FACEBOOK_PAGE_TOKEN")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")

GRAPH_VERSION = "v27.0"
STATE_FILE = Path("data/published.json")

# Kafafen labarai na farko
NEWS_FEEDS = {
    "BBC News Africa": "https://feeds.bbci.co.uk/news/world/africa/rss.xml",
    "BBC News World": "https://feeds.bbci.co.uk/news/world/rss.xml",
}

def clean_text(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()

def load_published():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []

def save_published(items):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(
        json.dumps(items[-500:], ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def get_news():
    published = set(load_published())
    articles = []
    now = datetime.now(timezone.utc)

    for source, url in NEWS_FEEDS.items():
        try:
            feed = feedparser.parse(url)

            for item in feed.entries:
                link = item.get("link", "").strip()
                title = clean_text(item.get("title", ""))
                summary = clean_text(item.get("summary", ""))

                if not link or not title or link in published:
                    continue

                date_info = item.get("published_parsed")

                if not date_info:
                    continue

                published_date = datetime(
                    *date_info[:6], tzinfo=timezone.utc
                )

                # Kada a wallafa tsohon labari
                if now - published_date > timedelta(hours=12):
                    continue

                articles.append({
                    "source": source,
                    "title": title,
                    "summary": summary[:2500],
                    "link": link,
                    "date": published_date
                })

        except Exception as error:
            print(f"An samu matsala wajen karanta {source}: {error}")

    articles.sort(key=lambda x: x["date"], reverse=True)
    return articles

def write_hausa(article):
    client = OpenAI(api_key=OPENAI_KEY)

    prompt = f"""
Ka yi aikin ɗan jaridar gidan jarida mai suna Daular Kasar Hausa.

Ka rubuta rahoton wannan labari cikin ingantacciyar Hausa.

KA'IDOJI:
1. Ka yi amfani da bayanan da aka kawo kawai.
2. Kada ka ƙirƙiri suna, adadi, lokaci ko wani bayani.
3. Kada ka gabatar da zargi a matsayin tabbataccen abu.
4. Idan bayanin bai isa rubuta sahihin rahoto ba, ka mayar da kalmar SKIP kawai.
5. Ka rubuta kanun labari mai jan hankali amma ba na yaudara ba.
6. Ka rubuta taƙaitaccen rahoto mai sauƙin fahimta.
7. Ka ƙara hashtags masu dacewa.
8. Kada ka ƙirƙiri wani sabon bayani da ba ya cikin tushen labarin.

TUSHEN LABARI: {article['source']}
KANUN LABARI: {article['title']}
TAƘAITACCEN BAYANI: {article['summary']}

Ka fitar da rahoton Hausa kawai.
"""

    response = client.responses.create(
        model=OPENAI_MODEL,
        input=prompt
    )

    return response.output_text.strip()

def publish_to_facebook(message):
    url = f"https://graph.facebook.com/{GRAPH_VERSION}/{PAGE_ID}/feed"

    response = requests.post(
        url,
        data={
            "message": message,
            "access_token": PAGE_TOKEN
        },
        timeout=30
    )

    response.raise_for_status()
    return response.json()

def main():
    if not OPENAI_KEY or not PAGE_ID or not PAGE_TOKEN:
        raise RuntimeError(
            "Ba a saka dukkan GitHub Secrets da ake bukata ba."
        )

    articles = get_news()

    if not articles:
        print("Babu sabon labari da ya cika sharuddan yanzu.")
        return

    # Labari guda daya kawai a kowane zagaye
    article = articles[0]

    report = write_hausa(article)

    if not report or report.upper() == "SKIP":
        print("An tsallake labarin saboda rashin isasshen bayani.")
        return

    message = (
        f"{report}\n\n"
        f"Rahoto: {article['source']}\n"
        f"Karanta cikakken bayani: {article['link']}\n\n"
        "#DaularKasarHausa #LabaranDuniya"
    )

    result = publish_to_facebook(message)

    published = load_published()
    published.append(article["link"])
    save_published(published)

    print("An wallafa labari cikin nasara!")
    print("Facebook Post ID:", result.get("id"))

if __name__ == "__main__":
    main()
