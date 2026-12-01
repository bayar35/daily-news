import os
import json
import re
from datetime import datetime, timedelta, timezone
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi

# GitHub Secrets эсвэл шууд бичсэн түлхүүрийг авах
API_KEY = os.environ.get("YOUTUBE_API_KEY", "AIzaSyC2tDkhkMUrVKzKW3Y75KyazPQJaSORw90")

youtube = build("youtube", "v3", developerKey=API_KEY)

def is_english(text):
    # Гарчиг дотор зөвхөн англи/латин үсэг болон энгийн тэмдэгт байгаа эсэхийг шалгах
    return bool(re.match(r'^[\x00-\x7F\u2013\u2014\u2018\u2019\u201C\u201D]+$', text))

def get_short_sentences(text, max_sentences=4):
    clean_text = re.sub(r'\s+', ' ', text).strip()
    sentences = re.split(r'(?<=[.!?])\s+', clean_text)
    selected = [s for s in sentences if len(s) > 15][:max_sentences]
    return " ".join(selected) if selected else clean_text[:350] + "..."

def get_daily_news():
    yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()

    request = youtube.search().list(
        part="snippet",
        q="US world news today",
        type="video",
        relevanceLanguage="en",
        regionCode="US",
        publishedAfter=yesterday,
        maxResults=15,
        order="viewCount"
    )
    response = request.execute()
    news_list = []

    for item in response.get("items", []):
        title = item["snippet"]["title"]
        if not is_english(title):
            continue

        video_id = item["id"]["videoId"]
        channel = item["snippet"]["channelTitle"]
        url = f"https://www.youtube.com/watch?v={video_id}"

        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['en'])
            full_text = " ".join([t['text'] for t in transcript])
            summary = get_short_sentences(full_text, max_sentences=4)
        except Exception:
            desc = item["snippet"]["description"]
            summary = get_short_sentences(desc, max_sentences=4)

        news_list.append({
            "title": title,
            "channel": channel,
            "summary": summary,
            "url": url
        })

        if len(news_list) >= 10:
            break

    with open("news.json", "w", encoding="utf-8") as f:
        json.dump(news_list, f, ensure_ascii=False, indent=2)

    print(f"✅ Нийт {len(news_list)} цэвэр англи мэдээг 'news.json' файлд хадгаллаа.")

if __name__ == "__main__":
    get_daily_news()



