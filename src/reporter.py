import sys
import time
from pathlib import Path

# Thêm thư mục gốc vào PYTHONPATH nếu chạy trực tiếp file
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import (
    get_hcm_now,
    TEAMS_CHAT,
    SPREADSHEET_ID,
)
from src.sheets import load_report_content
from src.composer import compose_tts_post_report
from src.teams import login, open_chat, send_message


def run_report_leader():
    """
    Quy trình lấy dữ liệu sheet 'report' (chỉ bảng TTS /Volunteer và Đăng bài)
    và gửi lên nhóm Teams đích qua tài khoản bot SAM.
    """
    now_hcm = get_hcm_now()

    print("=" * 70)
    print("🚀 BẮT ĐẦU CHẠY BOT SAM GỬI BÁO CÁO TTS /VOLUNTEER & ĐĂNG BÀI")
    print(f" - Giờ Việt Nam (HCM)       : {now_hcm.strftime('%Y-%m-%d %H:%M:%S %Z%z')}")
    print(f" - Bảng tính Google Sheets  : {SPREADSHEET_ID}")
    print(f" - Nhóm Teams đích          : {TEAMS_CHAT}")
    print("=" * 70)

    # 1. TẢI VÀ RÁP NỘI DUNG TỪ SHEET 'report'
    print("\n[Bước 1/3] Đang tải dữ liệu từ Google Sheets (chỉ sheet 'report')...")
    try:
        report_rows = load_report_content()
        html_msg, text_msg = compose_tts_post_report(report_rows)

        print("\n" + "-" * 50)
        print("📦 NỘI DUNG BÁO CÁO ĐÃ RÁP:")
        print(" - Bảng 1 : TTS /Volunteer")
        print(" - Bảng 2 : Đăng bài:")
        print(f" - Kích thước HTML : {len(html_msg)} ký tự")
        print(f" - Kích thước Text : {len(text_msg)} ký tự ({len(text_msg.splitlines())} dòng)")
        print("-" * 50 + "\n")
    except Exception as e:
        print(f"❌ Lỗi nghiêm trọng khi đọc hoặc ráp dữ liệu Google Sheets: {e}")
        raise e

    # 2. ĐĂNG NHẬP MICROSOFT TEAMS BẰNG SESSION CỦA BOT SAM
    print("\n[Bước 2/3] Đang đăng nhập tài khoản MS Teams bot SAM...")
    driver = None
    max_login_attempts = 3
    for attempt in range(1, max_login_attempts + 1):
        print(f"👉 Thử đăng nhập lần {attempt}/{max_login_attempts}...")
        driver = login()
        if driver:
            break
        time.sleep(3)

    if not driver:
        print("❌ Đăng nhập Teams thất bại sau tất cả các lần thử!")
        sys.exit(1)

    # 3. MỞ NHÓM CHAT VÀ GỬI TIN NHẮN
    print("\n[Bước 3/3] Đang điều hướng đến nhóm chat và gửi tin nhắn...")
    try:
        chat_opened = False
        max_open_attempts = 3
        for attempt in range(1, max_open_attempts + 1):
            print(f"👉 Thử mở nhóm '{TEAMS_CHAT}' lần {attempt}/{max_open_attempts}...")
            if open_chat(driver, TEAMS_CHAT):
                chat_opened = True
                break
            time.sleep(3)

        if not chat_opened:
            raise RuntimeError(
                f"Không thể mở nhóm chat '{TEAMS_CHAT}' sau {max_open_attempts} lần thử!"
            )

        print(f"📨 Đang gửi báo cáo (TTS /Volunteer + Đăng bài) vào nhóm '{TEAMS_CHAT}'...")
        success = send_message(driver, text_msg, html_content=html_msg)

        if success:
            print("🎉 BÁO CÁO TTS /VOLUNTEER & ĐĂNG BÀI ĐÃ ĐƯỢC GỬI THÀNH CÔNG!")
        else:
            raise RuntimeError("Gửi tin nhắn vào nhóm Teams thất bại!")

    finally:
        if driver:
            try:
                driver.quit()
                print("🔒 Đã đóng trình duyệt Chrome.")
            except Exception:
                pass


if __name__ == "__main__":
    run_report_leader()