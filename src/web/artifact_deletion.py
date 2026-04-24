"""
Delete on-disk pipeline artifacts (audio, chunks, transcripts, insights, embeddings, etc.)
for a single video. Used by the Flask admin UI and JSON API.
"""
import json
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Set

if TYPE_CHECKING:
    from src.config import Config
    from src.utils.semantic_search import SemanticSearch

# YouTube-style IDs: alnum, underscore, dash
VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{6,32}$")

TARGET_AUDIO = "audio"
TARGET_CHUNKS = "chunks"
TARGET_CHUNK_TRANSCRIPTS = "chunk_transcripts"
TARGET_TRANSCRIPT = "transcript"
TARGET_INSIGHTS = "insights"
TARGET_EMBEDDINGS = "embeddings"
TARGET_METADATA = "metadata"
TARGET_FULL = "full"

ALL_TARGETS = frozenset(
    {
        TARGET_AUDIO,
        TARGET_CHUNKS,
        TARGET_CHUNK_TRANSCRIPTS,
        TARGET_TRANSCRIPT,
        TARGET_INSIGHTS,
        TARGET_EMBEDDINGS,
        TARGET_METADATA,
        TARGET_FULL,
    }
)


def validate_video_id(video_id: str) -> bool:
    if not video_id or ".." in video_id:
        return False
    return bool(VIDEO_ID_RE.match(video_id))


def _is_under(path: Path, root: Path) -> bool:
    try:
        path = path.resolve()
        root = root.resolve()
        return path == root or root in path.parents
    except OSError:
        return False


def _unlink_file(path: Path, root: Path) -> bool:
    if not path.is_file() or not _is_under(path, root):
        return False
    try:
        path.unlink()
        return True
    except OSError:
        return False


def _rmtree_dir(path: Path, root: Path) -> bool:
    if not path.is_dir() or not _is_under(path, root):
        return False
    try:
        shutil.rmtree(path)
        return True
    except OSError:
        return False


def get_artifact_status(
    config: "Config", video_id: str, embedded_ids: Set[str]
) -> Dict[str, bool]:
    paths = config.paths
    audio = paths.audio_dir / f"{video_id}.mp3"
    chunks = paths.chunks_dir / video_id
    chunk_tx = paths.chunk_transcripts_dir / video_id
    raw_tx = paths.raw_transcripts_dir / f"{video_id}.txt"
    alt_tx = paths.transcripts_dir / f"{video_id}.txt"
    insights = paths.insights_dir / f"{video_id}_insights.json"
    metadata = paths.metadata_dir / f"{video_id}.json"
    return {
        "has_audio": audio.is_file(),
        "has_chunks": chunks.is_dir() and any(chunks.glob("*.mp3")),
        "has_chunk_transcripts": chunk_tx.is_dir() and any(chunk_tx.iterdir()),
        "has_transcript": raw_tx.is_file() or alt_tx.is_file(),
        "has_insights": insights.is_file(),
        "has_metadata": metadata.is_file(),
        "has_embeddings": video_id in embedded_ids,
    }


@dataclass
class DeletionResult:
    video_id: str
    target: str
    removed: List[str] = field(default_factory=list)
    not_found: List[str] = field(default_factory=list)
    side_effects: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "video_id": self.video_id,
            "target": self.target,
            "removed": self.removed,
            "not_found": self.not_found,
            "side_effects": self.side_effects,
            "errors": self.errors,
            "ok": not self.errors,
        }


def _remove_from_video_ids(config: "Config", video_id: str) -> bool:
    p = config.paths.video_ids_path
    if not p.exists():
        return False
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return False
    if not isinstance(data, list):
        return False
    new_data = [x for x in data if x != video_id]
    if len(new_data) == len(data):
        return False
    with open(p, "w", encoding="utf-8") as f:
        json.dump(new_data, f, indent=2)
    return True


