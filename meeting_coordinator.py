import json
import re
from datetime import datetime

class MeetingCoordinator:
    """
    會議協調者 (MeetingCoordinator)
    負責組合 Context, 模擬日期時間, 以及對話歷史，並處理 AI 回傳的指令標籤。
    """
    def __init__(self, ai_connector, excel_handler, config):
        self.ai = ai_connector
        self.excel_handler = excel_handler 
        self.config = config
        self.chat_history = []  # 符合 Google SDK 的 history 格式
        self.simulated_date = datetime.now().strftime("%Y-%m-%d")
        self.simulated_time = datetime.now().strftime("%H:%M")

    def set_simulated_datetime(self, date_str, time_str):
        self.simulated_date = date_str
        self.simulated_time = time_str

    def get_attendee_names(self, id_string):
        if not id_string: return "無"
        ids = [i.strip() for i in re.split(r'[,，\s]+', str(id_string)) if i.strip()]
        personnel_map = self.excel_handler.get_personnel_dict()
        result = [f"{eid} ({personnel_map.get(eid, '未知人員')})" for eid in ids]
        return ", ".join(result)

    def process_request(self, user_input):
        """
        處理用戶需求：組合內容 -> 調用 AI (含歷史紀錄)
        """
        excel_context = self.excel_handler.get_all_data_as_context()
        
        environment_info = f"""
        [當前環境資訊]
        - 今天日期：{self.simulated_date}
        - 現在時間：{self.simulated_time}
        """
        
        full_system_instruction = f"{self.config.system_instruction}\n{environment_info}"

        # 組合當前的訊息內容，包含資料背景
        current_prompt = f"--- 資料背景 ---\n{excel_context}\n\n用戶輸入：{user_input}"
        
        # 呼叫 AI (傳入 history 參數)
        response = self.ai.send_prompt(
            current_prompt, 
            system_instruction=full_system_instruction,
            history=self.chat_history
        )
        
        # 成功拿到回應後，手動更新 chat_history
        # 注意：start_chat 模式下，SDK 會自動管理 chat 物件的歷史，
        # 但因為我們每次 process_request 都是重新呼叫 send_prompt，
        # 所以我們必須手動維護這個列表供下一次呼叫使用。
        self.chat_history.append({"role": "user", "parts": [{"text": user_input}]})
        self.chat_history.append({"role": "model", "parts": [{"text": response}]})
        
        # 保持歷史紀錄在最近 10 輪內
        if len(self.chat_history) > 20:
            self.chat_history = self.chat_history[-20:]
            
        return response

    def parse_booking_data(self, ai_response):
        pattern = r"\[SCHEDULE_DATA\](.*?)\[/SCHEDULE_DATA\]"
        match = re.search(pattern, ai_response, re.DOTALL)
        if match:
            try: return json.loads(match.group(1).strip())
            except: return None
        return None