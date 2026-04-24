"""
Configuration management for Sermon Insight Extractor
Centralizes all configuration settings and paths
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Any, Dict
import json
import os
from dotenv import load_dotenv


def write_agent_debug_log(record: Dict[str, Any], *, flush: bool = False) -> None:
    """
    Append one NDJSON line to <project_root>/.cursor/debug.log.
    Used for agent/diagnostic tracing; must never break the app or pipeline.
    """
    try:
        root = Path(__file__).resolve().parent.parent
        path = root / ".cursor" / "debug.log"
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            if flush:
                f.flush()
                os.fsync(f.fileno())
    except Exception:
        pass

_dotenv_loaded = False


def load_dotenv_chain() -> None:
    """
    Load .env files from the project root and ancestor directories (e.g. Documents/Coding/.env).
    Outer files load first; inner files override so a repo-local .env wins over a shared one.
    Set DOTENV_PATH to load an extra file last (highest precedence).
    """
    global _dotenv_loaded
    if _dotenv_loaded:
        return
    project_root = Path(__file__).resolve().parent.parent
    chain: list[Path] = []
    for d in [project_root, *project_root.parents]:
        f = (d / ".env").resolve()
        if f.is_file():
            chain.append(f)
    for path in reversed(chain):
        load_dotenv(path, override=True)
    extra = os.environ.get("DOTENV_PATH")
    if extra:
        p = Path(extra).expanduser().resolve()
        if p.is_file():
            load_dotenv(p, override=True)
    if not chain and not (extra and Path(extra).expanduser().is_file()):
        load_dotenv()
    _dotenv_loaded = True


load_dotenv_chain()


@dataclass
class PathsConfig:
    """Configuration for file paths"""
    project_root: Path
    audio_dir: Path
    chunks_dir: Path
    transcripts_dir: Path
    raw_transcripts_dir: Path
    chunk_transcripts_dir: Path
    insights_dir: Path
    metadata_dir: Path
    video_ids_path: Path
    sermon_display_titles_path: Path
    
    def __post_init__(self):
        """Create directories if they don't exist"""
        for path in [
            self.audio_dir,
            self.chunks_dir,
            self.transcripts_dir,
            self.raw_transcripts_dir,
            self.chunk_transcripts_dir,
            self.insights_dir,
            self.metadata_dir,
            self.sermon_display_titles_path.parent,
        ]:
            path.mkdir(parents=True, exist_ok=True)


@dataclass
class ProcessingConfig:
    """Configuration for processing parameters"""
    chunk_duration: int = 1200  # seconds (20 minutes)
    chunk_overlap: int = 200     # seconds (3.3 minutes)
    max_workers: int = 5         # for parallel processing
    force_redownload: bool = False


@dataclass
class APIConfig:
    """Configuration for API settings"""
    openai_api_key: Optional[str] = None
    google_api_key: Optional[str] = None
    whisper_model: str = "gpt-4o-transcribe"
    insight_model: str = "gpt-4o"
    temperature: float = 0.3
    max_retries: int = 3
    api_delay: float = 0.2  # seconds between API calls
    
    def __post_init__(self):
        """Load API keys from environment if not provided"""
        if not self.openai_api_key:
            self.openai_api_key = os.getenv("OPENAI_API_KEY")
        if not self.google_api_key:
            self.google_api_key = os.getenv("GOOGLE_API_KEY")


@dataclass
class CostConfig:
    """Configuration for cost tracking"""
    whisper_cost_per_minute: float = 0.006  # $0.006 per minute
    gpt4o_input_cost_per_1k_tokens: float = 2.50  # $2.50 per 1M tokens
    gpt4o_output_cost_per_1k_tokens: float = 10.00  # $10.00 per 1M tokens
    track_costs: bool = True


@dataclass
class Config:
    """Main configuration class combining all configs"""
    paths: PathsConfig
    processing: ProcessingConfig = field(default_factory=ProcessingConfig)
    api: APIConfig = field(default_factory=APIConfig)
    cost: CostConfig = field(default_factory=CostConfig)
    
    @classmethod
    def from_project_root(cls, project_root: Optional[Path] = None) -> "Config":
        """
        Create configuration from project root
        
        Args:
            project_root: Path to project root. If None, auto-detects from this file.
        
        Returns:
            Config instance
        """
        if project_root is None:
            # Auto-detect project root (2 levels up from src/config.py)
            # src/config.py -> src/ -> sermon-insight-extractor/
            project_root = Path(__file__).parent.parent
        
        project_root = Path(project_root)
        
        # Define paths
        paths = PathsConfig(
            project_root=project_root,
            audio_dir=project_root / "src" / "transcript" / "data" / "audio",
            chunks_dir=project_root / "src" / "transcript" / "data" / "audio_chunks",
            transcripts_dir=project_root / "src" / "transcript" / "data" / "transcripts",
            raw_transcripts_dir=project_root / "src" / "transcript" / "data" / "raw_transcripts",
            chunk_transcripts_dir=project_root / "src" / "transcript" / "data" / "chunk_transcripts",
            insights_dir=project_root / "src" / "transcript" / "data" / "insights",
            metadata_dir=project_root / "src" / "scraper" / "data" / "metadata",
            video_ids_path=project_root / "src" / "scraper" / "data" / "video_ids.json",
            sermon_display_titles_path=project_root / "data" / "sermon_display_titles.json",
        )
        
        return cls(
            paths=paths,
            processing=ProcessingConfig(),
            api=APIConfig(),
            cost=CostConfig(),
        )
    
    def validate(self) -> bool:
        """
        Validate configuration
        
        Returns:
            True if valid, raises ValueError if invalid
        """
        if not self.api.openai_api_key:
            raise ValueError("OPENAI_API_KEY not set in environment or config")
        
        if not self.paths.video_ids_path.exists():
            raise FileNotFoundError(
                f"Video IDs file not found: {self.paths.video_ids_path}"
            )
        
        return True


# Global config instance (can be overridden)
_config: Optional[Config] = None


def get_config(project_root: Optional[Path] = None) -> Config:
    """
    Get global configuration instance
    
    Args:
        project_root: Optional project root path
    
    Returns:
        Config instance
    """
    global _config
    if _config is None:
        _config = Config.from_project_root(project_root)
    return _config


def set_config(config: Config) -> None:
    """
    Set global configuration instance
    
    Args:
        config: Config instance to use
    """
    global _config
    _config = config