def _remove_progress_for_video(project_root: Path, video_id: str, progress_file: Path) -> bool:
    if not progress_file.exists():
        return False
    try:
        with open(progress_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return False
    videos = data.get("videos") or {}
    if video_id not in videos:
        return False
    del videos[video_id]
    data["videos"] = videos
    if data.get("current_video") == video_id:
        data["current_video"] = None
    with open(progress_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return True


def _filter_costs_for_video(cost_file: Path, video_id: str) -> bool:
    if not cost_file.exists():
        return False
    try:
        with open(cost_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return False
    entries: List[Dict] = data.get("entries", [])
    new_entries = [e for e in entries if (e or {}).get("metadata", {}).get("video_id") != video_id]
    if len(new_entries) == len(entries):
        return False
    total = sum((e or {}).get("cost", 0) or 0 for e in new_entries)
    by_service: Dict[str, float] = {}
    by_video: Dict[str, float] = {}
    for e in new_entries:
        if not e:
            continue
        by_service[e["service"]] = by_service.get(e["service"], 0) + e.get("cost", 0)
        vid = (e.get("metadata") or {}).get("video_id", "unknown")
        by_video[vid] = by_video.get(vid, 0) + e.get("cost", 0)
    out = {
        "entries": new_entries,
        "summary": {
            "total_cost": total,
            "by_service": by_service,
            "by_video": by_video,
            "entry_count": len(new_entries),
        },
    }
    with open(cost_file, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return True


def delete_artifacts(
    *,
    project_root: Path,
    config: "Config",
    video_id: str,
    target: str,
    semantic_search: "SemanticSearch",
    progress_file: Path,
) -> DeletionResult:
    result = DeletionResult(video_id=video_id, target=target)
    root = project_root

    if not validate_video_id(video_id):
        result.errors.append("Invalid video_id")
        return result

    t = (target or "").strip().lower()
    if t not in ALL_TARGETS:
        result.errors.append(f"Invalid target. Allowed: {sorted(ALL_TARGETS)}")
        return result

    paths = config.paths

    def do_audio() -> None:
        p = paths.audio_dir / f"{video_id}.mp3"
        if p.is_file():
            if _unlink_file(p, root):
                result.removed.append("audio: mp3")
            else:
                result.errors.append("Could not remove audio file")
        else:
            result.not_found.append("audio")

    def do_chunks() -> None:
        d = paths.chunks_dir / video_id
        if d.is_dir():
            if _rmtree_dir(d, root):
                result.removed.append("audio_chunks/ directory")
            else:
                result.errors.append("Could not remove chunks directory")
        else:
            result.not_found.append("chunks")

    def do_chunk_transcripts() -> None:
        d = paths.chunk_transcripts_dir / video_id
        if d.is_dir():
            if _rmtree_dir(d, root):
                result.removed.append("chunk_transcripts/ directory")
            else:
                result.errors.append("Could not remove chunk_transcripts directory")
        else:
            result.not_found.append("chunk_transcripts")

    def do_transcript() -> None:
        raw = paths.raw_transcripts_dir / f"{video_id}.txt"
        alt = paths.transcripts_dir / f"{video_id}.txt"
        found = False
        for p in (raw, alt):
            if p.is_file():
                if _unlink_file(p, root):
                    result.removed.append(f"transcript: {p.name}")
                    found = True
        if not found:
            result.not_found.append("transcript")

    def do_insights() -> None:
        p = paths.insights_dir / f"{video_id}_insights.json"
        if p.is_file():
            if _unlink_file(p, root):
                result.removed.append("insights json")
            else:
                result.errors.append("Could not remove insights file")
        else:
            result.not_found.append("insights")

    def do_metadata() -> None:
        p = paths.metadata_dir / f"{video_id}.json"
        if p.is_file():
            if _unlink_file(p, root):
                result.removed.append("metadata")
            else:
                result.errors.append("Could not remove metadata file")
        else:
            result.not_found.append("metadata")

    def do_embeddings() -> None:
        semantic_search._load_embeddings()
        if semantic_search.remove_video_embeddings(video_id):
            result.removed.append("embeddings (index entry)")
        else:
            result.not_found.append("embeddings")

    if t == TARGET_FULL:
        do_audio()
        do_chunks()
        do_chunk_transcripts()
        do_transcript()
        do_insights()
        do_embeddings()
        do_metadata()
        if _remove_from_video_ids(config, video_id):
            result.side_effects.append("removed from video_ids.json")
        if _remove_progress_for_video(root, video_id, progress_file):
            result.side_effects.append("cleared pipeline progress for video")
        cost_file = root / "data" / "costs.json"
        if _filter_costs_for_video(cost_file, video_id):
            result.side_effects.append("removed cost entries for video")
        return result

    # Granular
    if t == TARGET_AUDIO:
        do_audio()
    elif t == TARGET_CHUNKS:
        do_chunks()
    elif t == TARGET_CHUNK_TRANSCRIPTS:
        do_chunk_transcripts()
    elif t == TARGET_TRANSCRIPT:
        do_transcript()
    elif t == TARGET_INSIGHTS:
        do_insights()
    elif t == TARGET_METADATA:
        do_metadata()
    elif t == TARGET_EMBEDDINGS:
        do_embeddings()

    return result
