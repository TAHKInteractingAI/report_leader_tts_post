"""
Composer package for preparing, parsing, and rendering Microsoft Teams messages
(TTS /Volunteer & Đăng bài).
"""

from .constants import (
    DOC_LINKS,
    LINK_CLS,
    LINK_ATTRS,
    BLUE_STYLE,
    RED_STYLE,
    ORANGE_STYLE,
)
from .utils import (
    clean_text,
    normalize_text,
)
from .parsers import (
    _parse_report_dashboard,
    find_tts_table_origin,
    extract_post_links,
)
from .report_builder import (
    compose_tts_post_report,
    compose_text_report,
)

__all__ = [
    "clean_text",
    "normalize_text",
    "DOC_LINKS",
    "LINK_CLS",
    "LINK_ATTRS",
    "BLUE_STYLE",
    "RED_STYLE",
    "ORANGE_STYLE",
    "_parse_report_dashboard",
    "find_tts_table_origin",
    "extract_post_links",
    "compose_tts_post_report",
    "compose_text_report",
]