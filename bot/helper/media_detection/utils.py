import re

RELEASE_GROUPS = [
    r'yts(?:\.[a-z]+)?', r'psa', r'rmteam', r'rarbg', r'tgx', r'eztv', r'vxt',
    r'qxr', r'tigole', r'joy', r'utr', r'mzabi', r'p[oa]p[co]orn', r'fgt', r'tbs',
    r'bmt', r'evolve', r'ion10', r'ettv', r'judas', r'neohevc', r'd3g', r'pahe',
    r'vyndros', r'dvdscr', r'x0r'
]

def clean_filename(filename: str) -> str:
    """Cleans up the raw filename before parsing or title extraction."""
    # Replace dots and underscores with spaces
    cleaned = filename.replace('.', ' ').replace('_', ' ')

    # Remove extra spaces early
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()

    return cleaned

def clean_title(title: str) -> str:
    """Cleans the extracted rough title."""
    # Completely remove anything in square brackets
    title = re.sub(r'\[.*?\]', '', title)

    # Extract and remove anything in parentheses
    # (Extracting would require a different logic, but for cleaning title we just remove)
    title = re.sub(r'\(.*?\)', '', title)

    # Remove known release group tags
    group_pattern = r'\b(?:' + '|'.join(RELEASE_GROUPS) + r')\b'
    title = re.sub(group_pattern, '', title, flags=re.IGNORECASE)

    # Remove dangling dashes or special characters
    title = re.sub(r'^[-:;,]+|[-:;,]+$', '', title).strip()

    # Remove extra spaces
    title = re.sub(r'\s+', ' ', title).strip()

    # Normalize to Title Case
    # Be careful not to mess up mixed casing entirely, but a basic title() or capwords works
    # Using simple title() might turn 'A' into 'a' sometimes incorrectly, but basic title() is fine
    import string
    title = string.capwords(title)

    return title

def is_meaningful_title(title: str) -> bool:
    """Checks if a title is meaningful."""
    if not title:
        return False

    words = title.split()
    if len(words) >= 2:
        return True

    if len(title) >= 5:
        return True

    return False
