import sys
from PyQt6.QtWidgets import QApplication
from config_manager import ConfigManager
from ai_connector import AIConnector
from excel_handler import ExcelHandler
from meeting_coordinator import MeetingCoordinator
from meeting_assistant_ui import MeetingAssistantUI

class AppController:
    """
    應用程式控制器 (AppController)
    作為整個系統的總調度員，負責實例化所有核心組件並建立彼此的引用。
    """
    def __init__(self):
        # 1. 初始化設定管理員 (讀取 .env 與 路徑)
        self.config = ConfigManager()
        
        # 2. 初始化 AI 連結器 (負責 API 通訊)
        self.ai_connector = AIConnector(self.config)
        
        # 3. 初始化 Excel 處理器 (負責檔案讀寫)
        self.excel_handler = ExcelHandler(self.config)
        
        # 4. 初始化協調者 (業務邏輯大腦)
        # 這裡我們把 ai, excel, config 都餵給 coordinator
        self.coordinator = MeetingCoordinator(
            self.ai_connector, 
            self.excel_handler, 
            self.config
        )
        
        # 5. 初始化 UI 介面
        # 將 coordinator 傳入 UI，讓 UI 可以調用處理邏輯
        self.ui = MeetingAssistantUI(coordinator=self.coordinator)

    def run(self):
        """啟動程式"""
        self.ui.show()

if __name__ == "__main__":
    # 建立 Qt 應用程式實例
    app = QApplication(sys.argv)
    
    # 檢查配置是否有問題 (選用)
    temp_config = ConfigManager()
    issues = temp_config.check_config()
    if issues:
        print("警告：偵測到配置問題：")
        for issue in issues:
            print(f" - {issue}")
        # 這裡可以選擇是否強制停止，或者讓程式繼續執行由 UI 顯示錯誤
    
    # 初始化控制器並執行
    controller = AppController()
    controller.run()
    
    # 進入事件迴圈
    sys.exit(app.exec())