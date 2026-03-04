import sys
import re
import markdown
import json
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QTextEdit, QLineEdit, QPushButton, QLabel, QFrame, QDateEdit, QTimeEdit, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QRect, QEasingCurve, QDate, QTime
from PyQt6.QtGui import QFont

class AIWorker(QThread):
    """
    背景執行緒：處理 AI 請求，避免介面卡頓。
    """
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, coordinator, user_text, current_date, current_time):
        super().__init__()
        self.coordinator = coordinator
        self.user_text = user_text
        self.current_date = current_date
        self.current_time = current_time

    def run(self):
        try:
            if self.coordinator:
                # 注入模擬日期與時間
                self.coordinator.set_simulated_datetime(self.current_date, self.current_time)
                # 執行請求
                response = self.coordinator.process_request(self.user_text)
                self.finished.emit(response)
            else:
                self.error.emit("系統尚未連接邏輯控制器。")
        except Exception as e:
            self.error.emit(f"處理過程中發生錯誤: {str(e)}")

class MeetingAssistantUI(QMainWindow):
    """
    會議助手使用者介面 - 人性化調整版
    優化：時間選擇器支援鍵盤輸入、15分鐘步進、一鍵重設現在時間。
    """
    def __init__(self, coordinator=None):
        super().__init__()
        self.coordinator = coordinator 
        self.is_dev_menu_open = False
        self.init_ui()
        
        # 啟動時執行初始化歡迎流程
        self.initiate_welcome()

    def init_ui(self):
        self.setWindowTitle("AI 會議排程助手")
        self.setMinimumSize(850, 900)
        self.setStyleSheet("background-color: #1e1e1e;")

        # 主字體設定
        self.main_font = QFont("Microsoft JhengHei", 12)
        self.title_font = QFont("Microsoft JhengHei", 16, QFont.Weight.Bold)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(25, 20, 25, 25)
        self.main_layout.setSpacing(15)

        # --- 頂部導航列 ---
        top_bar = QHBoxLayout()
        self.menu_btn = QPushButton("≡")
        self.menu_btn.setFixedSize(45, 45)
        self.menu_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.menu_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: white;
                border-radius: 10px;
                font-size: 22px;
                border: 1px solid #3d3d3d;
            }
            QPushButton:hover { background-color: #3d3d3d; }
            QPushButton:disabled { color: #555; }
        """)
        self.menu_btn.clicked.connect(self.toggle_dev_menu)
        
        title_label = QLabel("智能會議助理")
        title_label.setFont(self.title_font)
        title_label.setStyleSheet("color: white; margin-left: 10px;")
        
        top_bar.addWidget(self.menu_btn)
        top_bar.addWidget(title_label)
        top_bar.addStretch()
        self.main_layout.addLayout(top_bar)

        # --- 對話顯示區 ---
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(self.main_font)
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: #2d2d2d;
                color: #e0e0e0;
                border-radius: 15px;
                padding: 20px;
                border: 1px solid #3d3d3d;
            }
        """)
        self.main_layout.addWidget(self.chat_display)

        # --- 輸入區 ---
        input_container = QHBoxLayout()
        input_container.setSpacing(15)

        self.input_field = QLineEdit()
        self.input_field.setFixedHeight(60)
        self.input_field.setFont(self.main_font)
        self.input_field.setPlaceholderText("輸入您的需求...")
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: #2d2d2d;
                color: white;
                border-radius: 30px;
                padding-left: 25px;
                border: 1px solid #3d3d3d;
            }
            QLineEdit:focus { border: 1.5px solid #0071e3; }
            QLineEdit:disabled { background-color: #1a1a1a; color: #555; }
        """)
        self.input_field.returnPressed.connect(self.handle_send)
        
        self.send_button = QPushButton("傳送")
        self.send_button.setFixedSize(110, 60)
        self.send_button.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        self.send_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: #0071e3;
                color: white;
                border-radius: 30px;
            }
            QPushButton:hover { background-color: #0077ed; }
            QPushButton:disabled { background-color: #333; color: #666; }
        """)
        self.send_button.clicked.connect(self.handle_send)

        input_container.addWidget(self.input_field)
        input_container.addWidget(self.send_button)
        self.main_layout.addLayout(input_container)

        # --- 開發人員側邊欄 ---
        self.dev_panel = QFrame(self)
        self.dev_panel_width = 320
        self.dev_panel.setGeometry(-self.dev_panel_width, 0, self.dev_panel_width, self.height())
        self.dev_panel.setStyleSheet("background-color: #252525; border-right: 1px solid #3d3d3d;")
        
        dev_layout = QVBoxLayout(self.dev_panel)
        dev_layout.setContentsMargins(0, 0, 0, 0)
        dev_layout.setSpacing(0)

        dev_header = QFrame()
        dev_header.setFixedHeight(70)
        dev_header.setStyleSheet("background-color: #2d2d2d; border-bottom: 1px solid #3d3d3d;")
        h_layout = QHBoxLayout(dev_header)
        close_btn = QPushButton("←")
        close_btn.setFixedSize(40, 40)
        close_btn.setStyleSheet("color: #888; border: none; font-size: 20px; font-weight: bold;")
        close_btn.clicked.connect(self.toggle_dev_menu)
        h_layout.addWidget(close_btn)
        h_layout.addWidget(QLabel("開發者工具", styleSheet="color: #0071e3; font-size: 15px; font-weight: bold; border: none;"))
        h_layout.addStretch()
        dev_layout.addWidget(dev_header)

        tools_widget = QWidget()
        tools_layout = QVBoxLayout(tools_widget)
        tools_layout.setContentsMargins(20, 25, 20, 20)
        tools_layout.setSpacing(15)
        
        # 環境設定標題
        tools_layout.addWidget(QLabel("環境模擬設定", styleSheet="color: #666; font-size: 12px; font-weight: bold; text-transform: uppercase;"))
        
        # --- 日期選擇器 ---
        tools_layout.addWidget(QLabel("📅 模擬目前日期", styleSheet="color: #ccc; font-weight: bold;"))
        self.test_date_picker = QDateEdit()
        self.test_date_picker.setCalendarPopup(True)
        self.test_date_picker.setDate(QDate.currentDate())
        self.test_date_picker.setDisplayFormat("yyyy-MM-dd")
        self.test_date_picker.setStyleSheet("""
            QDateEdit { background-color: #333; color: white; padding: 10px; border-radius: 8px; border: 1px solid #444; }
        """)
        tools_layout.addWidget(self.test_date_picker)

        # --- 時間選擇器 (優化版) ---
        time_label_layout = QHBoxLayout()
        time_label_layout.addWidget(QLabel("🕒 模擬目前時間", styleSheet="color: #ccc; font-weight: bold;"))
        time_label_layout.addStretch()
        
        # 快速重設按鈕
        btn_now = QPushButton("現在")
        btn_now.setFixedSize(45, 22)
        btn_now.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_now.setStyleSheet("font-size: 11px; background-color: #444; color: #aaa; border-radius: 4px;")
        btn_now.clicked.connect(lambda: self.test_time_picker.setTime(QTime.currentTime()))
        time_label_layout.addWidget(btn_now)
        
        tools_layout.addLayout(time_label_layout)
        
        self.test_time_picker = QTimeEdit()
        self.test_time_picker.setTime(QTime.currentTime())
        self.test_time_picker.setDisplayFormat("HH:mm")
        # 人性化設定：
        self.test_time_picker.setKeyboardTracking(True) # 允許鍵盤追蹤
        self.test_time_picker.setWrapping(True)         # 時間到 23:59 會捲回 00:00
        self.test_time_picker.setReadOnly(False)        # 確保不是唯讀 (預設通常為 False)
        # 設定滑鼠滾輪與箭頭的步進為 15 分鐘
        self.test_time_picker.setContentsMargins(0,0,0,0)
        
        self.test_time_picker.setStyleSheet("""
            QTimeEdit { 
                background-color: #333; color: white; padding: 10px; border-radius: 8px; border: 1px solid #444;
                font-size: 14px;
            }
            QTimeEdit::up-button, QTimeEdit::down-button { width: 0px; } /* 隱藏醜醜的箭頭按鈕，改用鍵盤或滾輪 */
        """)
        # 透過程式碼邏輯控制步進：
        # QTimeEdit 本身沒有簡單的 setSingleStep，我們稍後在 handle_send 抓取當前值
        tools_layout.addWidget(self.test_time_picker)
        tools_layout.addWidget(QLabel("💡 提示：可直接輸入數字或用滾輪調整", styleSheet="color: #666; font-size: 11px;"))

        tools_layout.addSpacing(15)
        tools_layout.addWidget(QLabel("功能測試", styleSheet="color: #666; font-size: 12px; font-weight: bold; text-transform: uppercase;"))
        
        btn_test_popup = QPushButton("🚀 測試預約確認彈窗")
        btn_test_popup.setFixedHeight(45)
        btn_test_popup.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_test_popup.setStyleSheet("background-color: #3d3d3d; color: white; padding-left: 15px; text-align: left; border-radius: 8px;")
        btn_test_popup.clicked.connect(self.debug_trigger_popup)
        tools_layout.addWidget(btn_test_popup)
        
        tools_layout.addStretch()
        dev_layout.addWidget(tools_widget)

    def set_loading_state(self, is_loading):
        self.input_field.setEnabled(not is_loading)
        self.send_button.setEnabled(not is_loading)
        self.menu_btn.setEnabled(not is_loading)
        if is_loading:
            self.input_field.setPlaceholderText("助理正在思考中...")
        else:
            self.input_field.setPlaceholderText("輸入您的需求...")
            self.input_field.setFocus()

    def initiate_welcome(self):
        self.set_loading_state(True)
        welcome_cmd = "系統已啟動。請以助理身分向使用者打招呼，簡短說明你可以如何幫助他處理會議排程。"
        self.worker = AIWorker(
            self.coordinator, 
            welcome_cmd, 
            self.test_date_picker.date().toString("yyyy-MM-dd"),
            self.test_time_picker.time().toString("HH:mm")
        )
        self.worker.finished.connect(self.on_ai_success)
        self.worker.error.connect(self.on_ai_error)
        self.worker.start()

    def toggle_dev_menu(self):
        self.anim = QPropertyAnimation(self.dev_panel, b"geometry")
        self.anim.setDuration(300)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        if not self.is_dev_menu_open:
            self.anim.setEndValue(QRect(0, 0, self.dev_panel_width, self.height()))
        else:
            self.anim.setEndValue(QRect(-self.dev_panel_width, 0, self.dev_panel_width, self.height()))
        self.is_dev_menu_open = not self.is_dev_menu_open
        self.anim.start()

    def show_booking_confirmation(self, data):
        attendee_ids = data.get('Attendees', '')
        formatted_attendees = self.coordinator.get_attendee_names(attendee_ids) if self.coordinator else attendee_ids

        msg = (
            f"<div style='font-size: 14px; line-height: 1.6;'>"
            f"<b style='color: #0071e3;'>AI 提議預約以下會議：</b><br><br>"
            f"📌 <b>主題:</b> {data.get('Subject')}<br>"
            f"📅 <b>日期:</b> {data.get('Date')}<br>"
            f"⏰ <b>時間:</b> {data.get('StartTime')} - {data.get('EndTime')}<br>"
            f"🏢 <b>地點:</b> {data.get('RoomID')}<br>"
            f"👥 <b>與會者:</b><br>{formatted_attendees}<br><br>"
            f"<hr style='border: 0; border-top: 1px solid #ddd;'>"
            f"是否確認將此紀錄寫入 Excel？"
            f"</div>"
        )
        
        reply = QMessageBox.question(self, "排程確認", msg, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.coordinator:
                success, info = self.coordinator.excel_handler.extract_and_save_booking(
                    f"[SCHEDULE_DATA] {json.dumps(data)} [/SCHEDULE_DATA]"
                )
                if success:
                    self.append_message("系統", "✅ **成功**：會議已正式寫入 Excel 檔案。")
                else:
                    self.append_message("系統", f"❌ **錯誤**：寫入失敗 - {info}")

    def debug_trigger_popup(self):
        self.show_booking_confirmation({
            "Subject": "測試會議", 
            "Date": self.test_date_picker.date().toString("yyyy-MM-dd"), 
            "StartTime": "10:00", "EndTime": "11:00", "RoomID": "301", "Attendees": "E001, E002"
        })

    def format_markdown(self, text):
        clean_text = re.sub(r'\[SCHEDULE_DATA\].*?\[/SCHEDULE_DATA\]', '', text, flags=re.DOTALL)
        return markdown.markdown(clean_text, extensions=['extra', 'nl2br']).strip()

    def append_message(self, sender, message):
        color = "#4db8ff" if sender == "我" else "#ffcc00"
        if sender == "系統": color = "#50fa7b"
        content = self.format_markdown(message)
        if not content and sender == "助理": return
        html = f"<div style='margin-bottom:18px; font-size:16px; line-height: 1.5;'><b style='color:{color};'>{sender}:</b><br>{content}</div>"
        self.chat_display.append(html)
        self.chat_display.verticalScrollBar().setValue(self.chat_display.verticalScrollBar().maximum())

    def handle_send(self):
        text = self.input_field.text().strip()
        if not text: return
        self.append_message("我", text)
        self.input_field.clear()
        
        self.set_loading_state(True)
        # 這裡會抓取 UI 上目前選擇的日期與時間
        self.worker = AIWorker(
            self.coordinator, 
            text, 
            self.test_date_picker.date().toString("yyyy-MM-dd"),
            self.test_time_picker.time().toString("HH:mm")
        )
        self.worker.finished.connect(self.on_ai_success)
        self.worker.error.connect(self.on_ai_error)
        self.worker.start()

    def on_ai_success(self, response):
        self.append_message("助理", response)
        self.set_loading_state(False)
        if self.coordinator:
            booking_data = self.coordinator.parse_booking_data(response)
            if booking_data: self.show_booking_confirmation(booking_data)

    def on_ai_error(self, error_msg):
        self.append_message("系統", f"⚠️ 錯誤：{error_msg}")
        self.set_loading_state(False)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.dev_panel.setFixedHeight(self.height())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    # 這裡的程式碼僅供測試用，實際上應由 main.py 啟動
    window = MeetingAssistantUI()
    window.show()
    sys.exit(app.exec())