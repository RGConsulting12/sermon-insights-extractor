"""
User-editable display titles and LLM-extracted sermon theme titles.
Precedence: user override > LLM theme > YouTube metadata title.
Persisted in data/sermon_display_titles.json.
"""
from __future__ import annotations

import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

from src.utils.stored_youtube_metadata import resolve_sermon_title


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _titles_path() -> Path:
    from src.config import get_config
    return get_config().paths.sermon_display_titles_path


def _load_store() -> Dict[str, Any]:
    path = _titles_path()
    if not path.is_file():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError, TypeError):
        return {}


def _save_store(store: Dict[str, Any]) -> None:
    path = _titles_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(store, indent=2, ensure_ascii=False)
    fd, tmp = tempfile.mkstemp(
        dir=path.parent, prefix=".sermon_titles_", suffix=".tmp"
    )
    try:
        with open(fd, "w", encoding="utf-8") as f:
            f.write(payload)
        Path(tmp).replace(path)
    except OSError:
        try:
            Path(tmp).unlink(missing_ok=True)
        except OSError:
            pass
        raise


def get_title_info(video_id: str) -> Dict[str, Any]:
    """Resolved display title and provenance for API and UI."""
    youtube_title = resolve_sermon_title(video_id)
    rec = _load_store().get(video_id)
    if not isinstance(rec, dict):
        rec = {}
    user = (rec.get("user_title") or "").strip()
    llm = (rec.get("llm_theme") or "").strip()

    if user:
        return {
            "display_title": user,
            "source": "user",
            "youtube_title": youtube_title,
            "user_title": user,
            "llm_theme": llm or None,
            "user_updated_at": rec.get("user_updated_at"),
            "llm_extracted_at": rec.get("llm_extracted_at"),
        }
    if llm:
        return {
            "display_title": llm,
            "source": "llm",
            "youtube_title": youtube_title,
            "user_title": None,
            "llm_theme": llm,
            "user_updated_at": None,
            "llm_extracted_at": rec.get("llm_extracted_at"),
        }
    return {
        "display_title": youtube_title,
        "source": "youtube",
        "youtube_title": youtube_title,
        "user_title": None,
        "llm_theme": None,
        "user_updated_at": None,
        "llm_extracted_at": None,
    }


def get_effective_display_title(video_id: str) -> str:
    return get_title_info(video_id)["display_title"]


def set_user_title(video_id: str, title: str) -> Dict[str, Any]:
    """Persist user override; empty string clears only the override."""
    t = (title or "").strip()
    store = _load_store()
    if not t:
        return clear_user_title(video_id)
    rec = store.get(video_id)
    if not isinstance(rec, dict):
        rec = {}
    rec["user_title"] = t
    rec["user_updated_at"] = _utc_now_iso()
    store[video_id] = rec
    _save_store(store)
    return get_title_info(video_id)


def clear_user_title(video_id: str) -> Dict[str, Any]:
    """Remove user override; display falls back to LLM theme or YouTube."""
    store = _load_store()
    if video_id not in store:
        return get_title_info(video_id)
    rec = store.get(video_id)
    if not isinstance(rec, dict):
        del store[video_id]
    else:
        rec.pop("user_title", None)
        rec.pop("user_updated_at", None)
        if (rec.get("llm_theme") or "").strip() or rec.get("llm_extracted_at"):
            slim = {k: rec[k] for k in ("llm_theme", "llm_extracted_at") if k in rec}
            store[video_id] = slim
        else:
            del store[video_id]
    _save_store(store)
    return get_title_info(video_id)


def set_llm_theme(video_id: str, theme: str) -> None:
    """Store LLM-extracted theme; keeps any existing user override."""
    t = (theme or "").strip()
    store = _load_store()
    rec = store.get(video_id)
    if not isinstance(rec, dict):
        rec = {}
    if not t:
        rec.pop("llm_theme", None)
        rec.pop("llm_extracted_at", None)
    else:
        rec["llm_theme"] = t
        rec["llm_extracted_at"] = _utc_now_iso()
    if rec:
        store[video_id] = rec
    elif video_id in store:
        del store[video_id]
    _save_store(store)
