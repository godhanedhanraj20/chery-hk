import re
import os
from typing import Dict, Any, List, Tuple

try:
    from .utils import clean_filename, clean_title
except ImportError:
    from utils import clean_filename, clean_title

# Centralized Regex Patterns
PATTERNS = {
    # e.g., S01E02, S1E2, Season 1 Episode 2
    "season_episode": r"(?i)(?:s(?:eason)?\s*(\d{1,2}))?\s*(?:e(?:pisode)?\s*(\d{1,4}))",
    # e.g., E01E02E03
    "multi_episode": r"(?i)(?:e\d{1,4})+",
    # e.g., S01E01-E12, 01-12
    "episode_range": r"(?i)(?:e(?:pisode)?\s*\d{1,4}\s*-\s*e(?:pisode)?\s*\d{1,4}|\d{2,4}\s*-\s*\d{2,4})",
    "quality": r"(?i)(2160p|1080p|720p|480p|360p|4K|8K)",
    "source": r"(?i)\b(WEB-DL|WEBRip|HDRip|BDRip|BRRip|BluRay|Blu-Ray|HDTV|PDTV|Screener|DVDSrc|DVDRip|CAMRip|TS|TC|TELESYNC)\b",
    "codec": r"(?i)\b(x264|x265|h264|h265|HEVC|AV1|XviD|DivX)\b",
    "year": r"\b(19\d{2}|20[0-3]\d)\b",
    "audio": r"(?i)\b(Hindi|English|Tamil|Telugu|Malayalam|Kannada|Spanish|French|German|Italian|Japanese|Korean|Chinese|Dual Audio|Multi Audio|Dual)\b",
    "subtitles": r"(?i)\b(sub|subs|subtitle|subtitles|multi-sub|esub)\b"
}

def parse_media(filename: str) -> Dict[str, Any]:
    """Parses filename and extracts metadata fields."""
    parsed: Dict[str, Any] = {
        "season": None,
        "episode": None,
        "year": None,
        "quality": None,
        "source": None,
        "codec": None,
        "audio": [],
        "subtitles": [],
        "is_batch": False,
        "title": None,
        "raw_name": filename,
    }

    # Extract name without extension for fallback and better parsing
    name_no_ext, ext = os.path.splitext(filename)

    # Clean the filename (without extension) to standardize spaces
    cleaned = clean_filename(name_no_ext)
    working_title = cleaned

    def remove_match(match_obj):
        nonlocal working_title
        working_title = working_title.replace(match_obj.group(0), " ", 1)

    # Extract Year
    year_match = re.search(PATTERNS["year"], working_title)
    if year_match:
        parsed["year"] = int(year_match.group(1))
        remove_match(year_match)

    # Extract Quality
    quality_match = re.search(PATTERNS["quality"], working_title)
    if quality_match:
        parsed["quality"] = quality_match.group(1)
        remove_match(quality_match)

    # Extract Source
    source_match = re.search(PATTERNS["source"], working_title)
    if source_match:
        parsed["source"] = source_match.group(1)
        remove_match(source_match)

    # Extract Codec
    codec_match = re.search(PATTERNS["codec"], working_title)
    if codec_match:
        parsed["codec"] = codec_match.group(1)
        remove_match(codec_match)

    # Extract Audio
    dual_audio_match = re.search(r"(?i)\b(Dual(?:\s+Audio)?)\b", working_title)
    if dual_audio_match:
        parsed["audio"].append("Dual")
        remove_match(dual_audio_match)

    audio_matches = re.finditer(PATTERNS["audio"], working_title)
    for match in audio_matches:
        audio_lang = match.group(1).title()
        if audio_lang not in ["Dual Audio", "Dual"] and audio_lang not in parsed["audio"]:
             parsed["audio"].append(audio_lang)
             working_title = working_title.replace(match.group(0), " ", 1)

    # Extract Subtitles
    sub_matches = re.finditer(PATTERNS["subtitles"], working_title)
    for match in sub_matches:
        parsed["subtitles"].append(match.group(1).lower())
        working_title = working_title.replace(match.group(0), " ", 1)

    # Season/Episode and Batch Detection

    # Check for Standard S/E FIRST so we don't break extracting season when episode range is next to it
    se_match = re.search(PATTERNS["season_episode"], working_title)
    if se_match:
        if se_match.group(1):
            parsed["season"] = int(se_match.group(1))
        if se_match.group(2):
            parsed["episode"] = int(se_match.group(2))
        remove_match(se_match)

    # Check for Batch: Range (if we found S/E above, range might still be present, or range might be whole E01-E12)
    range_match = re.search(PATTERNS["episode_range"], working_title)
    if range_match:
         parsed["is_batch"] = True
         remove_match(range_match)

    # Batch: Multi-episode (e.g., E01E02)
    multi_ep_match = re.search(PATTERNS["multi_episode"], working_title)
    if multi_ep_match and len(re.findall(r"(?i)e\d{1,4}", multi_ep_match.group(0))) > 1:
        parsed["is_batch"] = True
        remove_match(multi_ep_match)

    # Anime S/E fallback or anime patterns like [01], - 01 etc.
    if parsed["season"] is None and parsed["episode"] is None:
        anime_ep_match = re.search(r"(?:-|\s+)\s*(\d{2,3})(?:\s+v\d)?\s*(?:\[|\.|$)", working_title)
        if anime_ep_match:
            parsed["episode"] = int(anime_ep_match.group(1))

    # Clean the remaining text to get the title
    final_title = clean_title(working_title)

    # Fallback to name_no_ext if empty
    if not final_title:
        final_title = clean_title(clean_filename(name_no_ext))

    parsed["title"] = final_title

    return parsed
