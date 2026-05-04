# 🤖 Ứng Dụng Chatbot AI (FastAPI + Streamlit + Firebase)

**Bài thực hành số 2 (Lab 2) - Môn Tư duy tính toán**

## 👨‍🎓 Thông tin sinh viên

| Họ và tên | MSSV | Lớp | Trường |
| :--- | :--- | :--- | :--- |
| Nguyễn Thanh Hải | 24120302 | 24CTT2 | Đại học Khoa học Tự nhiên TP.HCM |

## 📝 Mô tả dự án
Dự án xây dựng một Chatbot AI hoàn chỉnh với kiến trúc Frontend - Backend tách biệt. Hệ thống sử dụng:
* **Backend:** FastAPI để xử lý API và logic hệ thống.
* **Frontend:** Streamlit để xây dựng giao diện tương tác người dùng.
* **Database & Auth:** Firebase để quản lý định danh người dùng và lưu trữ lịch sử trò chuyện.
* **AI Model:** Tích hợp API Google Gemini để sinh phản hồi tự nhiên, tốc độ cao.

---

## ⚙️ Hướng dẫn cài đặt môi trường (Setup)

**1. Cài đặt thư viện**
Mở terminal tại thư mục gốc của dự án và chạy lệnh sau để cài đặt toàn bộ các thư viện cần thiết (khuyến khích sử dụng môi trường ảo virtual environment):
```bash
pip install -r requirements.txt
```

**2. Cấu hình bảo mật**
Để ứng dụng có thể kết nối với Database và AI, bạn cần thiết lập các khóa bảo mật sau :
* Lấy file `serviceAccountKey.json` từ Firebase Console và lưu vào bên trong thư mục `backend/`.
* Mở file `backend/main.py`, tìm biến `GEMINI_API_KEY` và điền khóa API Google AI Studio của bạn vào. 

---

## 🚀 Hướng dẫn chạy ứng dụng

Để ứng dụng hoạt động đầy đủ, bạn cần khởi chạy cả Backend và Frontend song song trên 2 cửa sổ Terminal riêng biệt.

### Bước 1: Chạy Backend
Mở Terminal 1 (tại thư mục gốc của dự án) và thực thi lệnh:
```bash
python -m uvicorn backend.main:app --reload
```
👉 *Máy chủ Backend sẽ khởi chạy và lắng nghe tại: http://localhost:8000*

### Bước 2: Chạy Frontend
Mở Terminal 2 (vẫn tại thư mục gốc của dự án) và thực thi lệnh:
```bash
python -m streamlit run frontend/app.py
```
👉 *Giao diện tương tác sẽ tự động mở trên trình duyệt tại: http://localhost:8501*

---

## 🎥 Video Demo

* **Đường dẫn xem video demo tính năng:** 
https://youtu.be/hGPDx_Fk6DI