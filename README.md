# AI Meeting Assistant - 智慧會議排程助理

這是一個結合 **LLM (Large Language Model)** 與 **Excel 資料庫** 的自動化會議管理系統。透過 Google Gemini 2.5 Flash 的強大推理能力，系統能理解自然語言指令，自動處理複雜的會議衝突判定與排程寫入。

## 🌟 核心特色

* **自然語言對話**：無需操作複雜介面，直接透過對話查詢會議或發起預約。
* **高精度衝突判定**：
    * **跨表邏輯檢查**：自動關聯人員出勤 (Schedules)、會議室狀態 (Rooms) 與既有會議 (Meetings)。
    - **智能緩衝規則**：自動判定是否需預留 15 分鐘會議緩衝（僅限同房間或同人員）。
    - **上班時間感知**：精確識別換班與請假狀態，攔截不合理的預約時間。
* **自動化標籤技術**：AI 自動生成 JSON 結構化指令，由後端邏輯精確解析並寫入 Excel。
* **物件導向架構 (OOP)**：採用模組化設計，具備極高的擴充性與可維護性。

## 🛠️ 技術棧

* **AI Model**: Google Gemini 2.5 Flash (REST API)
* **Language**: Python 3.10+
* **GUI Framework**: PyQt6
* **Database**: Excel (Openpyxl / Pandas)

## 📂 專案結構

* `main.py`: 系統進入點，負責啟動控制器。
* `meeting_coordinator.py`: 業務邏輯協調者，負責 Prompt 封裝與 AI 回應處理。
* `config_manager.py`: 設定管理員，處理環境變數與系統指令。
* `ai_connector.py`: AI 連結器，處理與 Gemini API 的通訊。
* `excel_handler.py`: 資料管理員，負責 Excel 讀寫與 Markdown 轉換。
* `meeting_assistant_ui.py`: 使用者介面，提供深色模式互動視窗。
* `generate_test_excel.py`: 測試資料生成器，快速初始化測試場景。

## 🚀 快速開始

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 設定環境變數

建立 `.env` 檔案並設定 API Key 與 Excel 路徑（注意：在 .env 中路徑不需要加 r）：

```env
GOOGLE_API_KEY=your_gemini_api_key
EXCEL_PATH=C:\path\to\your\Meetings.xlsx
```

### 3. 初始化資料

執行測試資料生成器來建立初始的 Excel 檔案：

```bash
python generate_test_excel.py
```

### 4. 啟動程式

```bash
python main.py
```

---

*本專案為實踐 LLM 在企業辦公自動化場景中的應用而開發。*
