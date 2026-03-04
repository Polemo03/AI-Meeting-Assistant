import pandas as pd
import openpyxl
import json
import os
import re

class ExcelHandler:
    """
    Excel 處理器 (ExcelHandler)
    負責讀取、解析 Excel 資料並將 AI 的排程指令寫回檔案。
    """
    def __init__(self, config):
        # 接收整個 config 物件以獲取路徑
        self.excel_path = config.excel_path
        
    def read_table(self, sheet_name):
        """讀取指定的 Sheet 並回傳 DataFrame"""
        try:
            return pd.read_excel(self.excel_path, sheet_name=sheet_name)
        except Exception as e:
            print(f"讀取 {sheet_name} 失敗: {e}")
            return None

    def get_all_data_as_context(self):
        """
        讀取所有相關工作表並轉換為 Markdown 格式供 AI 閱讀。
        """
        context = "### 目前會議與人員狀態 (Excel 資料)\n\n"
        sheets = ["Personnel", "Rooms", "Meetings", "Schedules"]
        
        for sheet in sheets:
            df = self.read_table(sheet)
            if df is not None:
                context += f"#### {sheet} 表格:\n"
                context += df.to_markdown(index=False) + "\n\n"
        return context

    def get_personnel_dict(self):
        """
        讀取 Personnel 工作表並回傳 {EmployeeID: Name} 字典。
        """
        try:
            df = self.read_table("Personnel")
            if df is not None and not df.empty:
                return dict(zip(df['EmployeeID'].astype(str), df['Name']))
            return {}
        except Exception as e:
            print(f"獲取人員名單失敗: {e}")
            return {}

    def extract_and_save_booking(self, ai_response):
        """
        從 AI 的回應中提取 [SCHEDULE_DATA] 標籤內的 JSON 並寫入 Meetings 工作表。
        """
        # 1. 提取 JSON 內容
        pattern = r"\[SCHEDULE_DATA\](.*?)\[/SCHEDULE_DATA\]"
        match = re.search(pattern, ai_response, re.DOTALL)
        
        if not match:
            return False, "找不到預約指令標籤"
            
        try:
            data = json.loads(match.group(1).strip())
            
            # 2. 使用 openpyxl 進行追加寫入 (修正為 load_workbook)
            wb = openpyxl.load_workbook(self.excel_path)
            sheet = wb["Meetings"]
            
            # 3. 自動生成 MeetingID (例如抓取最後一行 ID 並 +1)
            # 假設最後一行是 M003，則新行為 M004
            last_row_idx = sheet.max_row
            if last_row_idx <= 1: # 只有標題
                new_id = "M001"
            else:
                last_id = sheet.cell(row=last_row_idx, column=1).value
                try:
                    # 嘗試解析 ID 數字部分
                    id_num = int(re.search(r'\d+', str(last_id)).group())
                    new_id = f"M{id_num + 1:03d}"
                except:
                    new_id = f"M{last_row_idx}" # 備援方案

            # 4. 準備寫入數據 (對應 Meetings 表的欄位順序)
            # 欄位順序：MeetingID, Subject, Date, StartTime, EndTime, RoomID, Attendees
            new_row = [
                new_id,
                data.get("Subject"),
                data.get("Date"),
                data.get("StartTime"),
                data.get("EndTime"),
                data.get("RoomID"),
                data.get("Attendees")
            ]
            
            sheet.append(new_row)
            wb.save(self.excel_path)
            wb.close() # 關閉檔案
            return True, f"預約已成功記錄 (編號: {new_id})"
            
        except Exception as e:
            return False, f"寫入過程出錯: {str(e)}"