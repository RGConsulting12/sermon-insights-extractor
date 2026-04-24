"""
Load YouTube video metadata from on-disk storage: per-video {id}.json
or combined all_metadata.json (array from the Data API). Used by the web app
and pipeline so titles match what YouTube shows.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional


def _paths():
    from src.config import get_config
    return get_config().paths


def _metadata_json_paths(video_id: str) -> List[Path]:
    p = _paths()
    root = p.project_root
    return [
        p.metadata_dir / f"{video_id}.json",
        root / "data" / "metadata" / f"{video_id}.json",
    ]


def find_metadata_json_path(video_id: str) -> Optional[Path]:
    for path in _metadata_json_paths(video_id):
        if path.is_file():
            return path
    return None


def _all_metadata_json_bundle_paths() -> List[Path]:
    p = _paths()
    root = p.project_root
    return [
        p.metadata_dir / "all_metadata.json",
        root / "data" / "metadata" / "all_metadata.json",
    ]


_bundled_youtube_index: Optional[Dict[str, dict]] = None
_bundled_youtube_index_mtime: float = -2.0


def _get_bundled_youtube_index() -> Dict[str, dict]:
    global _bundled_youtube_index, _bundled_youtube_index_mtime
    paths = [p for p in _all_metadata_json_bundle_paths() if p.is_file()]
    mtime = max((p.stat().st_mtime for p in paths), default=-1.0)
    if _bundled_youtube_index is not None and mtime == _bundled_youtube_index_mtime:
        return _bundled_youtube_index
    idx: Dict[str, dict] = {}
    for p in paths:
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                continue
            for item in data:
                if not isinstance(item, dict):
                    continue
                vid = item.get("id")
                if not vid or not isinstance(vid, str) or len(vid) < 5:
                    continue
                if vid not in idx:
                    idx[vid] = item
        except (OSError, json.JSONDecodeError, TypeError):
            continue
    _bundled_youtube_index = idx
    _bundled_youtube_index_mtime = mtime
    return _bundled_youtube_index


def get_youtube_metadata_raw(video_id: str) -> Optional[Dict]:
    """
    YouTube #video object: per-file {id}.json, else a row in all_metadata.json.
    """
    for path in _metadata_json_paths(video_id):
        if not path.is_file():
            continue
        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                return raw
        except (OSError, json.JSONDecodeError, TypeError):
            continue
    return _get_bundled_youtube_index().get(video_id)


def coerce_title_from_youtube_stored_dict(raw: object) -> Optional[str]:
    if not isinstance(raw, dict):
        return None
    snippet = raw.get("snippet")
    if isinstance(snippet, dict):
        t = snippet.get("title")
        if t is not None and str(t).strip():
            return str(t).strip()
    for key in ("title", "fulltitle", "alt_title", "track"):
        v = raw.get(key)
        if v is not None and str(v).strip():
            return str(v).strip()
    return None


def resolve_sermon_title(video_id: str) -> str:
    """
    Display title from YouTube (or tool) metadata only — never the LLM insight summary.
    """
    raw = get_youtube_metadata_raw(video_id)
    t = coerce_title_from_youtube_stored_dict(raw) if raw else None
    if t:
        return t
    return f"Unknown Title ({video_id})"
