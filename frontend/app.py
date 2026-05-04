import streamlit as st
import requests

FIREBASE_WEB_API_KEY = "FIREBASE_KEY "
BACKEND_URL = "http://127.0.0.1:8000"

st.title("Chatbot Cơ Bản (Lab 2)")

# Khởi tạo session state
if "id_token" not in st.session_state:
    st.session_state["id_token"] = None

# --- MÀN HÌNH ĐĂNG NHẬP / ĐĂNG KÝ ---
if not st.session_state["id_token"]:
    st.header("Chào mừng đến với Chatbot 🤖")
    
    # Tạo 2 tab trên giao diện
    tab1, tab2 = st.tabs(["Đăng nhập", "Đăng ký"])
    
    # --- TAB 1: ĐĂNG NHẬP ---
    with tab1:
        st.subheader("Đăng nhập")
        login_email = st.text_input("Email", key="login_email")
        login_password = st.text_input("Mật khẩu", type="password", key="login_password")
        
        if st.button("Đăng nhập", type="primary"):
            url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_WEB_API_KEY}"
            payload = {"email": login_email, "password": login_password, "returnSecureToken": True}
            res = requests.post(url, json=payload)
            
            if res.status_code == 200:
                st.session_state["id_token"] = res.json()["idToken"]
                st.success("Đăng nhập thành công!")
                st.rerun()
            else:
                st.error("Đăng nhập thất bại. Vui lòng kiểm tra lại Email hoặc Mật khẩu.")

    # --- TAB 2: ĐĂNG KÝ ---
    with tab2:
        st.subheader("Tạo tài khoản mới")
        reg_email = st.text_input("Email đăng ký", key="reg_email")
        reg_password = st.text_input("Mật khẩu (Ít nhất 6 ký tự)", type="password", key="reg_password")
        reg_password_confirm = st.text_input("Xác nhận lại mật khẩu", type="password", key="reg_password_confirm")
        
        if st.button("Đăng ký tài khoản"):
            if reg_password != reg_password_confirm:
                st.warning("Mật khẩu xác nhận không khớp!")
            elif len(reg_password) < 6:
                st.warning("Mật khẩu phải có ít nhất 6 ký tự!")
            elif reg_email and reg_password:
                # Gọi API Đăng ký của Firebase
                url_signup = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_WEB_API_KEY}"
                payload_signup = {"email": reg_email, "password": reg_password, "returnSecureToken": True}
                res_signup = requests.post(url_signup, json=payload_signup)
                
                if res_signup.status_code == 200:
                    st.session_state["id_token"] = res_signup.json()["idToken"]
                    st.success("🎉 Đăng ký thành công! Đang tự động chuyển vào app...")
                    st.balloons()
                    st.rerun() # Tải lại trang để vào thẳng màn hình chat
                else:
                    error_msg = res_signup.json().get("error", {}).get("message", "")
                    if "EMAIL_EXISTS" in error_msg:
                        st.error("Email này đã được sử dụng. Vui lòng dùng email khác!")
                    elif "INVALID_EMAIL" in error_msg:
                        st.error("Định dạng email không hợp lệ!")
                    else:
                        st.error(f"Lỗi đăng ký: {error_msg}")
            else:
                st.warning("Vui lòng điền đầy đủ thông tin.")

else:
    headers = {"Authorization": f"Bearer {st.session_state['id_token']}"}
    
    # Nút đăng xuất
    if st.button("Đăng xuất"): # Đăng xuất [cite: 56]
        st.session_state["id_token"] = None
        st.rerun()

    # Hiển thị thông tin user 
    user_res = requests.get(f"{BACKEND_URL}/auth/me", headers=headers)
    if user_res.status_code == 200:
        st.write(f"**Xin chào,** {user_res.json()['email']} 👋")

    st.divider()

    # Feature chính: Chat [cite: 65, 68]
    st.subheader("Trò chuyện với Bot")
    user_input = st.text_input("Nhập tin nhắn của bạn:") # Nhập dữ liệu cho feature chính 
    
    if st.button("Gửi"):
        if user_input:
            # Gửi request lên backend [cite: 70]
            chat_res = requests.post(f"{BACKEND_URL}/chat", json={"message": user_input}, headers=headers)
            if chat_res.status_code == 200:
                reply = chat_res.json()["reply"]
                st.info(f"**Bot:** {reply}") # Hiển thị kết quả trả về 
            else:
                st.error("Lỗi khi kết nối backend.")

    st.divider()
    
    # Hiển thị lịch sử từ database 
    st.subheader("Lịch sử trò chuyện (Từ Database)")
    if st.button("Tải lại lịch sử"):
        hist_res = requests.get(f"{BACKEND_URL}/messages", headers=headers)
        if hist_res.status_code == 200:
            history = hist_res.json().get("history", [])
            for msg in history:
                st.write(f"[{msg['time']}] **Bạn:** {msg['user_message']}")
                st.write(f"[{msg['time']}] **Bot:** {msg['bot_reply']}")
                st.write("---")