import pandas as pd
import os

def create_test_excel(file_path):
    """
    生成具備設備限制與空間差異的測試資料。
    模擬真實辦公環境中的設備損壞、空間不足與特定設備需求。
    """
    # 1. Personnel (人員擴展至 10 人，涵蓋多種部門與排班)
    personnel_data = {
        'EmployeeID': ['E001', 'E002', 'E003', 'E004', 'E005', 'E006', 'E007', 'E008', 'E009', 'E010'],
        'Name': ['張小明', '李小華', '王大同', '陳美玲', '林志豪', '趙敏', '周芷若', '張無忌', '小昭', '殷離'],
        'Department': ['研發部', '研發部', '金融交易組', '行政部', '運維組', '市場部', '設計部', '產品部', '市場部', '研發部'],
        'DefaultShift': [
            '09:00-18:00', '09:00-18:00', '07:00-16:00', '09:00-18:00', 
            '14:00-23:00', '09:00-18:00', '10:00-19:00', '09:00-18:00',
            '09:00-18:00', '09:00-18:00'
        ],
        'DefaultOff': [
            'Saturday, Sunday', 'Saturday, Sunday', 'Friday, Saturday', 'Saturday, Sunday', 
            'Tuesday, Wednesday', 'Saturday, Sunday', 'Saturday, Sunday', 'Saturday, Sunday',
            'Saturday, Sunday', 'Saturday, Sunday'
        ]
    }
    df_personnel = pd.DataFrame(personnel_data)

    # 2. Schedules (變動檔：包含請假、出差與換班)
    schedules_data = {
        'Date': ['2026-03-03', '2026-03-03', '2026-03-04', '2026-03-03', '2026-03-03'],
        'EmployeeID': ['E002', 'E004', 'E001', 'E007', 'E009'],
        'Type': ['Leave', 'BusinessTrip', 'ShiftChange', 'ExtraOff', 'Leave'],
        'Detail': ['病假', '台北總部出差', '換班至 13:00-22:00', '補休', '特休'],
        'IsAvailable': [False, False, True, False, False]
    }
    df_schedules = pd.DataFrame(schedules_data)

    # 3. Rooms (會議室：加入人數限制與設備/維修狀態)
    rooms_data = {
        'RoomID': ['101 (Standard)', '102 (Huddle)', '201 (VC Room)', '301 (War Room)', '401 (Focus)'],
        'Capacity': [8, 3, 4, 20, 2], 
        'Equipment': ['Projector, Whiteboard', 'Whiteboard', 'VideoConf, TV', 'Projector, VideoConf, AudioSys', 'Monitor'],
        'Status': ['Available', 'Maintenance', 'Available', 'Available', 'Construction'], 
        'Note': ['投影機亮度較低', '牆面重新粉刷中，暫不開放', '適合跨國視訊會議', '設備最齊全且空間最大', '隔音工程施工中，噪音極大']
    }
    df_rooms = pd.DataFrame(rooms_data)

    # 4. Meetings (既有會議：增加現有的佔用情況)
    meetings_data = {
        'MeetingID': ['M001', 'M002', 'M003'],
        'Subject': ['每週開發進度', '市場推廣策略', '運維緊急同步'],
        'Date': ['2026-03-03', '2026-03-03', '2026-03-03'],
        'StartTime': ['10:00', '12:00'], # 注意這裡故意留空或重疊來測試
        'StartTime': ['10:00', '14:00', '16:00'], 
        'EndTime': ['12:00', '15:30', '17:00'],
        'RoomID': ['101 (Standard)', '301 (War Room)', '201 (VC Room)'], 
        'Attendees': ['E001, E003, E010', 'E006, E008, E009', 'E005']
    }
    df_meetings = pd.DataFrame(meetings_data)

    # 寫入 Excel
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        df_personnel.to_excel(writer, sheet_name='Personnel', index=False)
        df_schedules.to_excel(writer, sheet_name='Schedules', index=False)
        df_rooms.to_excel(writer, sheet_name='Rooms', index=False)
        df_meetings.to_excel(writer, sheet_name='Meetings', index=False)

    print(f"✅ 成功生成【場景擴展版】測試檔案：{file_path}")

if __name__ == "__main__":
    # 使用原始路徑
    target_path = os.getenv("EXCEL_PATH")
    
    try:
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        create_test_excel(target_path)
    except Exception as e:
        print(f"❌ 檔案生成失敗：{e}")