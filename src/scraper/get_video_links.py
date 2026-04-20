# Script to scrape or load YouTube video URLs from a channel or playlist

import os
import sys
import requests
import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
from src.config import load_dotenv_chain

load_dotenv_chain()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Constants
YOUTUBE_API_URL = "https://www.googleapis.com/youtube/v3"
# Default sermon corpus: https://www.youtube.com/playlist?list=PLFrHDxoEf4t3okhsgI0XNaRdAx6NqJJAP
PLAYLIST_ID = "PLFrHDxoEf4t3okhsgI0XNaRdAx6NqJJAP"
MAX_RESULTS = 50  # Max allowed per API call

def get_videos_from_playlist(playlist_id):
    videos = []
    next_page_token = None

    while True:
        params = {
            "part": "snippet",
            "playlistId": playlist_id,
            "maxResults": MAX_RESULTS,
            "pageToken": next_page_token,
            "key": GOOGLE_API_KEY
        }

        response = requests.get(f"{YOUTUBE_API_URL}/playlistItems", params=params)
        data = response.json()

        for item in data.get("items", []):
            snippet = item["snippet"]
            video_id = snippet["resourceId"]["videoId"]
            videos.append(video_id)

        next_page_token = data.get("nextPageToken")
        if not next_page_token:
            break

    return videos

if __name__ == "__main__":
    video_ids = get_videos_from_playlist(PLAYLIST_ID)

    # Load existing video IDs to merge (don't overwrite manually added videos)
    existing_video_ids = []
    video_ids_path = _ROOT / "src" / "scraper" / "data" / "video_ids.json"
    if video_ids_path.exists():
        try:
            with open(video_ids_path, "r") as f:
                existing_video_ids = json.load(f)
        except:
            existing_video_ids = []
    
    # Merge playlist videos with existing videos (avoid duplicates)
    all_video_ids = list(set(existing_video_ids + video_ids))
    
    # Save merged list to JSON file
    video_ids_path.parent.mkdir(parents=True, exist_ok=True)
    with open(video_ids_path, "w") as f:
        json.dump(all_video_ids, f, indent=2)

    new_videos = len(all_video_ids) - len(existing_video_ids)
    print(f"✅ Saved {len(all_video_ids)} total video IDs to {video_ids_path}")
    if new_videos > 0:
        print(f"   Added {new_videos} new videos from playlist")
    else:
        print(f"   No new videos (all playlist videos already in list)")
