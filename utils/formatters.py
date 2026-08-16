import json
import datetime
from typing import Any, Optional


def safe_json_format(data: Any, indent: int = 2) -> str:
    """Safely format string or object as indented JSON."""
    if isinstance(data, str):
        try:
            parsed = json.loads(data)
            return json.dumps(parsed, indent=indent)
        except Exception:
            return data
    try:
        return json.dumps(data, indent=indent)
    except Exception as e:
        return str(data)


def format_timestamp(ts: Optional[float] = None) -> str:
    """Format timestamp into readable datetime string."""
    if ts is None:
        dt = datetime.datetime.now()
    else:
        dt = datetime.datetime.fromtimestamp(ts)
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def to_snake_case(text: str) -> str:
    """Convert text to snake_case."""
    import re
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', text)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower().replace(" ", "_").replace("-", "_")


def to_camel_case(text: str) -> str:
    """Convert text to camelCase."""
    words = text.replace("-", " ").replace("_", " ").split()
    if not words:
        return ""
    return words[0].lower() + "".join(w.title() for w in words[1:])


def to_kebab_case(text: str) -> str:
    """Convert text to kebab-case."""
    return to_snake_case(text).replace("_", "-")
