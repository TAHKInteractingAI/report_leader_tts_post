"""
Parsing functions for the report sheet (TTS /Volunteer & Đăng bài).
"""
import re
from typing import List, Dict, Any, Tuple
from ..config import REPORT_SECTIONS
from .utils import clean_text


def _cell(rows: List[List[Any]], r: int, c: int) -> str:
    if 0 <= r < len(rows) and 0 <= c < len(rows[r]):
        return clean_text(rows[r][c])
    return ""


def find_tts_table_origin(rows: List[List[Any]]) -> Tuple[int, int]:
    """
    Tìm động tọa độ (row, col) của tiêu đề 'TTS /Volunteer' trong sheet 'report'.
    Ưu tiên ô có cột kế bên là 'Sáng', nếu không tìm thấy sẽ fallback về tọa độ chuẩn (10, 10).
    """
    fallback_pos = None
    for r in range(len(rows)):
        for c in range(len(rows[r])):
            val_lower = _cell(rows, r, c).lower()
            if "tts" in val_lower and "volunteer" in val_lower:
                right_cell = _cell(rows, r, c + 1).lower()
                if "sáng" in right_cell or "sang" in right_cell:
                    return r, c
                if fallback_pos is None:
                    fallback_pos = (r, c)
    return fallback_pos if fallback_pos is not None else (10, 10)


def extract_post_links(rows: List[List[Any]]) -> List[str]:
    """
    Trích xuất toàn bộ link bài đăng (Threads và các URL nằm trực tiếp dưới mục 'Đăng bài:'),
    tự động khử trùng lặp và giữ nguyên thứ tự xuất hiện.
    """
    seen_urls = set()
    urls: List[str] = []

    def _add_url(raw_val: str):
        for match in re.findall(r'https?://[^\s<>"\']+', raw_val):
            u = match.strip()
            if u and u not in seen_urls:
                seen_urls.add(u)
                urls.append(u)

    # 1. Tìm toàn bộ link Threads trong sheet (tương thích hoàn toàn với Dashboard gốc)
    for r in range(len(rows)):
        for c in range(len(rows[r])):
            v = _cell(rows, r, c)
            if "threads.com" in v or "threads.net" in v:
                _add_url(v)

    # 2. Quét thêm các URL nằm ngay dưới tiêu đề 'Đăng bài' (nếu có thêm link ngoài Threads)
    for r in range(len(rows)):
        for c in range(len(rows[r])):
            v_lower = _cell(rows, r, c).lower()
            if v_lower.startswith("đăng bài"):
                for sub_r in range(r + 1, min(r + 25, len(rows))):
                    cell_main = _cell(rows, sub_r, c)
                    cell_next = _cell(rows, sub_r, c + 1)
                    if not cell_main and not cell_next:
                        break
                    if "http://" in cell_main or "https://" in cell_main:
                        _add_url(cell_main)
                    if "http://" in cell_next or "https://" in cell_next:
                        _add_url(cell_next)

    return urls


def _parse_report_dashboard(rows: List[List[Any]]) -> Dict[str, str]:
    """
    Trích xuất dữ liệu plain-text từ Sheet 'report' cho đúng 2 mục:
      1. TTS /Volunteer
      2. Đăng bài:
    """
    results: Dict[str, str] = {sec: "" for sec in REPORT_SECTIONS}

    # 1. TTS / VOLUNTEER
    r_tts_head, c_tts = find_tts_table_origin(rows)
    tts_lines = []
    for r in range(r_tts_head + 1, min(r_tts_head + 10, len(rows))):
        team_name = _cell(rows, r, c_tts)
        if not team_name or "đăng bài" in team_name.lower():
            break
        sang = _cell(rows, r, c_tts + 1) or "0"
        chieu = _cell(rows, r, c_tts + 2) or "0"
        toi = _cell(rows, r, c_tts + 3) or "0"
        cv_intern = _cell(rows, r, c_tts + 4)
        cv_vol = _cell(rows, r, c_tts + 5)
        tot_intern = _cell(rows, r, c_tts + 6)
        tot_hours = _cell(rows, r, c_tts + 7)

        info = f"- {team_name}: Sáng ({sang}) | Chiều ({chieu}) | Tối ({toi})"
        if cv_intern:
            info += f" | CV intern: {cv_intern}"
        if cv_vol:
            info += f" | CV volunteer: {cv_vol}"
        if tot_intern:
            info += f" | Tổng intern: {tot_intern}"
        if tot_hours:
            info += f" | Tổng giờ làm: {tot_hours}"
        tts_lines.append(info)

    results["TTS /Volunteer"] = "\n".join(tts_lines)

    # 2. ĐĂNG BÀI
    links = extract_post_links(rows)
    results["Đăng bài:"] = "\n".join(f"- {u}" for u in links)

    return results