"""
LLM: extract a short sermon message/series theme from the opening of a transcript.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Optional

_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from openai import OpenAI
from src.config import load_dotenv_chain, get_config

load_dotenv_chain()

THEME_PROMPT = """Read only the BEGINNING of this sermon transcript (the speaker's opening minutes).

Task: Extract the short, memorable title or theme for THIS message — the phrase the speaker uses to name the sermon or series installment (often 3–8 words, sometimes with commas or "and"). Examples: "Limits, Levels, and Loops" or "Grace Where You Are".

Rules:
- Output a single line of plain text only. No quotation marks around the whole answer.
- At most 15 words. Do not write a summary of the sermon.
- If the speaker never gives a distinct theme name in the opening, reply with exactly: NONE

Transcript opening:
"""

MAX_OPENING_CHARS = 14_000


def _client() -> OpenAI:
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def extract_sermon_theme_title(
    transcript_text: str,
    video_id: Optional[str] = None,
) -> Optional[str]:
    """
    Returns a short theme string, or None if not found / error.
    """
    if not (transcript_text or "").strip():
        return None
    opening = transcript_text.strip()[:MAX_OPENING_CHARS]
    try:
        cfg = get_config()
        model = cfg.api.insight_model
        client = _client()
        r = client.chat.completions.create(
            model=model,
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": "You name sermon themes from how the speaker introduces the message. Obey the output format exactly.",
                },
                {"role": "user", "content": THEME_PROMPT + "\n" + opening},
            ],
        )
        raw = (r.choices[0].message.content or "").strip()
        raw = re.sub(r"^[\"']|[\"']$", "", raw).strip()
        if not raw or raw.upper() == "NONE" or raw.upper().startswith("NONE "):
            return None
        if len(raw) > 200:
            raw = raw[:200]
        return raw
    except Exception:
        return None
