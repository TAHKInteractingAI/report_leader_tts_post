import os
import datetime

try:
    import pytz
    LOCAL_TZ = pytz.timezone("Asia/Ho_Chi_Minh")
except ImportError:
    LOCAL_TZ = datetime.timezone(datetime.timedelta(hours=7))

try:
    from dotenv import load_dotenv, find_dotenv
    load_dotenv(find_dotenv())
except ImportError:
    pass


def get_hcm_now() -> datetime.datetime:
    """Trả về thời gian hiện tại theo múi giờ Hồ Chí Minh (UTC+7)."""
    return datetime.datetime.now(datetime.timezone.utc).astimezone(LOCAL_TZ)


# ==============================================================================
# MS TEAMS CONFIG (Tài khoản bot SAM & Nhóm đích)
# ==============================================================================
TEAMS_EMAIL = os.getenv("TEAMS_EMAIL")
TEAMS_PASSWORD = os.getenv("TEAMS_PASSWORD")
TEAMS_CHAT = (
    os.getenv("TEAMS_CHAT")
    or "iX000s.TổChức.TtsVLK.cOL"
)

# ==============================================================================
# GOOGLE SHEETS CONFIG
# ==============================================================================
SPREADSHEET_ID = (
    os.getenv("SPREADSHEET_ID")
    or "1ix1D8qMD6DYTsCWtxevoUfBde8FP2vx_UF_bmKzFBng"
)
REPORT_SHEET_NAME = os.getenv("REPORT_SHEET_NAME", "report")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# ==============================================================================
# REPORT SECTIONS (CHỈ GỒM 2 BẢNG YÊU CẦU)
# ==============================================================================
REPORT_SECTIONS = [
    "TTS /Volunteer",
    "Đăng bài:",
]