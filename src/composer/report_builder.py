"""
Builder for composing only the TTS /Volunteer and Đăng bài tables.
"""
import html
from typing import List, Dict, Any
from ..config import REPORT_SECTIONS
from .constants import DOC_LINKS, LINK_ATTRS, BLUE_STYLE
from .utils import clean_text
from .parsers import (
    _parse_report_dashboard,
    find_tts_table_origin,
    extract_post_links,
)


def _esc(val: str) -> str:
    return html.escape(val or "", quote=True)


def compose_tts_post_report(rows: List[List[Any]]) -> tuple[str, str]:
    """
    Ráp báo cáo gồm duy nhất 2 bảng theo chuẩn Teams Fluent UI:
      - Bảng 1: TTS /Volunteer (AH, AU, SAM Foundation + QT)
      - Bảng 2: Đăng bài: (Danh sách link bài đăng đã khử trùng lặp)
    Trả về tuple (html_content, text_content).
    """
    def cell(r: int, c: int) -> str:
        if 0 <= r < len(rows) and 0 <= c < len(rows[r]):
            return clean_text(rows[r][c])
        return ""

    r_tts_head, c_tts = find_tts_table_origin(rows)

    # Xác định dòng của từng team (tìm theo tên với fallback +1, +2, +3)
    r_ah = r_tts_head + 1
    r_au = r_tts_head + 2
    r_sam = r_tts_head + 3
    for r in range(r_tts_head + 1, min(r_tts_head + 8, len(rows))):
        t_name = cell(r, c_tts).lower()
        if t_name == "ah" or t_name.startswith("ah "):
            r_ah = r
        elif t_name == "au" or t_name.startswith("au "):
            r_au = r
        elif "sam" in t_name:
            r_sam = r

    # =========================================================================
    # TABLE 1: TTS / VOLUNTEER
    # =========================================================================
    t_tts_trs = [
        '<tr>'
        '<td><span style="font-size: inherit;"><strong>TTS /Volunteer</strong></span></td>'
        '<td><span style="font-size: inherit;">Sáng</span></td>'
        '<td><span style="font-size: inherit;">Chiều</span></td>'
        '<td><span style="font-size: inherit;">Tối</span></td>'
        '<td><span style="font-size: inherit;">Xử lý CV intern</span></td>'
        '<td><span style="font-size: inherit;">Xử lý CV volunteer</span></td>'
        '<td><span style="font-size: inherit;">Tổng intern</span></td>'
        '<td><span style="font-size: inherit;">Tổng giờ làm</span></td>'
        '</tr>'
    ]

    # Hàng AH (kèm ô gộp rowspan="3" cho Tổng intern & Tổng giờ làm)
    t_tts_trs.append(
        f'<tr>'
        f'<td><a aria-label="Link AH" href="{DOC_LINKS["ah"]}" {LINK_ATTRS}><span {BLUE_STYLE}><strong><u>AH</u></strong></span></a></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_ah, c_tts + 1))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_ah, c_tts + 2))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_ah, c_tts + 3))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_ah, c_tts + 4))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_ah, c_tts + 5))}</span></td>'
        f'<td colspan="1" rowspan="3"><span style="font-size: inherit;">{_esc(cell(r_ah, c_tts + 6))}</span></td>'
        f'<td colspan="1" rowspan="3"><span style="font-size: inherit;">{_esc(cell(r_ah, c_tts + 7))}</span></td>'
        f'</tr>'
    )

    # Hàng AU
    t_tts_trs.append(
        f'<tr>'
        f'<td><a aria-label="Link AU" href="{DOC_LINKS["au"]}" {LINK_ATTRS}><span {BLUE_STYLE}><strong><u>AU</u></strong></span></a></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_au, c_tts + 1))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_au, c_tts + 2))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_au, c_tts + 3))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_au, c_tts + 4))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_au, c_tts + 5))}</span></td>'
        f'</tr>'
    )

    # Hàng SAM Foundation + QT
    t_tts_trs.append(
        f'<tr>'
        f'<td><a aria-label="Link SAM Foundation" href="{DOC_LINKS["sam_foundation"]}" {LINK_ATTRS}><span style="font-size: inherit;"><strong>SAM Foundation</strong></span></a><span style="font-size: inherit;"><strong> + QT</strong></span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_sam, c_tts + 1))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_sam, c_tts + 2))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_sam, c_tts + 3))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_sam, c_tts + 4))}</span></td>'
        f'<td><span style="font-size: inherit;">{_esc(cell(r_sam, c_tts + 5))}</span></td>'
        f'</tr>'
    )

    table_tts = f'<table data-is-focusable="true"><tbody>{"".join(t_tts_trs)}</tbody></table>'

    # =========================================================================
    # TABLE 2: ĐĂNG BÀI
    # =========================================================================
    t_post_trs = [
        '<tr><td rowspan="1"><span style="font-size: inherit;"><strong>Đăng bài:</strong></span></td></tr>'
    ]
    post_links = extract_post_links(rows)
    if post_links:
        for u in post_links:
            handle = u.split("@")[-1].rstrip("/") if "@" in u else u
            title = f"@{handle}" if "@" in u else u
            if "auavago" in u:
                title = "AU-Avago Corp (@auavago_corp) • Threads, Say more"
            elif "ahlongquan" in u:
                title = "AH-LongQuan Corporation (@ahlongquan.company) • Threads, Say more"
            elif "sam.foundation.nonprofit" in u:
                title = "SAM Foundation Organization (@sam.foundation.nonprofit) • Threads,..."
            elif "sam_foundation_official" in u:
                title = u

            safe_u = _esc(u)
            safe_title = _esc(title)
            t_post_trs.append(
                f'<tr><td rowspan="1"><a aria-label="Link {safe_title}" href="{safe_u}" {LINK_ATTRS}>'
                f'<span style="font-size: inherit;">{safe_title}</span></a></td></tr>'
            )
    else:
        t_post_trs.append('<tr><td rowspan="1"><span style="font-size: inherit;">(Chưa có link bài đăng)</span></td></tr>')

    table_post = f'<table data-is-focusable="true"><tbody>{"".join(t_post_trs)}</tbody></table>'

    # =========================================================================
    # ĐÓNG GÓI HTML THEO CHUẨN TEAMS (2 BẢNG) & TẠO PLAIN-TEXT FALLBACK
    # =========================================================================
    wrapped_tables = [
        f'<div data-table-scroll-container="true">{table_tts}</div>',
        f'<div data-table-scroll-container="true">{table_post}</div>',
    ]
    inner_content = "<p>&nbsp;</p>" + "<p>&nbsp;</p>".join(wrapped_tables) + "<p>&nbsp;</p>"
    combined_html = (
        '<div dir="auto" class="fui-Primitive ___11tzqds f1oy3dpc f89hs3r fqtknz5 fyvcxda">'
        f'{inner_content}</div>'
    )

    dashboard_res = _parse_report_dashboard(rows)
    text_report = compose_text_report(dashboard_res)

    return combined_html, text_report


def compose_text_report(report_sections: Dict[str, str]) -> str:
    """Tạo bản plain-text dự phòng gồm 2 mục: TTS /Volunteer và Đăng bài:."""
    report_parts = []
    for section in REPORT_SECTIONS:
        content = (report_sections.get(section) or "").strip()
        if content:
            report_parts.append(f"{section}\n{content}")
        else:
            report_parts.append(f"{section}\n(Chưa có cập nhật)")
    return "\n\n".join(report_parts).strip()