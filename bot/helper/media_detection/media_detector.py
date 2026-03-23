import logging
from typing import Any, Dict
import os
import sys

# To support standalone test and package test
try:
    from .models import MediaMetadata
    from .media_parser import parse_media
    from .utils import is_meaningful_title
except ImportError:
    from models import MediaMetadata
    from media_parser import parse_media
    from utils import is_meaningful_title

logger = logging.getLogger(__name__)

def detect_media(filename: str) -> MediaMetadata:
    """
    Detects and extracts media metadata from a given filename.
    Returns a structured MediaMetadata object.
    """
    metadata = MediaMetadata(raw_name=filename)

    try:
        parsed_data = parse_media(filename)

        # Populate the metadata object
        metadata.title = parsed_data.get("title")
        metadata.season = parsed_data.get("season")
        metadata.episode = parsed_data.get("episode")
        metadata.year = parsed_data.get("year")
        metadata.quality = parsed_data.get("quality")
        metadata.source = parsed_data.get("source")
        metadata.codec = parsed_data.get("codec")
        metadata.audio = parsed_data.get("audio", [])
        metadata.subtitles = parsed_data.get("subtitles", [])
        metadata.is_batch = parsed_data.get("is_batch", False)

        # Store original parsed dict for any extra needs
        metadata.parsed_fields = parsed_data

        # Determine Type
        # Fixed logic: An episode is present, but no season -> check if episode format had an 'E' or 'e' in the original parsed parts
        # If the original raw name explicitly matched SxxExx or just Exx
        import re
        has_e_format = bool(re.search(r"(?i)e\d{1,4}", filename))

        if metadata.season is not None:
            metadata.type = "series"
        elif metadata.episode is not None and has_e_format:
            metadata.type = "series"
        elif metadata.episode is not None and metadata.season is None:
            metadata.type = "anime"
        elif metadata.year is not None and metadata.season is None and metadata.episode is None:
            metadata.type = "movie"
        else:
            metadata.type = "unknown"

        # Confidence Scoring
        score = 0.0

        if metadata.season is not None or metadata.episode is not None:
            score += 0.3
        if metadata.quality is not None:
            score += 0.2
        if metadata.source is not None:
            score += 0.2
        if is_meaningful_title(metadata.title):
            score += 0.2
        if metadata.year is not None:
            score += 0.1

        metadata.confidence = min(1.0, score)

        logger.debug(f"Media detected: {metadata}")

    except Exception as e:
        logger.error(f"Error detecting media for '{filename}': {e}")
        # Always return a valid metadata object

    return metadata

if __name__ == "__main__":
    # Test block
    print("Testing Media Detector")

    test_filenames = [
        "The.Boys.S03E04.1080p.WEB-DL.DDP5.1.H.264-NTb.mkv",
        "Breaking Bad S01E01-E07 720p BluRay x264 YTS",
        "Spider-Man No Way Home 2021 2160p WEB-DL x265 10bit HDR DDP5.1 Atmos-CM",
        "Demon Slayer - 08 [1080p].mkv",
        "Money.Heist.S05.Part.2.1080p.NF.WEB-DL.Dual.Audio.Hindi.English.Esub.mkv",
        "Unknown_File_Name_No_Data.mp4",
        "[Judas] Jujutsu Kaisen - S02E15 (1080p HEVC x265 10bit Multi-Subs).mkv"
    ]

    try:
        import dataclasses
        from pprint import pprint
        for fname in test_filenames:
            print(f"\n--- Testing: {fname} ---")
            result = detect_media(fname)
            pprint(dataclasses.asdict(result))
    except Exception as e:
        print(f"Error during test execution: {e}")
