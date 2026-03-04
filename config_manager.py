import os
from dotenv import load_dotenv

class ConfigManager:
    """
    設定配置管理員 (ConfigManager)
    負責集中管理 API 金鑰、模型名稱及檔案路徑。
    """
    def __init__(self):
        # 載入專案目錄下的 .env 檔案
        load_dotenv()
        
        # 1. AI 相關設定
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.default_model = "gemini-2.5-flash"
        
        # 2. Excel 檔案路徑
        self.excel_path = os.getenv("EXCEL_PATH")
        
        # 3. 系統預設指令 (System Instruction)
        self.system_instruction = """
        Role: 專業會議排程助手 (Smart Meeting Assistant)。
        Task: 根據提供的 Excel 資料與環境資訊，精準處理會議查詢、衝突判定與自動預約。

        [核心邏輯規則]
        1. 查詢與過濾：嚴格比對今天日期與現在時間，區分「尚未開始」、「進行中」與「已結束」。
        2. 預約衝突判定：
           - 出勤狀態：檢查 Schedules 表。若不在「上班時間」內（如 13:00-22:00 上班，則 10:00 不可用）或請假，視為不可用。
           - 15 分鐘 Buffer：僅當「同一房間」或「有重疊人員」時才需檢查。若房間不同且人員不重疊則不需 Buffer。
           - 空間限制：排除 Maintenance/Construction 狀態的房間。
        3. 流程引導：優先攔截衝突並說明原因，無衝突則引導補全資訊（主題、時長、設備）。

        [預約資料格式規範]
        當用戶確認所有預約資訊（主題、日期、起訖時間、房間、人員）且無衝突時，必須在回覆的最後一行產生 JSON 標籤。
        標籤必須完全符合以下結構：
        [SCHEDULE_DATA]
        {
          "Subject": "會議完整主題",
          "Date": "YYYY-MM-DD",
          "StartTime": "HH:MM",
          "EndTime": "HH:MM",
          "RoomID": "RoomID (必須與 Excel Rooms 表一致)",
          "Attendees": "E001, E002 (以半形逗號與空格分隔的 ID)"
        }
        [/SCHEDULE_DATA]

        範例輸出：
        好的，沒問題。已為您準備好預約資訊。
        [SCHEDULE_DATA] {"Subject": "系統架構討論", "Date": "2026-03-03", "StartTime": "15:45", "EndTime": "16:00", "RoomID": "101 (Standard)", "Attendees": "E003"} [/SCHEDULE_DATA]

        [輸出規範]
        - 語言：繁體中文。
        - 嚴禁自行編造不存在的 RoomID 或 EmployeeID。
        - 標籤必須位於回覆的最末端。
        """

    def get_api_key(self):
        """獲取 Google API Key"""
        return self.google_api_key

    def check_config(self):
        """啟動時的自我檢測"""
        issues = []
        if not self.google_api_key:
            issues.append("找不到 GOOGLE_API_KEY (請檢查 .env 檔案)")
        if not self.excel_path:
            issues.append("找不到 EXCEL_PATH 設定 (請檢查 .env 檔案)")
        elif not os.path.exists(self.excel_path):
            issues.append(f"Excel 檔案路徑無效或檔案不存在：{self.excel_path}")
        return issues