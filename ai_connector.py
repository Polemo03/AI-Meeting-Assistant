import requests
import time

class AIConnector:
    """
    AI 連接器 (Gemini 2.5 專用版)
    透過 Google Generative Language API 進行通訊。
    """
    def __init__(self, config):
        self.config = config
        self.api_key = self.config.get_api_key()
        self.model_id = self.config.default_model
        # 使用 v1beta 版本的 REST API，支援 Gemini 2.5
        self.base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_id}:generateContent?key={self.api_key}"

    def send_prompt(self, prompt, system_instruction=None, history=None):
        """
        發送請求至 Gemini 伺服器，並實作退避機制處理 API 限制。
        """
        # 轉換歷史紀錄為 Gemini 格式 (role: user/model)
        contents = []
        if history:
            for msg in history:
                contents.append({
                    "role": "user" if msg["role"] == "user" else "model",
                    "parts": [{"text": msg["parts"][0]["text"]}]
                })
        
        # 加入當前提示詞
        contents.append({
            "role": "user",
            "parts": [{"text": prompt}]
        })

        # 建構 Payload
        payload = {
            "contents": contents,
            "systemInstruction": {
                "parts": [{"text": system_instruction}]
            } if system_instruction else None,
            "generationConfig": {
                "temperature": 0.2, # 降低隨機性
                "topP": 0.8,
                "maxOutputTokens": 2048
            }
        }

        # 指數退避重試
        for i in range(5):
            try:
                response = requests.post(self.base_url, json=payload, timeout=30)
                if response.status_code == 200:
                    result = response.json()
                    # 提取生成內容
                    return result['candidates'][0]['content']['parts'][0]['text']
                elif response.status_code == 429:
                    # 處理 Quota 限制
                    time.sleep(2 ** i)
                else:
                    error_detail = response.json().get('error', {}).get('message', '未知錯誤')
                    return f"API 錯誤 ({response.status_code}): {error_detail}"
            except Exception as e:
                time.sleep(2 ** i)

        return "抱歉，目前連線至 AI 伺服器超時，請檢查網路連線或稍後再試。"