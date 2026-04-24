import os
import sys
import json
import time
import requests
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
from src.config import load_dotenv_chain, get_config

load_dotenv_chain()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
assert GOOGLE_API_KEY, "❌ GOOGLE_API_KEY not found in .env"

# === Paths (same as web app / pipeline: src/scraper/data/metadata) ===
_cfg = get_config(_ROOT)
METADATA_DIR = _cfg.paths.metadata_dir
METADATA_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_IDS_PATH = _cfg.paths.video_ids_path
ALL_METADATA_PATH = METADATA_DIR / "all_metadata.json"

# === Fetch metadata for a single video ===
def fetch_video_metadata(video_id):
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        "part": "snippet,contentDetails,statistics,status",
        "id": video_id,
        "key": GOOGLE_API_KEY
    }
    
    try:
        response = requests.get(url, params=params)
        
        # Handle different response codes (following API docs)
        if response.status_code == 200:
            data = response.json()
            items = data.get("items")
            if items:
                return items[0]
            else:
                print(f"⚠️ No metadata found for {video_id}")
                return None
        elif response.status_code == 403:
            error_data = response.json()
            if "quotaExceeded" in error_data.get("error", {}).get("errors", [{}])[0].get("reason", ""):
                print("❌ YouTube API quota exceeded")
            elif "keyInvalid" in error_data.get("error", {}).get("errors", [{}])[0].get("reason", ""):
                print("❌ Invalid YouTube API key")
            else:
                print(f"❌ YouTube API access denied: {error_data}")
            return None
        elif response.status_code == 400:
            print(f"❌ Bad request for {video_id}: {response.text}")
            return None
        else:
            print(f"❌ YouTube API error {response.status_code}: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON response: {e}")
        return None

# === Main ===
def main():
    with open(VIDEO_IDS_PATH) as f:
        video_ids = json.load(f)

    all_metadata = []

    for vid in video_ids:
        print(f"\n📥 Fetching metadata for {vid}")
        metadata = fetch_video_metadata(vid)
        if metadata:
            title = metadata.get("snippet", {}).get("title", "Unknown Title")
            print(f"🎬 Title: {title}")

            with open(METADATA_DIR / f"{vid}.json", "w", encoding="utf-8") as f_out:
                json.dump(metadata, f_out, indent=2, ensure_ascii=False)

            all_metadata.append(metadata)
            print(f"✅ Saved metadata: {vid}.json")
        else:
            print(f"❌ Skipped saving for {vid}")

        time.sleep(0.2)  # polite delay for rate limits

    # Save all metadata in one file
    with open(ALL_METADATA_PATH, "w", encoding="utf-8") as f_all:
        json.dump(all_metadata, f_all, indent=2, ensure_ascii=False)
    print(f"\n📦 Saved all metadata to: {ALL_METADATA_PATH}")

if __name__ == "__main__":
    main()
