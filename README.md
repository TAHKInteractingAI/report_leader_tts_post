# Report Leader TTS & Post Bot (SAM Bot)

Hệ thống tự động thu thập dữ liệu **TTS /Volunteer** và **Đăng bài** từ Google Sheets (*Report Leader*) và gửi báo cáo lên nhóm Microsoft Teams **`iX000s.TổChức.TtsVLK.cOL`** thông qua tài khoản bot **SAM** vào lúc **07:30 sáng mỗi ngày (giờ Việt Nam - Asia/Ho_Chi_Minh)**.

---

## Luồng hoạt động

1. **Đọc dữ liệu từ Google Sheets:**
   * Đọc duy nhất sheet `report` từ file Google Sheets cấu hình qua `SPREADSHEET_ID`.
   * Chỉ trích xuất 2 bảng theo yêu cầu:
     1. `TTS /Volunteer` (AH, AU, SAM Foundation + QT)
     2. `Đăng bài:` (Danh sách link bài đăng Threads, tự động khử trùng lặp)

2. **Định dạng tin nhắn (`src/composer/`):**
   * Dựng HTML 2 bảng chuẩn Fluent UI / CKEditor của Microsoft Teams kèm bản plain-text dự phòng.

3. **Gửi tin nhắn lên Microsoft Teams (`src/teams.py` & `src/browser.py`):**
   * Đăng nhập tài khoản **SAM** bằng session (`TEAMS_SESSION`).
   * Điều hướng đến nhóm `iX000s.TổChức.TtsVLK.cOL`.
   * Dán nội dung 2 bảng HTML và gửi tin nhắn, chụp ảnh màn hình xác nhận.

---

## Cấu hình GitHub Actions & Secrets

Vào **Settings → Secrets and variables → Actions** trên GitHub repository để thiết lập:

- **Secrets:**
  * `GOOGLE_CREDENTIALS`: Nội dung JSON của Google Cloud Service Account (cần share quyền Viewer/Editor file Google Sheets bản copy cho email Service Account).
  * `TEAMS_SESSION`: Chuỗi session (nén `zlib` + `base64`) xuất từ trình duyệt đang đăng nhập tài khoản MS Teams **SAM**.
  * `SPREADSHEET_ID`: ID file Google Sheets *Report Leader* bản copy của bạn.
- **Variables (tùy chọn):**
  * `TEAMS_CHAT`: Mặc định là `iX000s.TổChức.TtsVLK.cOL`.
  * `REPORT_SHEET_NAME`: Mặc định là `report`.