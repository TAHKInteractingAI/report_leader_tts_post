import os
import json
from typing import List, Any, Optional
import gspread
from google.auth import default
from google.oauth2.service_account import Credentials
from .config import (
    SCOPES,
    SPREADSHEET_ID,
    REPORT_SHEET_NAME,
)


def get_gspread_client(credentials_path="service_account.json") -> gspread.Client:
    """
    Khởi tạo và xác thực kết nối với Google Sheets API linh hoạt từ nhiều nguồn:
      1. Biến môi trường GOOGLE_CREDENTIALS, GCP_SA_KEY, GCP_CREDENTIALS_JSON
      2. File credentials trên ổ đĩa (service_account.json, gcp-credentials.json, credentials.json)
      3. Google default application credentials
    """
    env_cred = (
        os.getenv("GOOGLE_CREDENTIALS")
        or os.getenv("GCP_SA_KEY")
        or os.getenv("GCP_CREDENTIALS_JSON")
    )
    if env_cred:
        clean_cred = env_cred.strip()
        if clean_cred.startswith("{"):
            try:
                info = json.loads(clean_cred)
                creds = Credentials.from_service_account_info(info, scopes=SCOPES)
                print("✅ Đã nạp Google credentials từ chuỗi JSON trong biến môi trường.")
                return gspread.authorize(creds)
            except Exception as e:
                print(f"⚠️ Lỗi đọc credentials từ JSON trong biến môi trường: {e}")
        elif os.path.exists(clean_cred):
            try:
                creds = Credentials.from_service_account_file(clean_cred, scopes=SCOPES)
                print(f"✅ Đã nạp Google credentials từ file theo biến môi trường: {clean_cred}")
                return gspread.authorize(creds)
            except Exception as e:
                print(f"⚠️ Lỗi đọc file credentials từ biến môi trường '{clean_cred}': {e}")

    possible_paths = [
        credentials_path,
        "service_account.json",
        "gcp-credentials.json",
        "credentials.json",
        os.path.join(os.path.dirname(__file__), "..", credentials_path),
        os.path.join(os.path.dirname(__file__), "..", "service_account.json"),
        os.path.join(os.path.dirname(__file__), "..", "gcp-credentials.json"),
    ]

    for path in possible_paths:
        if path and os.path.exists(path):
            try:
                creds = Credentials.from_service_account_file(path, scopes=SCOPES)
                print(f"✅ Đã nạp Google credentials từ file: {path}")
                return gspread.authorize(creds)
            except Exception as e:
                print(f"⚠️ Lỗi đọc file credentials '{path}': {e}")

    try:
        creds, _ = default()
        return gspread.authorize(creds)
    except Exception as e:
        raise FileNotFoundError(
            "Không thể kết nối Google Sheets API. "
            "Vui lòng thiết lập biến môi trường GOOGLE_CREDENTIALS / GCP_SA_KEY hoặc cung cấp file 'service_account.json'."
        ) from e


def fetch_sheet_rows(
    spreadsheet: gspread.Spreadsheet, sheet_name: str
) -> List[List[Any]]:
    """Lấy toàn bộ dữ liệu bảng tính từ sheet được chỉ định."""
    try:
        worksheet = None
        for ws in spreadsheet.worksheets():
            if ws.title.strip().lower() == sheet_name.strip().lower():
                worksheet = ws
                break

        if not worksheet:
            raise ValueError(
                f"Không tìm thấy sheet '{sheet_name}'. Các sheet hiện có: {[w.title for w in spreadsheet.worksheets()]}"
            )

        rows = worksheet.get_all_values()
        print(f"✅ Đã tải thành công {len(rows)} dòng từ sheet '{worksheet.title}'")
        return rows
    except Exception as e:
        print(f"❌ Lỗi khi đọc sheet '{sheet_name}': {e}")
        raise e


def load_report_content(
    spreadsheet_id: Optional[str] = None,
) -> List[List[Any]]:
    """Kết nối Google Sheets và chỉ đọc duy nhất dữ liệu từ sheet 'report'."""
    sheet_id = spreadsheet_id or SPREADSHEET_ID
    client = get_gspread_client()
    spreadsheet = client.open_by_key(sheet_id)
    print(f"✅ Đã mở bảng tính: {spreadsheet.title} (ID: {sheet_id})")

    return fetch_sheet_rows(spreadsheet, REPORT_SHEET_NAME)