from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import firebase_admin
from firebase_admin import credentials, auth, firestore
from datetime import datetime, timezone
import google.generativeai as genai

GEMINI_API_KEY = "GEMINI_API_KEY"
genai.configure(api_key=GEMINI_API_KEY)
model_ai = genai.GenerativeModel('gemini-3.1-flash-lite-preview')

cred = credentials.Certificate("backend/serviceAccountKey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

app = FastAPI()

# Schema dữ liệu
class ChatRequest(BaseModel):
    message: str

def verify_token(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        print("🚨 LỖI: Token gửi lên không có chữ Bearer")
        raise HTTPException(status_code=401, detail="Invalid token format")
    
    token = authorization.split("Bearer ")[1]
    try:
        decoded_token = auth.verify_id_token(token)
        return decoded_token['uid']
    except Exception as e:
        print(f"🚨 LỖI TỪ FIREBASE: {str(e)}") 
        raise HTTPException(status_code=401, detail="Unauthorized")

# 1. Các endpoint cơ bản bắt buộc
@app.get("/")
def read_root():
    return {"message": "Welcome to Chatbot API"}

@app.get("/health")
def health_check():
    return {"status": "ok"} 

@app.get("/auth/me")
def get_user_info(authorization: str = Header(...)): 
    uid = verify_token(authorization)
    user = auth.get_user(uid)
    return {"uid": uid, "email": user.email}

# 3. Endpoint Feature chính: Xử lý chat và lưu vào database
@app.post("/chat")
def chat(request: ChatRequest, authorization: str = Header(...)):
    uid = verify_token(authorization)
    user_message = request.message
    
    # Logic xử lý của Chatbot AI
    try:
        response = model_ai.generate_content(f"Bạn là một trợ lý ảo thân thiện, vui tính. Hãy trả lời câu sau của tôi một cách ngắn gọn: {user_message}")
        bot_reply = response.text
    except Exception as e:
        bot_reply = f"🚨 Lỗi gọi AI: {str(e)}"
    
    # Fix lỗi múi giờ: Thêm timezone.utc vào datetime.now()
    chat_data = {
        "uid": uid,
        "user_message": user_message,
        "bot_reply": bot_reply,
        "timestamp": datetime.now(timezone.utc) 
    }
    db.collection("chats").add(chat_data)
    
    return {"reply": bot_reply}

# 4. Endpoint đọc dữ liệu đã lưu
# 4. Endpoint đọc dữ liệu đã lưu (Phiên bản chống crash)
@app.get("/messages")
def get_messages(authorization: str = Header(...)):
    uid = verify_token(authorization)
    
    chats_ref = db.collection("chats").where("uid", "==", uid)
    docs = chats_ref.stream() 
    
    messages = []
    for doc in docs:
        messages.append(doc.to_dict())
            
    # Sắp xếp an toàn: Chuyển hết về số giây để so sánh, né lỗi dữ liệu rác
    def get_time_value(msg):
        t = msg.get("timestamp")
        if isinstance(t, datetime):
            return t.timestamp()
        return 0 
        
    messages.sort(key=get_time_value)
    
    # Định dạng lại danh sách để gửi về Frontend
    history_list = []
    for data in messages:
        t = data.get("timestamp")
        if isinstance(t, datetime):
            time_str = t.strftime("%Y-%m-%d %H:%M:%S")
        else:
            time_str = str(t) if t else "Không rõ thời gian"
            
        history_list.append({
            "user_message": data.get("user_message", ""),
            "bot_reply": data.get("bot_reply", ""),
            "time": time_str
        })
        
    return {"history": history_list}