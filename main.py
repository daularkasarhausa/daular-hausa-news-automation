def post_to_facebook(news):
    message = f"📰 {news['title']}\n\n{news['summary']}\n\nTushe: {news['source']}\nKara karantawa: {news['link']}\n\n#DaularHausa #Labarai #News"
    
    # Na ɗan lokaci: mu yi amfani da /feed kawai don gwaji
    url = f"https://graph.facebook.com/v27.0/{PAGE_ID}/feed"
    params = {"message": message, "access_token": PAGE_ACCESS_TOKEN}
    
    response = requests.post(url, params=params)
    print("Facebook Response:", response.json()) # Wannan zai nuna mana kuskuren a log
    return response.json()
